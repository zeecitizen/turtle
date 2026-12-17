"""Zee 2026-12-18: do markets behave differently before major USD releases, and can the EA see a bad trade coming?

Data: the 4-year Turtle TV tester's trades of Saad_C_MaxPos3 (Blueberry, 2023 - 9 Dec 2026, out/c_base_trades.pkl), Blueberry's real 1-minute
candles with their spread (simdata/m15.npz), tick volume counted from the raw ticks (simdata/m15_tick_raw_t.bin), MT5's economic calendar
(news_calendar.csv) and PXBT's own 1-minute candles for the three live losses (XAUUSDp_M1_export.csv). Everything in UTC.

Every indicator at an entry uses only candles that closed before the entry minute. Python = hypothesis only; MT5 promotes.
    py pre_news.py            -> out/pre_news.json + the printed tables
"""
import csv
import datetime as dt
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from news_study import OUT, SV, bb_to_utc, load_cal  # noqa: E402  (news_study puts saad_view on the path)
import sim  # noqa: E402

RNG = np.random.default_rng(7)
BIG = -1000.0
COMMON = Path(r"C:\Users\zeesh\AppData\Roaming\MetaQuotes\Terminal\Common\Files")
TFS = (1, 5, 15, 30, 60)
MAJOR = {"FOMC": ("Fed Interest Rate Decision",), "CPI": ("CPI m/m",), "NFP": ("Nonfarm Payrolls",), "PCE": ("Core PCE Price Index m/m",)}
WEEKLY = ("EIA Crude Oil Stocks Change", "Initial Jobless Claims")
WINDOWS = [(24, 12), (12, 8), (8, 6), (6, 4), (4, 2), (2, 1), (1, 0.5), (0.5, 0)]
LIVE = [("19 Nov", "2026.11.19 07:24", 1), ("9 Dec", "2026.12.09 12:20", -1), ("10 Dec", "2026.12.10 13:00", -1)]
R = {}


def ts(s):
    return dt.datetime.strptime(s, "%Y.%m.%d %H:%M").replace(tzinfo=dt.timezone.utc).timestamp()


def day(u):
    return np.asarray(u, dtype=np.int64) // 86400


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; w = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - w), min(1.0, c + w)


def boot_mean(x, groups=None, n=2000):
    """95% bootstrap CI of the mean; resamples whole groups (days, events) when given"""
    x = np.asarray(x, dtype=float)
    if len(x) < 2:
        return (float(np.mean(x)) if len(x) else float("nan"),) + (float("nan"),) * 2
    if groups is None:
        idx = RNG.integers(0, len(x), (n, len(x)))
        m = x[idx].mean(1)
    else:
        g, inv = np.unique(groups, return_inverse=True)
        s = np.bincount(inv, x, len(g)); c = np.bincount(inv, None, len(g))
        pick = RNG.integers(0, len(g), (n, len(g)))
        m = s[pick].sum(1) / c[pick].sum(1)
    return float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def maxdd(p):
    e = np.cumsum(p)
    return float(np.max(np.maximum.accumulate(np.r_[0, e]) - np.r_[0, e])) if len(p) else 0.0


def bh(p):
    """Benjamini-Hochberg q-values"""
    p = np.asarray(p, dtype=float); n = len(p); o = np.argsort(p); q = np.empty(n)
    q[o] = np.minimum.accumulate((p[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1)


# ------------------------------------------------------------------ candles
def tick_volume(t1):
    cache = OUT / "tickvol_m1.npy"
    if cache.exists():
        return np.load(cache)
    info = json.load(open(SV / "simdata" / "m15_tick_points.json"))
    m0, m1 = info["minutes_start"] // 60, info["minutes_end"] // 60 + 2
    tot = np.zeros(m1 - m0, dtype=np.int64)
    raw = np.memmap(SV / "simdata" / "m15_tick_raw_t.bin", dtype=np.float64, mode="r")
    for a in range(0, len(raw), 20_000_000):
        m = (np.asarray(raw[a:a + 20_000_000]) // 60).astype(np.int64) - m0
        m = m[(m >= 0) & (m < len(tot))]
        tot += np.bincount(m, minlength=len(tot))
    k = (t1 // 60) - m0
    v = np.where((k >= 0) & (k < len(tot)), tot[np.clip(k, 0, len(tot) - 1)], 0).astype(np.float64)
    np.save(cache, v)
    return v


def candles_bb():
    D = np.load(SV / "simdata" / "m15.npz", allow_pickle=True)
    t1 = D["t1"].astype(np.int64)
    return {"u": bb_to_utc(t1).astype(np.int64), "o": D["o1"], "h": D["h1"], "l": D["l1"], "c": D["c1"], "sp": D["sp1"], "v": tick_volume(t1)}


def candles_pxbt():
    rows = [(ts(r["server_time"]), float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]), float(r["tick_volume"]),
             float(r["spread"]) * 0.01) for r in csv.DictReader(open(COMMON / "XAUUSDp_M1_export.csv"))]
    A = np.array(rows)
    return {"u": A[:, 0].astype(np.int64), "o": A[:, 1], "h": A[:, 2], "l": A[:, 3], "c": A[:, 4], "v": A[:, 5], "sp": A[:, 6]}


def aggregate(M, mins):
    key = M["u"] // (60 * mins)
    st = np.r_[0, np.flatnonzero(np.diff(key)) + 1]
    en = np.r_[st[1:], len(key)] - 1
    B = {"u": key[st] * 60 * mins, "o": M["o"][st], "h": np.maximum.reduceat(M["h"], st), "l": np.minimum.reduceat(M["l"], st),
         "c": M["c"][en], "v": np.add.reduceat(M["v"], st), "mins": mins}
    B["atr"], B["adx"] = sim._atr_adx(B["o"], B["h"], B["l"], B["c"], 14)
    return B


def first_passage(M, H=60, moves=(2.0, 5.0, 10.0)):
    """minutes until the high reaches close + x (up) / the low reaches close - x (dn) within H minutes; inf = not within H"""
    u, h, l, c = M["u"], M["h"], M["l"], M["c"]
    n = len(c); out = {}
    for x in moves:
        up = np.full(n, np.inf); dn = np.full(n, np.inf)
        for k in range(1, H + 1):
            el = np.full(n, np.inf); el[:-k] = (u[k:] - u[:-k]) / 60.0
            ok = el <= H
            hu = np.zeros(n, bool); hu[:-k] = h[k:] >= c[:-k] + x
            hd = np.zeros(n, bool); hd[:-k] = l[k:] <= c[:-k] - x
            m = ok & hu & np.isinf(up); up[m] = el[m]
            m = ok & hd & np.isinf(dn); dn[m] = el[m]
        out[("up", x)], out[("dn", x)] = up, dn
    return out


def zigzag_count(c, x=2.0):
    """reversals of at least $x in a run of closes"""
    n = 0; d = 0; hi = lo = c[0] if len(c) else 0.0
    for v in c[1:]:
        if d == 0:
            hi, lo = max(hi, v), min(lo, v)
            if hi - lo >= x:
                d = 1 if v == hi else -1; hi = lo = v
        elif d > 0:
            if v > hi:
                hi = v
            elif hi - v >= x:
                n += 1; d = -1; lo = v
        else:
            if v < lo:
                lo = v
            elif v - lo >= x:
                n += 1; d = 1; hi = v
    return n


# ------------------------------------------------------------------ calendar
def calendar():
    ev = load_cal()
    major = {k: np.array(sorted({e[0] for e in ev if e[2] in names})) for k, names in MAJOR.items()}
    mnames = {n for v in MAJOR.values() for n in v}
    other = np.array(sorted({e[0] for e in ev if e[1] == 3 and e[2] not in WEEKLY and "Auction" not in e[2] and e[2] not in mnames}))
    return major, other


def day_classes(days, major, other):
    """UTC day -> (class, release time of that class); priority FOMC > CPI > NFP > PCE > other high-impact > none"""
    cls = {}
    for k in ("PCE", "NFP", "CPI", "FOMC"):
        for t in major[k]:
            cls[int(t // 86400)] = (k, float(t))
    for t in other[::-1]:
        d = int(t // 86400)
        if d not in cls or cls[d][0] == "other":
            cls[d] = ("other", float(t))
    return {d: cls.get(d, ("none", np.nan)) for d in days}


# ------------------------------------------------------------------ features at an entry (only closed candles before it)
def features(M, TB, FP, u_in, side, majors_all, other):
    i = int(np.searchsorted(M["u"], u_in, "right")) - 1          # the entry minute's candle (not closed yet)
    f = {}
    for mins, B in TB.items():
        j = int(np.searchsorted(B["u"], u_in, "right")) - 1
        k = j - 1                                               # last closed candle of this timeframe
        nb = int(20 * 1440 / mins)
        if k < 30:
            continue
        a = B["atr"][max(0, k - nb):k]
        f[f"atr_rel_M{mins}"] = B["atr"][k] / np.median(a) if len(a) else np.nan
        f[f"adx_M{mins}"] = B["adx"][k]
        rng = np.maximum(B["h"][k - 2:k + 1] - B["l"][k - 2:k + 1], 1e-9)
        f[f"body_M{mins}"] = float(np.mean(np.abs(B["c"][k - 2:k + 1] - B["o"][k - 2:k + 1]) / rng))
        col = np.sign(B["c"][:k + 1] - B["o"][:k + 1])
        ra = 0
        while ra < 50 and col[k - ra] == -side:
            ra += 1
        f[f"run_against_M{mins}"] = ra
        dc = np.abs(np.diff(B["c"][k - 14:k + 1]))
        f[f"er_signed_M{mins}"] = side * (B["c"][k] - B["c"][k - 14]) / max(dc.sum(), 1e-9)
        vv = []
        for d in range(1, 21):
            s = int(np.searchsorted(B["u"], B["u"][k] - d * 86400))
            if s < len(B["u"]) and B["u"][s] == B["u"][k] - d * 86400:
                vv.append(B["v"][s])
        f[f"vol_rel_M{mins}"] = B["v"][k] / np.median(vv) if len(vv) >= 5 and np.median(vv) > 0 else np.nan
    c = M["c"]
    s0 = int(np.searchsorted(M["u"], u_in - 240 * 60)); s1 = int(np.searchsorted(M["u"], u_in - 60 * 60, "right"))
    fav = FP[("up" if side > 0 else "dn", 2.0)][s0:s1]; adv10 = FP[("dn" if side > 0 else "up", 10.0)][s0:s1]
    f["p_fav2_1h"] = float(np.mean(fav <= 60)) if s1 > s0 else np.nan             # how often a $2 move our way came within the hour
    f["p_adv10_first"] = float(np.mean(adv10 < fav)) if s1 > s0 else np.nan        # how often $10 against came before $2 our way
    s0b = int(np.searchsorted(M["u"], u_in - 240 * 60)); s1b = int(np.searchsorted(M["u"], u_in - 30 * 60, "right"))
    if s1b > s0b + 30:
        idx = np.arange(max(s0b, 30), s1b)
        d = np.sign(c[idx] - c[idx - 30])
        ag = np.where(d > 0, FP[("dn", 2.0)][idx], FP[("up", 2.0)][idx])
        f["p_meanrev2_30m"] = float(np.mean(ag <= 30))
    f["zigzag2_4h"] = zigzag_count(c[max(0, i - 240):i], 2.0)
    j4 = int(np.searchsorted(M["u"], u_in - 4 * 3600))
    f["move4h_signed"] = side * (c[i - 1] - c[j4]) if i - 1 > j4 else np.nan
    jd = int(np.searchsorted(M["u"], (u_in // 86400) * 86400))
    f["daymove_signed"] = side * (c[i - 1] - M["o"][jd]) if i - 1 >= jd else 0.0
    sp20 = M["sp"][max(0, i - 20 * 1440):i]
    f["spread_rel"] = float(np.mean(M["sp"][max(0, i - 15):i]) / np.median(sp20)) if len(sp20) else np.nan
    nx = majors_all[np.searchsorted(majors_all, u_in):][:1]
    pv = majors_all[:np.searchsorted(majors_all, u_in)][-1:]
    f["h_to_major"] = float((nx[0] - u_in) / 3600) if len(nx) else np.inf
    f["h_since_major"] = float((u_in - pv[0]) / 3600) if len(pv) else np.inf
    f["major_later_today"] = float(len(nx) > 0 and nx[0] // 86400 == u_in // 86400)
    no = other[np.searchsorted(other, u_in):][:1]
    f["h_to_other_hi"] = float((no[0] - u_in) / 3600) if len(no) else np.inf
    return f


def window_metrics(M, TB, a, b):
    """market behaviour inside [a, b) UTC: per timeframe, plus minute-level retracement measures"""
    out = {}
    for mins, B in TB.items():
        s, e = int(np.searchsorted(B["u"], a)), int(np.searchsorted(B["u"], b - mins * 60, "right"))
        if e - s < 3:
            continue
        o, h, l, c = B["o"][s:e], B["h"][s:e], B["l"][s:e], B["c"][s:e]
        pc = np.r_[B["c"][s - 1] if s > 0 else o[0], c[:-1]]
        out[f"atr_M{mins}"] = float(np.mean(np.maximum(h, pc) - np.minimum(l, pc)))
        out[f"adx_M{mins}"] = float(B["adx"][e - 1])
        out[f"vol_M{mins}"] = float(np.mean(B["v"][s:e]))
        out[f"body_M{mins}"] = float(np.mean(np.abs(c - o) / np.maximum(h - l, 1e-9)))
        col = np.sign(c - o); best = run = 0; prev = 0
        for x in col:
            run = run + 1 if x == prev and x != 0 else 1; prev = x; best = max(best, run)
        out[f"maxrun_M{mins}"] = best
        out[f"er_M{mins}"] = float(abs(c[-1] - o[0]) / max(np.abs(np.diff(np.r_[o[0], c])).sum(), 1e-9))
    s, e = int(np.searchsorted(M["u"], a)), int(np.searchsorted(M["u"], b))
    if e - s >= 20:
        out["spread"] = float(np.mean(M["sp"][s:e]))
        out["zigzag2_per_h"] = zigzag_count(M["c"][s:e]) * 60.0 / (e - s)
        idx = np.arange(max(s, 30), e); idx = idx[M["u"][idx] + 30 * 60 <= b]
        if len(idx):
            d = np.sign(M["c"][idx] - M["c"][idx - 30])
            ag = np.where(d > 0, M["fp"][("dn", 2.0)][idx], M["fp"][("up", 2.0)][idx])
            wi5 = np.where(d > 0, M["fp"][("up", 5.0)][idx], M["fp"][("dn", 5.0)][idx])
            out["p_meanrev2_30m"] = float(np.mean(ag <= 30))
            out["p_run5_before_pullback2"] = float(np.mean((wi5 <= 30) & (wi5 < ag)))
    return out


# ------------------------------------------------------------------ the study
def main():
    tr = pickle.load(open(OUT / "c_base_trades.pkl", "rb"))
    side = tr[:, 0]; uin = bb_to_utc(tr[:, 1]); uout = bb_to_utc(tr[:, 4]); fill = tr[:, 2]; p = tr[:, 6]
    big = p < BIG; win = p > 0
    print(f"trades {len(tr)}, big losses {big.sum()}, WR {100 * win.mean():.2f}%")
    M = candles_bb()
    print("candles", len(M["u"]), "with tick volume", int((M["v"] > 0).sum()))
    M["fp"] = first_passage(M)
    TB = {m: aggregate(M, m) for m in TFS}
    major, other = calendar()
    majors_all = np.sort(np.concatenate(list(major.values())))
    days = np.unique(day(M["u"]))
    days = days[[dt.datetime.fromtimestamp(d * 86400, dt.timezone.utc).weekday() < 5 for d in days]]
    days = days[(days >= day(ts("2023.01.02 00:00"))) & (days <= day(ts("2026.12.09 00:00")))]
    DC = day_classes(days, major, other)

    # ---------------- 1. news days vs ordinary days
    td = day(uin)
    cls = np.array([DC.get(int(d), ("none", np.nan))[0] for d in td])
    rel = np.array([DC.get(int(d), ("none", np.nan))[1] for d in td])
    i_in = np.searchsorted(M["u"], uin, "right") - 1; i_out = np.searchsorted(M["u"], uout, "right") - 1
    mae = np.zeros(len(tr)); mfe = np.zeros(len(tr))
    for k in range(len(tr)):
        a, b = i_in[k] + 1, max(i_out[k], i_in[k] + 1) + 1
        hh, ll, ss = M["h"][a:b], M["l"][a:b], M["sp"][a:b]
        if side[k] > 0:
            mae[k], mfe[k] = fill[k] - ll.min(), hh.max() - fill[k]
        else:
            mae[k], mfe[k] = (hh + ss).max() - fill[k], fill[k] - (ll + ss).min()
    dur = (uout - uin) / 60
    sec1 = {}
    base_big = big[cls == "none"]
    for name in ("FOMC", "CPI", "NFP", "PCE", "other", "none"):
        cd = [d for d in days if DC[int(d)][0] == name]
        for part in ("all", "before", "after"):
            m = cls == name
            if part != "all":
                if name == "none":
                    continue
                m = m & ((uin < rel) if part == "before" else (uin >= rel))
            n = int(m.sum()); dd = np.unique(td[m]); bigdays = np.unique(td[m & big])
            row = {"days": len(cd), "days_with_trades": len(dd), "trades": n,
                   "wr": wilson(int((m & win).sum()), n), "full_stop": wilson(int((m & big).sum()), n),
                   "avg_usd": boot_mean(p[m], td[m]), "maxdd": maxdd(p[m]), "avg_minutes": float(dur[m].mean()) if n else np.nan,
                   "median_minutes": float(np.median(dur[m])) if n else np.nan, "mae": float(mae[m].mean()) if n else np.nan,
                   "mfe": float(mfe[m].mean()) if n else np.nan, "p_bigloss_day": wilson(len(bigdays), len(cd)) if part == "all" else None,
                   "net": float(p[m].sum())}
            if name != "none" and n:
                tab = [[int((m & big).sum()), n - int((m & big).sum())], [int(base_big.sum()), len(base_big) - int(base_big.sum())]]
                row["fisher_p_vs_ordinary"] = float(stats.fisher_exact(tab)[1])
            sec1[f"{name}|{part}"] = row
    R["sec1"] = sec1
    print("\n=== 1. news days vs ordinary days (tester trades) ===")
    print(f"{'class|part':<16}{'days':>5}{'trades':>7}{'WR%':>7}{'stop% [95% CI]':>21}{'$/trade [95% CI]':>24}{'maxDD':>8}{'min':>6}{'MAE':>6}{'MFE':>6}{'P(bigday)':>11}{'p':>7}")
    for k, r in sec1.items():
        fs = r["full_stop"]; au = r["avg_usd"]
        pb = f"{100 * r['p_bigloss_day'][0]:.1f}%" if r["p_bigloss_day"] else ""
        print(f"{k:<16}{r['days']:>5}{r['trades']:>7}{100 * r['wr'][0]:>7.2f}{100 * fs[0]:>7.2f} [{100 * fs[1]:.1f},{100 * fs[2]:.1f}]{au[0]:>9.0f} [{au[1]:.0f},{au[2]:.0f}]"
              f"{r['maxdd']:>8.0f}{r['avg_minutes']:>6.0f}{r['mae']:>6.1f}{r['mfe']:>6.1f}{pb:>11}{r.get('fisher_p_vs_ordinary', float('nan')):>7.2f}")

    # ---------------- 2 + 3. market behaviour in the hours before a major release vs the same clock hours on ordinary days
    ordinary = np.array([d for d in days if DC[int(d)][0] == "none"])
    evs = [(k, float(t)) for k, v in major.items() for t in v if ts("2023.01.03 00:00") <= t <= ts("2026.12.09 21:00")]
    rows = {}
    for kind, T in evs:
        d0 = int(T // 86400); wd = dt.datetime.fromtimestamp(T, dt.timezone.utc).weekday()
        cand = ordinary[(np.abs(ordinary - d0) <= 56) & (np.array([dt.datetime.fromtimestamp(x * 86400, dt.timezone.utc).weekday() for x in ordinary]) == wd)]
        cand = cand[np.argsort(np.abs(cand - d0))][:8]
        if len(cand) < 3:
            continue
        for a, b in WINDOWS:
            ev = window_metrics(M, TB, T - a * 3600, T - b * 3600)
            ctl = [window_metrics(M, TB, T + (x - d0) * 86400 - a * 3600, T + (x - d0) * 86400 - b * 3600) for x in cand]
            for met, val in ev.items():
                cv = [c[met] for c in ctl if met in c and np.isfinite(c[met])]
                if len(cv) >= 3 and np.isfinite(val):
                    rows.setdefault((a, b, met), []).append((val, float(np.mean(cv)), kind))
    sec2 = []
    for (a, b, met), v in rows.items():
        ev = np.array([x[0] for x in v]); ct = np.array([x[1] for x in v]); dif = ev - ct
        pv = float(stats.wilcoxon(dif)[1]) if len(dif) >= 10 and np.any(dif != 0) else 1.0
        sec2.append({"window": f"{a}-{b}h", "metric": met, "n_events": len(v), "event_mean": float(ev.mean()), "control_mean": float(ct.mean()),
                     "ratio": float(ev.mean() / ct.mean()) if ct.mean() else np.nan, "diff_ci": boot_mean(dif), "p": pv})
    q = bh([r["p"] for r in sec2])
    for r, qq in zip(sec2, q):
        r["q_bh"] = float(qq)
    R["sec2"] = sec2
    print(f"\n=== 2/3. before FOMC/CPI/NFP/PCE vs the same clock hours, same weekday, ordinary days within 8 weeks ({len(evs)} releases, {len(sec2)} tests) ===")
    sig = [r for r in sec2 if r["q_bh"] < 0.05]
    print(f"significant after Benjamini-Hochberg (q<0.05): {len(sig)}")
    for r in sorted(sig, key=lambda r: (r["metric"], r["window"])):
        print(f"  {r['window']:>8} {r['metric']:<26} event {r['event_mean']:.3f} vs ordinary {r['control_mean']:.3f} (x{r['ratio']:.2f}) n={r['n_events']} q={r['q_bh']:.4f}")
    key = ["atr_M15", "er_M15", "adx_M15", "vol_M15", "spread", "body_M15", "maxrun_M15", "zigzag2_per_h", "p_meanrev2_30m", "p_run5_before_pullback2"]
    print("ratio event/ordinary, by window (* = q<0.05):")
    print(f"{'metric':<26}" + "".join(f"{f'{a}-{b}h':>9}" for a, b in WINDOWS))
    for met in key:
        line = f"{met:<26}"
        for a, b in WINDOWS:
            r = next((r for r in sec2 if r["window"] == f"{a}-{b}h" and r["metric"] == met), None)
            line += f"{(format(r['ratio'], '.2f') + ('*' if r['q_bh'] < 0.05 else ' ')) if r else '-':>9}"
        print(line)

    # trades in each window before a release: big-loss rate vs the hour-matched ordinary-day rate
    h_to = np.array([((majors_all[np.searchsorted(majors_all, x)] - x) / 3600) if np.searchsorted(majors_all, x) < len(majors_all) else np.inf for x in uin])
    hr = ((uin % 86400) // 3600).astype(int)
    om = cls == "none"
    rate_h = np.array([(big[om & (hr == h)].sum() + 2 * big[om].mean()) / ((om & (hr == h)).sum() + 2) for h in range(24)])
    sec3 = []
    for a, b in WINDOWS:
        m = (h_to > b) & (h_to <= a)
        n = int(m.sum()); o = int(big[m].sum()); e = float(rate_h[hr[m]].sum())
        lo, hi = (stats.chi2.ppf(0.025, 2 * o) / 2 if o else 0.0), stats.chi2.ppf(0.975, 2 * o + 2) / 2
        sec3.append({"window": f"{a}-{b}h", "trades": n, "big": o, "expected_big_hour_matched": e, "o_over_e": o / e if e else np.nan,
                     "o_over_e_ci": (lo / e if e else np.nan, hi / e if e else np.nan), "wr": float(win[m].mean()) if n else np.nan,
                     "usd_per_trade": boot_mean(p[m], td[m]) if n else None, "net": float(p[m].sum())})
    R["sec3_trades"] = sec3
    print("\ntrades entered in each window before a major release (big losses observed vs expected from the same UTC hours on ordinary days)")
    for r in sec3:
        u = r["usd_per_trade"] or (np.nan,) * 3
        print(f"  {r['window']:>8} trades {r['trades']:>4} big {r['big']:>2} expected {r['expected_big_hour_matched']:>5.1f}  O/E {r['o_over_e']:.2f} "
              f"[{r['o_over_e_ci'][0]:.2f},{r['o_over_e_ci'][1]:.2f}]  WR {100 * r['wr']:.1f}%  $/trade {u[0]:.0f} [{u[1]:.0f},{u[2]:.0f}]")

    # ---------------- 4. forensic: every big loss vs the winners
    F = [features(M, TB, M["fp"], uin[k], side[k], majors_all, other) for k in range(len(tr))]
    names = sorted({k for f in F for k in f})
    X = np.array([[f.get(n, np.nan) for n in names] for f in F], dtype=float)
    pickle.dump({"names": names, "X": X, "p": p, "uin": uin, "side": side}, open(OUT / "pre_news_features.pkl", "wb"))
    sec4 = []
    for j, n in enumerate(names):
        x = X[:, j]; lm = big & np.isfinite(x); wm = win & np.isfinite(x)
        if lm.sum() < 10:
            continue
        xl, xw = np.where(np.isinf(x[lm]), 1e6, x[lm]), np.where(np.isinf(x[wm]), 1e6, x[wm])
        U, pv = stats.mannwhitneyu(xl, xw)
        auc = U / (len(xl) * len(xw))
        bs = []
        for _ in range(400):
            a_ = RNG.choice(xl, len(xl)); b_ = RNG.choice(xw, len(xw))
            bs.append(stats.mannwhitneyu(a_, b_)[0] / (len(a_) * len(b_)))
        sec4.append({"feature": n, "auc": float(auc), "auc_ci": (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))), "p": float(pv),
                     "loser_median": float(np.median(xl)), "winner_median": float(np.median(xw)), "n_losers": int(lm.sum())})
    q = bh([r["p"] for r in sec4])
    for r, qq in zip(sec4, q):
        r["q_bh"] = float(qq)
    sec4.sort(key=lambda r: -abs(r["auc"] - 0.5))
    R["sec4_features"] = sec4
    print(f"\n=== 4. the {big.sum()} big losses vs {win.sum()} winners: each feature at entry (AUC 0.5 = no information) ===")
    for r in sec4[:25]:
        print(f"  {r['feature']:<24} AUC {r['auc']:.3f} [{r['auc_ci'][0]:.2f},{r['auc_ci'][1]:.2f}]  losers' median {r['loser_median']:>9.3f}  "
              f"winners' {r['winner_median']:>9.3f}  p {r['p']:.4f} q {r['q_bh']:.3f}")

    def col(n):
        return X[:, names.index(n)]
    W = win
    conds = {
        "major release later that day": col("major_later_today") > 0,
        "major release within 8 h": col("h_to_major") <= 8,
        "volatility high (ATR M15 > winners' P90)": col("atr_rel_M15") > np.nanpercentile(col("atr_rel_M15")[W], 90),
        "volatility low (ATR M15 < winners' P10)": col("atr_rel_M15") < np.nanpercentile(col("atr_rel_M15")[W], 10),
        "strong trend against us (ER M15 < winners' P10)": col("er_signed_M15") < np.nanpercentile(col("er_signed_M15")[W], 10),
        "strong trend (ADX M15 > winners' P90)": col("adx_M15") > np.nanpercentile(col("adx_M15")[W], 90),
        "few $2 retracements (zigzag 4h < winners' P10)": col("zigzag2_4h") < np.nanpercentile(col("zigzag2_4h")[W], 10),
        "rarely $2 our way (p_fav2 < winners' P10)": col("p_fav2_1h") < np.nanpercentile(col("p_fav2_1h")[W], 10),
        "volume high (M15 > winners' P90)": col("vol_rel_M15") > np.nanpercentile(col("vol_rel_M15")[W], 90),
        "volume low (M15 < winners' P10)": col("vol_rel_M15") < np.nanpercentile(col("vol_rel_M15")[W], 10),
        "sustained move against us (4h move < winners' P10)": col("move4h_signed") < np.nanpercentile(col("move4h_signed")[W], 10),
        "3+ M15 candles against us": col("run_against_M15") >= 3,
        "spread wide (> winners' P90)": col("spread_rel") > np.nanpercentile(col("spread_rel")[W], 90),
    }
    sec4c = []
    for n, m in conds.items():
        a, b = int((m & big).sum()), int((m & W).sum())
        pv = stats.fisher_exact([[a, big.sum() - a], [b, W.sum() - b]])[1]
        sec4c.append({"condition": n, "losers_pct": wilson(a, int(big.sum())), "winners_pct": wilson(b, int(W.sum())), "p": float(pv)})
    q = bh([r["p"] for r in sec4c])
    for r, qq in zip(sec4c, q):
        r["q_bh"] = float(qq)
    R["sec4_conditions"] = sec4c
    print("\nconditions at entry: share of big losses vs share of winners")
    for r in sec4c:
        print(f"  {r['condition']:<52} losers {100 * r['losers_pct'][0]:5.1f}% [{100 * r['losers_pct'][1]:.0f}-{100 * r['losers_pct'][2]:.0f}]"
              f"  winners {100 * r['winners_pct'][0]:5.1f}%  q {r['q_bh']:.3f}")

    # ---------------- 5. a market-condition filter, chosen on past years only and scored on the next year
    yr = np.array([dt.datetime.fromtimestamp(x, dt.timezone.utc).year for x in uin])
    rules = []                                                   # (family, description, blocked mask)
    for H in (0.5, 1, 2, 4, 6, 8, 12, 24):
        rules.append(("calendar", f"no entries {H} h before a major release", col("h_to_major") <= H))
    rules.append(("calendar", "no entries on a major-release day before the release", (col("major_later_today") > 0)))
    feat_rules = []
    for n in names:
        if n in ("h_to_major", "h_since_major", "major_later_today", "h_to_other_hi"):
            continue
        feat_rules.append(n)
    folds = [((2023, 2024), 2025), ((2023, 2024, 2025), 2026)]
    sec5 = {}
    for tr_years, te in folds:
        trm = np.isin(yr, tr_years); tem = yr == te
        cand = list(rules)
        for n in feat_rules:
            x = col(n)
            for tail in ("hi", "lo"):
                for qq in (80, 90, 95, 97.5):
                    th = np.nanpercentile(x[trm], qq if tail == "hi" else 100 - qq)
                    m = (x > th) if tail == "hi" else (x < th)
                    cand.append(("indicator", f"{n} {'>' if tail == 'hi' else '<'} {th:.3f} (train P{qq if tail == 'hi' else 100 - qq})", np.nan_to_num(m) > 0))
                    if qq in (80, 90):
                        for H in (4, 8, 24):
                            cand.append(("combined", f"within {H} h of a major release AND {n} {'>' if tail == 'hi' else '<'} {th:.3f}",
                                         (np.nan_to_num(m) > 0) & (col("h_to_major") <= H)))
        mask = np.array([c[2] for c in cand])
        gain_tr = -(mask[:, trm] @ p[trm]); gain_te = -(mask[:, tem] @ p[tem])
        out = {}
        for fam in ("calendar", "indicator", "combined"):
            ids = [i for i, c in enumerate(cand) if c[0] == fam]
            bi = max(ids, key=lambda i: gain_tr[i])
            m_te = mask[bi] & tem
            kept = tem & ~mask[bi]
            out[fam] = {"rule": cand[bi][1], "train_gain": float(gain_tr[bi]), "test_gain": float(gain_te[bi]),
                        "test_blocked": int(m_te.sum()), "test_big_avoided": int((m_te & big).sum()), "test_wins_blocked": int((m_te & win).sum()),
                        "test_net_base": float(p[tem].sum()), "test_dd_base": maxdd(p[tem]), "test_dd_filtered": maxdd(p[kept]),
                        "test_big_base": int((tem & big).sum()),
                        "top10_test_gains": [float(gain_te[i]) for i in sorted(ids, key=lambda i: -gain_tr[i])[:10]]}
            # snooping null: the best training gain this family finds when the P&L is shuffled among the training trades
            null = []
            ptr = p[trm]
            for _ in range(200):
                null.append(float(np.max(-(mask[ids][:, trm] @ RNG.permutation(ptr)))))
            out[fam]["train_gain_null_p"] = float(np.mean(np.array(null) >= gain_tr[bi]))
        # a logistic model on every feature: block the riskiest 5% of test entries
        from sklearn.linear_model import LogisticRegression
        Xf = np.where(np.isfinite(X), X, np.nan)
        med = np.nanmedian(Xf[trm], 0); Xf = np.where(np.isnan(Xf), med, Xf)
        mu, sd = Xf[trm].mean(0), Xf[trm].std(0) + 1e-9; Z = (Xf - mu) / sd
        lr = LogisticRegression(C=0.1, max_iter=2000, class_weight="balanced").fit(Z[trm], big[trm])
        sc = lr.predict_proba(Z)[:, 1]
        th = np.percentile(sc[trm], 95)
        m_te = (sc > th) & tem
        auc_te = stats.mannwhitneyu(sc[tem & big], sc[tem & win])[0] / ((tem & big).sum() * (tem & win).sum())
        out["logistic"] = {"rule": "logistic on all features, block the riskiest 5% (train threshold)", "test_auc": float(auc_te),
                           "test_gain": float(-(p[m_te]).sum()), "test_blocked": int(m_te.sum()), "test_big_avoided": int((m_te & big).sum()),
                           "test_wins_blocked": int((m_te & win).sum()), "test_dd_filtered": maxdd(p[tem & ~m_te])}
        sec5[f"train {tr_years[0]}-{tr_years[-1]} -> test {te}"] = out
    R["sec5"] = sec5
    print("\n=== 5. walk-forward: the best rule of each family chosen on the training years, scored on the next year ===")
    for fold, out in sec5.items():
        print(f" {fold}: base net {out['calendar']['test_net_base']:,.0f}, DD {out['calendar']['test_dd_base']:,.0f}, big losses {out['calendar']['test_big_base']}")
        for fam, r in out.items():
            extra = f" null p {r['train_gain_null_p']:.2f}; top-10 rules' test gains {[round(x) for x in r['top10_test_gains']]}" if "top10_test_gains" in r else f" test AUC {r['test_auc']:.2f}"
            print(f"   {fam:<10} {r['rule']}\n              train {r.get('train_gain', float('nan')):+,.0f}  TEST {r['test_gain']:+,.0f} "
                  f"(blocked {r['test_blocked']}: {r['test_big_avoided']} big losses, {r['test_wins_blocked']} wins; DD {r['test_dd_filtered']:,.0f}){extra}")

    # ---------------- the three live losses on PXBT's own candles: where they sit among the tester's winners
    P = candles_pxbt()
    P["fp"] = first_passage(P)
    PB = {m: aggregate(P, m) for m in TFS}
    live = []
    for nm, t, sd in LIVE:
        f = features(P, PB, P["fp"], ts(t), sd, majors_all, other)
        pct = {k: float(np.mean(np.nan_to_num(col(k)[win], nan=np.nan) < v) * 100) for k, v in f.items() if k in names and np.isfinite(v)}
        live.append({"trade": nm, "features": f, "pct_among_tester_winners": pct})
    R["live"] = live
    show = ["h_to_major", "atr_rel_M15", "adx_M15", "er_signed_M15", "run_against_M15", "vol_rel_M15", "zigzag2_4h", "p_fav2_1h", "p_adv10_first",
            "move4h_signed", "daymove_signed", "spread_rel"]
    print("\nthe three live losses (PXBT candles; percentile among the tester's winners)")
    for r in live:
        print("  " + r["trade"] + ": " + ", ".join(f"{k} {r['features'].get(k, np.nan):.2f} (P{r['pct_among_tester_winners'].get(k, np.nan):.0f})" for k in show))
    json.dump(R, open(OUT / "pre_news.json", "w"), indent=1, default=lambda o: None if isinstance(o, float) and not np.isfinite(o) else str(o))


if __name__ == "__main__":
    main()
