"""vsisa_engine.py - VSISA v1.30 (VSISA/mt5/VSISA.mq5, magic 88201, XAUUSD M5) as Turtle Trader VSISA's tester engine.

Zee 2026-12-13: "Build the VSISA engine now. It replaces UHV completely ... see if u can reuse the code".

A line-by-line translation of the EA's decision code (Detect, DetectFade, CamelDir / TrendDir, VolStats / SwingLen, Fire, RatchetCheck,
BreakEvenCheck, MlBar's exhaustion close and regime, the meta-label gate) run on 5-minute candles joined from Blueberry's 1-minute candles,
executed on Blueberry's real ticks. The ML models are the EA's own .mqh files, translated on import (vsisa_models.py). Execution follows
the conventions Turtle TV UHV's tester validated against MT5 (uhv_engine._play_mt5): the order is sent on the first tick of the new candle and
fills after MT5's random delay at the price of that moment; the stop is held at the broker and fills at the tick that crosses it; the target
pays exactly its price.

THIS IS A PYTHON PORT OF AN EA - A HYPOTHESIS until it matches MT5 trade by trade (CLAUDE.md; memory: feedback_use_mt5_tester_not_python_port).
mt5_check.py runs the same EA in MT5 on the same ticks and compares.

Per OnTick, in the EA's order: breakeven, ratchet (every tick); on a new candle: regime + exhaustion close (MlBar), the day-loss stop, the
cool-down, the session, InpMaxOpen; then Detect(+1), Detect(-1), DetectFade(+1), DetectFade(-1) - the first that finds a setup goes to Fire
and the candle is done (a vetoed Fire also ends it). Not translated (marked "MT5 only" on the page): OANDA volume, the retrace re-entry, the
test-bar exit, risk-% sizing and compounding, the DRL lot policy.
"""
from __future__ import annotations

import datetime as dt
import math
import re
from pathlib import Path

import numpy as np
from numba import njit

import sim
import uhv_engine
import uhv_ticks
import vsisa_models as VM

HERE = Path(__file__).resolve().parent
EA_SRC = HERE.parent / "mt5" / "VSISA.mq5"
PT = 1e-5                       # one point = $0.01 of gold (prices are stored x 1e-3)
BAR = 300                       # the EA's chart: M5

# ---------------------------------------------------------------- inputs: the EA's own, read from its source
TESTER = {   # Turtle Trader VSISA's own settings (not in the EA): how MT5's tester would execute it
    "InpVxDelay": ("1", "MT5 execution: 1 = random delay (MT5's 'Random delay', as every promoted test) · 0 = no delay"),
    "InpVxDelaySeed": ("1", "which random-delay draw (each seed is one possible MT5 run)"),
    "InpVxCommLot": ("0", "commission $ per lot, round trip (Blueberry: 0; Axi: about 4)"),
}
NOT_PORTED = {"InpOandaVolume", "InpOandaStrict", "InpRetrace", "InpRetraceBars", "InpRetraceTol", "InpRetraceMin", "InpRetraceMax",
              "InpRetraceQuiet", "InpTestExit", "InpTestWindow", "InpTestAvgBars", "InpRiskPct", "InpRiskMaxLots", "InpCompoundBase",
              "InpDrlMode", "InpDrlConst"}
NO_EFFECT = {"InpMagicNumber", "InpMlLog", "InpMlTag", "InpDashboard", "InpVerbose"}


def ea_inputs():
    """[{name, type, default, comment, group}] of VSISA.mq5, in its order, grouped by its //--- headings"""
    out, group = [], "General"
    for line in EA_SRC.read_text(encoding="utf-8", errors="ignore").splitlines():
        g = re.match(r"^//---\s*(.+?)\s*-*\s*$", line) or re.match(r'^input group\s+"=*\s*(.+?)\s*=*"', line)
        if g:
            group = re.sub(r"\(.*$", "", g.group(1)).strip(" -·=") or group
            continue
        m = re.match(r'^input\s+(\w+)\s+(\w+)\s*=\s*([^;]+);\s*(?://\s*(.*))?$', line)
        if not m:
            continue
        typ, name, dflt, com = m.group(1), m.group(2), m.group(3).strip().strip('"'), (m.group(4) or "").strip()
        com = re.sub(r"^" + name + r"\s*[—-]\s*", "", com)
        out.append({"name": name, "type": typ, "default": dflt, "comment": com, "group": group})
    out += [{"name": k, "type": "double" if k != "InpVxDelay" else "int", "default": v[0], "comment": v[1], "group": "Turtle Trader VSISA tester"}
            for k, v in TESTER.items()]
    return out


def ea_version():
    m = re.search(r'#property version\s+"([^"]+)"', EA_SRC.read_text(encoding="utf-8", errors="ignore"))
    return m.group(1) if m else "?"


DEFAULTS = {i["name"]: i["default"] for i in ea_inputs()}
SUPPORTED = {k for k in DEFAULTS if k not in NOT_PORTED and k not in NO_EFFECT}


def fv(inp, k):
    v = str((inp or {}).get(k, DEFAULTS.get(k, "0"))).strip().lower()
    return 1.0 if v == "true" else 0.0 if v == "false" else float(v)


# ---------------------------------------------------------------- time: the EA reads broker (server) time = New York + 7 h
def srv_off(t):
    """seconds to add to UTC for Blueberry's server clock: +3 h while New York is on summer time, +2 h otherwise (US rules since 2007)"""
    t = np.asarray(t, dtype=np.float64)
    off = np.full(t.shape, 7200.0)
    for y in range(2022, 2029):
        mar = dt.date(y, 3, 1); s = mar + dt.timedelta(days=(6 - mar.weekday()) % 7 + 7)
        nov = dt.date(y, 11, 1); e = nov + dt.timedelta(days=(6 - nov.weekday()) % 7)
        a = dt.datetime(s.year, s.month, s.day, 7, tzinfo=dt.timezone.utc).timestamp()      # 02:00 EST
        b = dt.datetime(e.year, e.month, e.day, 6, tzinfo=dt.timezone.utc).timestamp()      # 02:00 EDT
        off[(t >= a) & (t < b)] = 10800.0
    return off


# ---------------------------------------------------------------- candles and the EA's indicators (MT5's own definitions)
_C = {}


def _join(t1, o1, h1, l1, c1, v1, key):
    first = np.r_[0, np.flatnonzero(np.diff(key)) + 1]
    last = np.r_[first[1:], len(key)] - 1
    return (first, o1[first], np.maximum.reduceat(h1, first), np.minimum.reduceat(l1, first), c1[last], np.add.reduceat(v1, first))


def _sma(x, n):
    out = np.zeros(len(x))
    if len(x) >= n:
        cs = np.cumsum(np.r_[0.0, x])
        out[n - 1:] = (cs[n:] - cs[:-n]) / n
    return out


def _ema(x, n):
    k, out = 2.0 / (n + 1.0), np.empty(len(x))
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = x[i] * k + out[i - 1] * (1.0 - k)
    return out


def candles():
    """the M5 candles (UTC open times, bid OHLC, tick count), their first tick, MT5-style ATR(14) / ATR(200) / EMA(9) / EMA(50)"""
    if "m5" in _C:
        return _C["m5"]
    D = sim.data("year1")
    t1 = np.asarray(D["t1"], dtype=np.int64)
    o1, h1, l1, c1, v1 = (np.asarray(D[k], dtype=np.float64) for k in ("o1", "h1", "l1", "c1", "v1"))
    first, o, h, l, c, v = _join(t1, o1, h1, l1, c1, v1, t1 // BAR)
    t = (t1[first] // BAR) * BAR
    tr = np.r_[h[0] - l[0], np.maximum(h[1:], c[:-1]) - np.minimum(l[1:], c[:-1])]
    TK = uhv_ticks.load()
    ft = np.searchsorted(TK["t"], t.astype(np.float64))                      # each candle's first tick (the EA's OnTick on a new candle)
    C = {"t": t, "o": o, "h": h, "l": l, "c": c, "v": v, "ft": ft, "atr": _sma(tr, 14), "atr200": _sma(tr, 200), "e9": _ema(c, 9), "e50": _ema(c, 50),
         "t1": t1, "o1": o1, "h1": h1, "l1": l1, "c1": c1}
    _C["m5"] = C
    return C


def htf(minutes):
    """higher-timeframe candles on the SERVER clock (as MT5 builds them): (server key of each, high, low, close)"""
    key = ("htf", int(minutes))
    if key not in _C:
        C = candles()
        ts = C["t1"] + srv_off(C["t1"]).astype(np.int64)
        k = ts // (int(minutes) * 60)
        first, o, h, l, c, v = _join(C["t1"], C["o1"], C["h1"], C["l1"], C["c1"], np.ones(len(k)), k)
        _C[key] = (k[first], h, l, c)
    return _C[key]


# ---------------------------------------------------------------- LAW 9: the higher-timeframe trend (CamelDir / TrendDir)
def trend_dirs(inp, dec_t):
    """TrendDir() at each decision moment (UTC seconds): +1 / -1 / 0. Only completed higher-timeframe candles are read."""
    tf = int(fv(inp, "InpTrendTF"))
    out = np.zeros(len(dec_t), dtype=np.int64)
    if tf <= 0:
        return out
    tf = tf if tf in (1, 5, 15, 30, 60, 240, 1440) else 60
    keys, H, L, Cl = htf(tf)
    cur = (dec_t + srv_off(dec_t)).astype(np.int64) // (tf * 60)
    f = np.searchsorted(keys, cur)                                          # index of the forming candle (bar 0)
    mode, K = int(fv(inp, "InpTrendMode")), max(1, int(fv(inp, "InpCamelPivot")))
    look, nb = max(4 * K + 4, int(fv(inp, "InpCamelLook"))), max(3, int(fv(inp, "InpTrendBars")))
    memo = {}
    for j, fi in enumerate(f):
        fi = int(fi)
        if fi in memo:
            out[j] = memo[fi]
            continue
        if mode == 1:
            r = _camel(H, L, fi, K, look)
        else:
            a, b = fi - 1, fi - nb
            r = 0 if b < 0 else (1 if Cl[a] > Cl[b] else -1 if Cl[a] < Cl[b] else 0)
        memo[fi] = out[j] = r
    return out


@njit(cache=True)
def _camel(H, L, f, K, look):
    hi0 = hi1 = lo0 = lo1 = 0.0
    nh = nl = 0
    k = 1 + K
    while k < look and (nh < 2 or nl < 2):
        i = f - k
        if i - K < 0:
            break
        if nh < 2:
            ph = True
            for q in range(1, K + 1):
                if H[i] <= H[i + q] or H[i] <= H[i - q]:
                    ph = False
                    break
            if ph:
                if nh == 0:
                    hi0 = H[i]
                else:
                    hi1 = H[i]
                nh += 1
        if nl < 2:
            pl = True
            for q in range(1, K + 1):
                if L[i] >= L[i + q] or L[i] >= L[i - q]:
                    pl = False
                    break
            if pl:
                if nl == 0:
                    lo0 = L[i]
                else:
                    lo1 = L[i]
                nl += 1
        k += 1
    if nh < 2 or nl < 2:
        return 0
    if hi0 > hi1 and lo0 > lo1:
        return 1
    if hi0 < hi1 and lo0 < lo1:
        return -1
    return 0


# ---------------------------------------------------------------- Detect / DetectFade, for every candle at once (numba)
# rejection codes, in the EA's counters
REJ = {0: "setup found", 1: "setup bars not all closing one way", 2: "no loud (high-volume) setup bar", 3: "volume not rising into the turn",
       4: "no spread anomaly", 5: "last setup bar not loud enough (cap / effort)", 6: "no fake break of a recent extreme", 7: "reaction candle the wrong colour",
       8: "reaction body too small", 9: "reaction does not close at its extreme", 10: "reaction not quiet (volume too high)", 11: "no-supply test failed",
       12: "against the higher-timeframe trend", 13: "not enough history", 14: "volume yardstick not ready"}


@njit(cache=True)
def _swing_len(H, L, i, frm, side, piv, smin, cap_in):
    cap = max(smin + 1, cap_in)
    for k in range(frm + piv, frm + cap):
        p = True
        for q in range(1, piv + 1):
            a, b = i - (k - q) + 1, i - (k + q) + 1
            if b < 0:
                return cap
            if side > 0:
                if H[i - k + 1] <= H[a] or H[i - k + 1] <= H[b]:
                    p = False
                    break
            else:
                if L[i - k + 1] >= L[a] or L[i - k + 1] >= L[b]:
                    p = False
                    break
        if not p:
            continue
        ln = k - frm + 1
        if ln < smin:
            continue
        return ln
    return cap


@njit(cache=True)
def _vol_stats(H, L, V, i, frm, side, P):
    """VolStats(from) with bar k = candle i - k + 1. Returns ok, vmax, vavg, ravg, swing_px, span"""
    span = _swing_len(H, L, i, frm, side, int(P[1]), int(P[2]), int(P[3])) if P[0] == 1 else int(P[3])
    vmax, vavg, ravg, n = 0.0, 0.0, 0.0, 0
    sw = -1.0 if side > 0 else 1e18
    for k in range(frm, frm + span):
        j = i - k + 1
        if j < 0:
            break
        if side > 0:
            if H[j] > sw:
                sw = H[j]
        else:
            if L[j] < sw:
                sw = L[j]
        v = V[j]
        if v <= 0:
            continue
        if v > vmax:
            vmax = v
        vavg += v
        ravg += H[j] - L[j]
        n += 1
    if n < span // 2 or n < 5 or vmax <= 0:
        return False, vmax, 0.0, 0.0, sw, span
    return True, vmax, vavg / n, ravg / n, sw, span


@njit(cache=True)
def detect_all(O, H, L, C, V, TD, P):
    """Detect(side) and DetectFade(side) with candle i as bar 1, for every i and both sides (column 0 = buy, 1 = sell).
    P = the EA's inputs (see _params). Returns per [i, s]: found, rejection code, stop level, react ratio set?, react ratio, swing px,
    setup bars, loudest setup bar index, sweep level, fade found, fade stop, fade loud bar, fade sweep level, fade swing px"""
    n = len(C)
    found = np.zeros((n, 2), dtype=np.bool_); code = np.full((n, 2), 13, dtype=np.int64); sl = np.zeros((n, 2))
    rrs = np.zeros((n, 2), dtype=np.bool_); rrv = np.zeros((n, 2)); swp = np.zeros((n, 2)); nbs = np.zeros((n, 2), dtype=np.int64)
    loud = np.full((n, 2), -1, dtype=np.int64); swl = np.zeros((n, 2))
    ffound = np.zeros((n, 2), dtype=np.bool_); fsl = np.zeros((n, 2)); floud = np.full((n, 2), -1, dtype=np.int64); fswl = np.zeros((n, 2)); fswp = np.zeros((n, 2))
    (volwin, piv, smin, look, setup_auto, setup_min, setup_max, setup_bars, setup_gaps, rising, strict, bigmode, bigpct, bigavg, quietref, lowvol, minvol,
     bodyfrac, reactspread, confirm, testvol, testred, engulf, stopref, slbuf, wickmode, wickfrac, anomaly, anomalymax, capvol, closeloc, effortmin,
     fake, sweeplook, fademode, fadelook, fadepct, fadebig) = (P[0], P[1], P[2], P[3], P[4], P[5], P[6], P[7], P[8], P[9], P[10], P[11], P[12], P[13], P[14],
                                                               P[15], P[16], P[17], P[18], P[19], P[20], P[21], P[22], P[23], P[24], P[25], P[26], P[27], P[28],
                                                               P[29], P[30], P[31], P[32], P[33], P[34], P[35], P[36], P[37])
    for i in range(10, n):
        for s in range(2):
            side = 1 if s == 0 else -1
            vmax = vavg = ravg = sw = vsetup = lvl = ext = rng1 = vref = 0.0
            span = 0
            jr = i
            # ---------------- Detect
            rr = 3 if confirm == 1 else (2 if confirm == 2 else 1)
            nb = max(2, min(3, int(setup_bars)))
            ok = True
            if setup_auto == 1:
                run, gaps, last = 0, 0, 0
                for k in range(rr + 1, rr + max(int(setup_min), int(setup_max)) + 1):
                    j = (i + 1 - (k))
                    if j < 0:
                        break
                    ours = (C[j] < O[j]) if side > 0 else (C[j] > O[j])
                    if not ours:
                        if k == rr + 1 or gaps >= setup_gaps:
                            break
                        gaps += 1
                        run += 1
                        continue
                    run += 1
                    last = run
                run = last
                if run < max(2, int(setup_min)):
                    code[i, s] = 1
                    ok = False
                else:
                    nb = run
            r = rr
            c0 = r + 1
            if ok:
                need = c0 + nb + int(look) + 2
                if i + 2 < need + int(look):
                    code[i, s] = 13
                    ok = False
            if ok:
                vs_ok, vmax, vavg, ravg, sw, span = _vol_stats(H, L, V, i, c0 + nb, side, P)
                if not vs_ok:
                    code[i, s] = 14
                    ok = False
            if ok:
                swp[i, s] = sw
                vsum, worst, best, bestk = 0.0, 1.0, 0.0, -1
                ext = L[(i + 1 - (c0))] if side > 0 else H[(i + 1 - (c0))]
                dgaps = 0
                for q in range(nb):
                    k = c0 + q
                    j = (i + 1 - (k))
                    if strict == 1 or setup_auto == 1:
                        ours = (C[j] < O[j]) if side > 0 else (C[j] > O[j])
                        if not ours:
                            if dgaps >= setup_gaps:
                                code[i, s] = 1
                                ok = False
                                break
                            dgaps += 1
                    v = V[j]
                    if v <= 0:
                        code[i, s] = 14
                        ok = False
                        break
                    ld = v / vmax
                    if q == 0 or ld < worst:
                        worst = ld
                    if ld > best:
                        best, bestk = ld, j
                    if bigmode == 0 and v < bigpct * vmax:
                        code[i, s] = 2
                        ok = False
                        break
                    if v < bigavg * vavg:
                        code[i, s] = 2
                        ok = False
                        break
                    if rising == 1 and q > 0 and v >= V[(i + 1 - (c0))]:
                        code[i, s] = 3
                        ok = False
                        break
                    vsum += v
                    if side > 0:
                        ext = min(ext, L[j])
                    else:
                        ext = max(ext, H[j])
                if ok:
                    vsetup = vsum / nb
                    if bigmode == 1 and best < bigpct:
                        code[i, s] = 2
                        ok = False
                if ok and anomaly == 1:
                    if ravg <= 0 or H[(i + 1 - (c0))] - L[(i + 1 - (c0))] > anomalymax * ravg:
                        code[i, s] = 4
                        ok = False
                if ok and capvol > 0:
                    if vavg <= 0 or V[(i + 1 - (c0))] < capvol * vavg:
                        code[i, s] = 5
                        ok = False
                if ok and effortmin > 0:
                    # g_eff_avg: average volume per point of range over the swing window
                    eff, ne = 0.0, 0
                    for k in range(c0 + nb, c0 + nb + span):
                        j = (i + 1 - (k))
                        if j < 0:
                            break
                        rg = H[j] - L[j]
                        if V[j] > 0 and rg > 0:
                            eff += V[j] / rg
                            ne += 1
                    ea = eff / ne if ne > 0 else 0.0
                    rc = H[(i + 1 - (c0))] - L[(i + 1 - (c0))]
                    if rc <= 0 or ea <= 0 or V[(i + 1 - (c0))] / rc < effortmin * ea:
                        code[i, s] = 5
                        ok = False
                lvl = 0.0
                if ok and fake == 1:
                    lvl = L[(i + 1 - (c0 + nb))] if side > 0 else H[(i + 1 - (c0 + nb))]
                    for k in range(c0 + nb, c0 + nb + int(sweeplook)):
                        j = (i + 1 - (k))
                        if j < 0:
                            break
                        if side > 0:
                            lvl = min(lvl, L[j])
                        else:
                            lvl = max(lvl, H[j])
                    if side > 0:
                        if ext >= lvl or C[(i + 1 - (r))] <= lvl:
                            code[i, s] = 6
                            ok = False
                    else:
                        if ext <= lvl or C[(i + 1 - (r))] >= lvl:
                            code[i, s] = 6
                            ok = False
                jr = (i + 1 - (r))
                if ok:
                    if (side > 0 and not (C[jr] > O[jr])) or (side < 0 and not (C[jr] < O[jr])):
                        code[i, s] = 7
                        ok = False
                rng1 = H[jr] - L[jr]
                if ok and rng1 <= 0:
                    code[i, s] = 8
                    ok = False
                if ok and abs(C[jr] - O[jr]) < bodyfrac * rng1:
                    code[i, s] = 8
                    ok = False
                if ok:
                    rrs[i, s] = True
                    rrv[i, s] = rng1 / ravg if ravg > 0 else 0.0
                    if reactspread > 0 and (ravg <= 0 or rng1 < reactspread * ravg):
                        code[i, s] = 8
                        ok = False
                if ok and closeloc > 0:
                    loc = (C[jr] - L[jr]) / rng1 if side > 0 else (H[jr] - C[jr]) / rng1
                    if loc < closeloc:
                        code[i, s] = 9
                        ok = False
                if ok and engulf == 1:
                    if (side > 0 and C[jr] <= H[(i + 1 - (c0))]) or (side < 0 and C[jr] >= L[(i + 1 - (c0))]):
                        code[i, s] = 9
                        ok = False
                if ok:
                    v1 = V[jr]
                    vref = vavg if quietref == 1 else vsetup
                    quiet = v1 <= lowvol * vref
                    if minvol > 0 and v1 < minvol * vref:
                        code[i, s] = 10
                        ok = False
                    if ok:
                        upper = H[jr] - max(O[jr], C[jr])
                        lower = min(O[jr], C[jr]) - L[jr]
                        wick = lower >= wickfrac * rng1 if side > 0 else upper >= wickfrac * rng1
                        if wickmode == 1 and not wick:
                            code[i, s] = 10
                            ok = False
                        elif not quiet and not (wickmode == 2 and wick):
                            code[i, s] = 10
                            ok = False
                if ok and (confirm == 1 or confirm == 2):
                    tb = (i + 1 - (2 if confirm == 1 else 1))
                    vt = V[tb]
                    if vt <= 0 or vt > testvol * vref:
                        code[i, s] = 11
                        ok = False
                    if ok and testred == 1 and not ((C[tb] < O[tb]) if side > 0 else (C[tb] > O[tb])):
                        code[i, s] = 11
                        ok = False
                    if ok and ((side > 0 and L[tb] <= ext) or (side < 0 and H[tb] >= ext)):
                        code[i, s] = 11
                        ok = False
                    if ok and confirm == 1:
                        if side > 0:
                            if not (C[i] > O[i]) or C[(i + 1 - (1))] <= C[(i + 1 - (2))]:
                                code[i, s] = 11
                                ok = False
                        else:
                            if not (C[i] < O[i]) or C[(i + 1 - (1))] >= C[(i + 1 - (2))]:
                                code[i, s] = 11
                                ok = False
                if ok and TD[i] != 0 and TD[i] != side:
                    code[i, s] = 12
                    ok = False
                if ok:
                    if stopref == 0:
                        sref = L[jr] if side > 0 else H[jr]
                    else:
                        sref = min(ext, L[jr]) if side > 0 else max(ext, H[jr])
                    if confirm == 1 or confirm == 2:
                        deep = 2 if confirm == 1 else 1
                        for k in range(1, deep + 1):
                            if side > 0:
                                sref = min(sref, L[(i + 1 - (k))])
                            else:
                                sref = max(sref, H[(i + 1 - (k))])
                    sl[i, s] = sref - slbuf if side > 0 else sref + slbuf
                    found[i, s] = True
                    code[i, s] = 0
                    nbs[i, s] = nb
                    loud[i, s] = bestk
                    swl[i, s] = lvl
            # ---------------- DetectFade (only ever looked at when Detect found nothing on either side; the loop decides)
            if fademode != 1:
                continue
            r = 1
            jr = (i + 1 - (r))
            if (side > 0 and not (C[jr] > O[jr])) or (side < 0 and not (C[jr] < O[jr])):
                continue
            rng = H[jr] - L[jr]
            if rng <= 0 or abs(C[jr] - O[jr]) < bodyfrac * rng:
                continue
            v1 = V[jr]
            if v1 <= 0:
                continue
            prev = -1
            for k in range(r + 1, r + int(fadelook) + 1):
                j = (i + 1 - (k))
                if j < 0:
                    break
                if ((C[j] > O[j]) if side > 0 else (C[j] < O[j])):
                    prev = j
                    break
            if prev < 0 or V[prev] <= 0 or v1 > fadepct * V[prev]:
                continue
            vs_ok, vmax, vavg, ravg, sw, span = _vol_stats(H, L, V, i, r + 1, side, P)
            if not vs_ok:
                continue
            opp, oppj = 0.0, -1
            for k in range(r + 1, r + int(fadelook) + 1):
                j = (i + 1 - (k))
                if j < 0:
                    break
                if ((C[j] < O[j]) if side > 0 else (C[j] > O[j])) and V[j] > opp:
                    opp, oppj = V[j], j
            if opp <= 0 or vmax <= 0 or opp < fadebig * vmax:
                continue
            lvl = 0.0
            if fake == 1:
                lvl = L[(i + 1 - (r + 1))] if side > 0 else H[(i + 1 - (r + 1))]
                for k in range(r + 1, r + 1 + int(sweeplook)):
                    j = (i + 1 - (k))
                    if j < 0:
                        break
                    lvl = min(lvl, L[j]) if side > 0 else max(lvl, H[j])
                lx = L[jr] if side > 0 else H[jr]
                for k in range(r, r + int(fadelook) + 1):
                    j = (i + 1 - (k))
                    if j < 0:
                        break
                    lx = min(lx, L[j]) if side > 0 else max(lx, H[j])
                if side > 0:
                    if lx > lvl or C[jr] <= lvl:
                        continue
                else:
                    if lx < lvl or C[jr] >= lvl:
                        continue
            ffound[i, s] = True
            fsl[i, s] = L[jr] - slbuf if side > 0 else H[jr] + slbuf
            floud[i, s] = oppj
            fswl[i, s] = lvl
            fswp[i, s] = sw
    return found, code, sl, rrs, rrv, swp, nbs, loud, swl, ffound, fsl, floud, fswl, fswp


def _params(inp):
    g = lambda k: fv(inp, k)   # noqa: E731
    return np.array([g("InpVolWindow"), g("InpSwingPivot"), g("InpSwingMin"), g("InpVolLookback"), g("InpSetupAuto"), g("InpSetupMin"), g("InpSetupMax"),
                     g("InpSetupBars"), g("InpSetupGaps"), g("InpRisingVol"), g("InpStrictDir"), g("InpBigMode"), g("InpBigPct"), g("InpBigAvg"),
                     g("InpQuietRef"), g("InpLowVolPct"), g("InpMinVolPct"), g("InpBodyFrac"), g("InpReactSpread"), g("InpConfirmMode"),
                     g("InpTestVolPct"), g("InpTestRed"), g("InpEngulf"), g("InpStopRef"), g("InpSlBufPts") * PT * g("InpPtsScale"), g("InpWickMode"),
                     g("InpWickFrac"), g("InpAnomaly"), g("InpAnomalyMax"), g("InpCapVol"), g("InpCloseLoc"), g("InpEffortMin"), g("InpFakeBreak"),
                     g("InpSweepLook"), g("InpFadeMode"), g("InpFadeLook"), g("InpFadePct"), g("InpFadeBigPct")], dtype=np.float64)


DET_KEYS = ("InpVolWindow", "InpSwingPivot", "InpSwingMin", "InpVolLookback", "InpSetupAuto", "InpSetupMin", "InpSetupMax", "InpSetupBars", "InpSetupGaps",
            "InpRisingVol", "InpStrictDir", "InpBigMode", "InpBigPct", "InpBigAvg", "InpQuietRef", "InpLowVolPct", "InpMinVolPct", "InpBodyFrac",
            "InpReactSpread", "InpConfirmMode", "InpTestVolPct", "InpTestRed", "InpEngulf", "InpStopRef", "InpSlBufPts", "InpPtsScale", "InpWickMode",
            "InpWickFrac", "InpAnomaly", "InpAnomalyMax", "InpCapVol", "InpCloseLoc", "InpEffortMin", "InpFakeBreak", "InpSweepLook", "InpFadeMode",
            "InpFadeLook", "InpFadePct", "InpFadeBigPct", "InpTrendTF", "InpTrendBars", "InpTrendMode", "InpCamelPivot", "InpCamelLook")


def detections(inp):
    """the setups of every candle for these detection inputs (cached: moving an exit or money setting does not redo them)"""
    key = ("det",) + tuple(fv(inp, k) for k in DET_KEYS)
    if key not in _C:
        C = candles()
        n = len(C["t"])
        dec_t = np.r_[C["t"][1:], C["t"][-1] + BAR].astype(np.float64)          # decision for candle i = the open of candle i + 1
        TD = trend_dirs(inp, dec_t)
        _C[key] = detect_all(C["o"], C["h"], C["l"], C["c"], C["v"], TD, _params(inp)) + (TD,)
        while len([k for k in _C if k[0] == "det"]) > 8:
            _C.pop(next(k for k in _C if k[0] == "det"))
    return _C[key]


# ---------------------------------------------------------------- the ML features (MlFeatures / MlRegFeat / MlBar), bar = candle index of "bar 1"
def _er(c, i, n=14):
    if i - n < 0:
        return 0.0
    path = float(np.sum(np.abs(np.diff(c[i - n:i + 1]))))
    return abs(c[i] - c[i - n]) / path if path > 0 else 0.0


def _rvol(c, i, n=14):
    if i - n < 0:
        return 0.0
    r = np.log(c[i - n + 1:i + 1] / c[i - n:i])
    return float(np.std(r, ddof=1))


def _regime(C, i):
    atr, a2 = C["atr"][i], C["atr200"][i]
    if atr <= 0 or a2 <= 0:
        return None
    return VM.regime_of([_er(C["c"], i), atr / a2, _rvol(C["c"], i)])


# ---------------------------------------------------------------- execution on the ticks (numba): stop at the broker, ratchet, breakeven
@njit(cache=True)
def trade_open(ts):
    """Blueberry XAUUSD's trade session on the server clock (bb_symbol_spec.csv): Mon-Thu 01:01-23:59, Fri 01:01-23:58; quotes only from 01:00.
    Outside it MT5 neither fills a stop / target nor accepts a market order (measured: stops waited for 01:01:00)."""
    sec = int(ts) % 86400
    d = (int(ts) // 86400 + 4) % 7                                    # 0 = Sunday
    if d == 0 or d == 6:
        return False
    return sec >= 3660 and sec < (86280 if d == 5 else 86340)


@njit(cache=True)
def _walk(T, B, A, j0, j1, side, op, sl, tp, rrisk, be_r, r_start, r_step, srv0):
    """ticks j0..j1 (inclusive) of an open position. Each tick inside the trade session: the broker's stop, then its target, both filled at the
    tick that crosses them (MT5 2026-12-13: a target gapped through paid the better price); then the EA's breakeven and ratchet (effective from
    the next tick). Returns (exit tick or -1, exit price, why, sl). Prices in points (x 1e5)."""
    for j in range(j0, j1 + 1):
        px = math.floor((B[j] if side > 0 else A[j]) * 1e5 + 0.5)
        if trade_open(T[j] + srv0):
            if (px - sl) * side <= 0:
                return j, px, 1, sl
            if tp > 0 and (px - tp) * side >= 0:
                return j, px, 5, sl
        if be_r > 0:
            risk = abs(op - sl)
            if risk > 0 and (px - op) * side >= be_r * risk and (sl - op) * side < 0:
                sl = op
        if r_start > 0 and r_step > 0 and rrisk > 0:
            g = (px - op) * side / rrisk
            if g >= r_start:
                lock = r_start + math.floor((g - r_start) / r_step) * r_step
                if lock > 0:
                    want = math.floor(op + side * lock * rrisk + 0.5)
                    if (want - sl) * side > 0 and (px - want) * side > 0:
                        sl = want
    return -1, 0.0, 0, sl


def simulate(inputs, ds="year1", chart=False, lab=None, lego=None, skip_idle_ticks=True, prune=(), **extra):
    """VSISA v1.30 on every closed M5 candle of the data. Returns (trade rows, setups, counts) in the Turtle TV tester's shape:
    rows [side, t_in, fill, sl, t_out, exit, usd, swap, 0, 0, 0, 0, 0, why, points, best R, worst R, risk $, 0, 0];
    setups [(candle time, side, kind 0 setup / 1 fade, high, low, level, found-and-taken)]; counts = the EA's funnel."""
    inp = {**DEFAULTS, **(inputs or {})}
    C = candles()
    TK = uhv_ticks.load()
    TT, BB, AA = TK["t"], TK["bid"], TK["ask"]
    t, o, h, l, c, v, ft = C["t"], C["o"], C["h"], C["l"], C["c"], C["v"], C["ft"]
    n = len(t)
    (found, code, slv, rrs, rrv, swp, nbs, loud, swl, ffound, fsl, floud, fswl, fswp, TD) = detections(inp)
    g = lambda k: fv(inp, k)   # noqa: E731
    pts = g("InpPtsScale")
    buys, sells = g("InpBuys") > 0.5, g("InpSells") > 0.5
    maxopen, cool_bars = int(g("InpMaxOpen")), int(g("InpCoolBars"))
    sess_from, sess_to = int(g("InpSessFrom")), int(g("InpSessTo"))
    min_sl, max_sl = g("InpMinSlPts") * pts, g("InpMaxSlPts") * pts            # points
    tgt_mode, tgt_r, tgt_pts, tgt_min, tgt_max = int(g("InpTargetMode")), g("InpTargetR"), g("InpTargetPts") * pts, g("InpTgtMinR"), g("InpTgtMaxR")
    be_r, r_start, r_step = g("InpBreakEvenR"), g("InpRatchetStart"), g("InpRatchetStep")
    lots0, tickets = g("InpLots"), max(1, int(g("InpTickets")))
    size_spread, t1_, t2_, m0_, m1_, m2_ = g("InpSizeBySpread") > 0.5, g("InpSizeT1"), g("InpSizeT2"), g("InpSizeM0"), g("InpSizeM1"), g("InpSizeM2")
    meta_on, meta_thr = int(g("InpMetaMode")) > 0, g("InpMetaThr")
    reg_on, reg_mask = int(g("InpRegimeMode")) > 0, int(g("InpRegSkipMask"))
    exh_on, exh_thr = int(g("InpExhMode")) > 0, g("InpExhThr")
    day_stop = g("InpDayLossStop")
    delay_on, seed, comm = int(g("InpVxDelay")) == 1, int(g("InpVxDelaySeed")), g("InpVxCommLot")
    dtk = np.minimum(np.r_[ft[1:], len(TT) - 1], len(TT) - 1)
    dec_srv = (np.asarray(TT[dtk], dtype=np.float64) + srv_off(np.asarray(TT[dtk], dtype=np.float64))).astype(np.int64)   # server clock of each decision tick
    cnt = {k: 0 for k in ("candles", "checked", "cool", "session", "busy", "day_stop", "setups", "fades", "fired", "risk_refused", "target_refused",
                          "meta_veto", "regime_veto", "exhaustion_closes", "open_at_end", "market_closed")}
    rej = {}
    rows, su, info = [], [], []
    open_pos = []                                                              # (fill tick, exit tick) of positions (tickets) still in play
    cool, regime, react_ratio = 0, -1, 0.0
    day_key, day_pnl = None, 0.0
    closed = []                                                                # (exit tick, usd) for the day-loss stop
    for i in range(10, n - 1):
        a = int(ft[i + 1])                                                     # the first tick of the next candle: OnTick on a new candle
        if a >= len(TT):
            break
        cnt["candles"] += 1
        # MlBar: the regime of the candle that just closed (kept when it cannot be computed, as the EA does)
        if reg_on:
            r_ = _regime(C, i)
            if r_ is not None:
                regime = r_
        open_pos = [p for p in open_pos if p[1] > a]                            # stopped / exhausted on or before this tick: gone
        if day_stop > 0:
            dk = int(dec_srv[i] // 86400)
            if dk != day_key:
                day_key = dk
            d0 = dk * 86400
            pnl_today = sum(u for (xt, u, xs) in closed if xs >= d0 and xt <= a)
            if pnl_today <= -day_stop:
                cnt["day_stop"] += 1
                continue
        if cool > 0:
            cool -= 1
            cnt["cool"] += 1
            continue
        hr = int(dec_srv[i] % 86400) // 3600
        insess = (sess_from <= hr < sess_to) if sess_from <= sess_to else (hr >= sess_from or hr < sess_to)
        if not insess:
            cnt["session"] += 1
            continue
        if len(open_pos) >= maxopen:
            cnt["busy"] += 1
            continue
        cnt["checked"] += 1
        pick = None
        if buys:
            if rrs[i, 0]:
                react_ratio = rrv[i, 0]
            if found[i, 0]:
                pick = (1, 0, False)
            else:
                rej[code[i, 0]] = rej.get(code[i, 0], 0) + 1
        if pick is None and sells:
            if rrs[i, 1]:
                react_ratio = rrv[i, 1]
            if found[i, 1]:
                pick = (-1, 1, False)
            else:
                rej[code[i, 1]] = rej.get(code[i, 1], 0) + 1
        if pick is None and buys and ffound[i, 0]:
            pick = (1, 0, True)
        if pick is None and sells and ffound[i, 1]:
            pick = (-1, 1, True)
        if pick is None:
            continue
        side, s, fade = pick
        cnt["fades" if fade else "setups"] += 1
        sl_lvl = (fsl if fade else slv)[i, s]
        swing = (fswp if fade else swp)[i, s]
        lvl = (fswl if fade else swl)[i, s]
        lb = int((floud if fade else loud)[i, s])
        su.append((int(t[i]), side, 1 if fade else 0, float(h[i]), float(l[i]), float(lvl), 0))
        # ---------------- Fire
        if reg_on and regime >= 0 and ((reg_mask >> regime) & 1) == 1:
            cnt["regime_veto"] += 1
            continue
        if not trade_open(float(dec_srv[i])):                                   # the decision tick is in the quote-only minute: MT5 refuses the order
            cnt["market_closed"] += 1
            continue
        entry = math.floor((AA[a] if side > 0 else BB[a]) * 1e5 + 0.5)        # points
        slp = math.floor(sl_lvl * 1e5 + 0.5)
        risk = abs(entry - slp)
        if risk < min_sl:
            risk = min_sl
            slp = entry - side * risk
        if risk > max_sl:
            cnt["risk_refused"] += 1
            continue
        tp = 0.0
        if tgt_mode == 1:
            tp = entry + side * tgt_pts
        elif tgt_mode == 2:
            tp = math.floor(swing * 1e5 + 0.5)
        elif tgt_r > 0:
            tp = entry + side * tgt_r * risk
        if tp > 0 and tgt_mode != 0:
            reward = (tp - entry) * side
            if reward <= 0 or reward < tgt_min * risk:
                cnt["target_refused"] += 1
                continue
            if tgt_max > 0 and reward > tgt_max * risk:
                tp = entry + side * tgt_max * risk
        if tp > 0:
            tp = float(math.floor(tp + 0.5))
        lots = lots0
        if size_spread:
            lots = lots0 * (m2_ if react_ratio >= t2_ else m1_ if react_ratio >= t1_ else m0_)
            lots = max(0.01, math.floor(lots / 0.01 + 0.5) * 0.01)
        lots = round(max(0.01, round(lots / 0.01) * 0.01), 2)
        if meta_on:
            atr = max(C["atr"][i], PT)
            a2 = C["atr200"][i]
            e50b = C["e50"][i - 5] if i >= 5 else C["e50"][i]
            srv = int(TT[a] + srv_off(np.array([TT[a]]))[0])
            f = [side, risk * PT / atr, min(abs(tp - entry) / risk, 20) if (tp > 0 and risk > 0) else 0, _er(c, i), atr / a2 if a2 > 0 else 1,
                 side * (c[i] - C["e50"][i]) / atr, side * (c[i] - C["e9"][i]) / atr, side * (C["e50"][i] - e50b) / atr, (srv % 86400) // 3600,
                 ((srv // 86400) + 4) % 7, (float(AA[a]) - float(BB[a])) / PT, react_ratio, 1.0 if fade else 0.0, TD[i] * side, (h[i] - l[i]) / atr]
            if VM.meta_score(f) < meta_thr:
                cnt["meta_veto"] += 1
                continue
        # ---------------- the order: sent on tick a, filled after MT5's random delay
        D = uhv_engine._mt5_delay(int(round(float(TT[a]) * 1000)), side, seed) if delay_on else 0
        fi = a
        while fi + 1 < len(TT) and TT[fi + 1] <= TT[a] + D + 1e-6:
            fi += 1
        op = math.floor((AA[fi] if side > 0 else BB[fi]) * 1e5 + 0.5)
        rrisk = abs(tp - op) / tgt_r if (tp > 0 and tgt_r > 0) else abs(op - slp)
        sl_cur, why, xt, xp = float(slp), 0, -1, 0.0
        srv0 = float(srv_off(np.array([TT[fi]]))[0])
        ob = i + 1                                                             # the candle the position opened in
        nxt = ob + 1
        j = fi + 1
        best_px, worst_px = 0.0, 0.0
        while True:
            jend = int(ft[nxt]) - 1 if nxt < n else len(TT) - 1               # up to the last tick before the next candle
            if jend >= j:
                xt, xp, why, sl_cur = _walk(TT, BB, AA, j, jend, side, float(op), sl_cur, float(tp), float(rrisk), be_r, r_start, r_step, srv0)
                if xt >= 0:
                    break
            if nxt >= n:
                xt, xp, why = len(TT) - 1, math.floor((BB[-1] if side > 0 else AA[-1]) * 1e5 + 0.5), 8
                cnt["open_at_end"] += 1
                break
            b = int(ft[nxt])                                                   # first tick of a new candle: the broker's stop, BE / ratchet, then MlBar
            if b <= fi:                                                        # (the delayed fill came after this candle opened)
                j = max(j, fi + 1)
                nxt += 1
                continue
            xt, xp, why, sl_cur = _walk(TT, BB, AA, b, b, side, float(op), sl_cur, float(tp), float(rrisk), be_r, r_start, r_step, srv0)
            if xt >= 0:
                break
            if exh_on and trade_open(float(TT[b]) + srv0):                      # a market close outside the session fails; the EA tries again next candle
                px = math.floor((BB[b] if side > 0 else AA[b]) * 1e5 + 0.5)
                if (px - op) * side > 0:                                       # POSITION_PROFIT > 0
                    k1 = nxt - 1
                    bars = nxt - ob
                    atr = max(C["atr"][k1], PT)
                    a2 = C["atr200"][k1]
                    rk = abs(op - sl_cur) if sl_cur > 0 else atr / PT
                    rk = rk if rk > 0 else atr / PT
                    seg = slice(nxt - max(1, bars), nxt)
                    bst = (np.max(h[seg]) if side > 0 else np.min(l[seg])) * 1e5
                    fr = side * (px - op) / rk
                    mr = max(fr, side * (bst - op) / rk)
                    srv = int(TT[b] + srv0)
                    e = [side, bars, fr, mr, mr - fr, _er(c, k1), side * (c[k1] - C["e50"][k1]) / atr, side * (c[k1] - C["e9"][k1]) / atr,
                         atr / a2 if a2 > 0 else 1, side * (px - sl_cur) / rk if sl_cur > 0 else 0, side * (c[k1] - o[k1]) / atr, (srv % 86400) // 3600,
                         side * (tp - px) / rk if tp > 0 else 0]
                    if VM.exh_prob(e) >= exh_thr:
                        xt, xp, why = b, px, 20
                        cnt["exhaustion_closes"] += 1
                        break
            j = b + 1
            nxt += 1
        if why == 1 and sl_cur != slp:                                         # the stop that hit had been moved: breakeven or the ratchet
            why = 7 if sl_cur == op else 6
        pnl_pts = (xp - op) * side
        usd = pnl_pts * lots * tickets - comm * lots * tickets                    # 1 point = $0.01 x 100 oz = $1 a lot
        seg = slice(fi, xt + 1)
        if side > 0:
            mfe = (float(np.max(BB[seg])) * 1e5 - op) if xt > fi else 0.0
            mae = (float(np.min(BB[seg])) * 1e5 - op) if xt > fi else 0.0
        else:
            mfe = (op - float(np.min(AA[seg])) * 1e5) if xt > fi else 0.0
            mae = (op - float(np.max(AA[seg])) * 1e5) if xt > fi else 0.0
        r0 = abs(op - slp) or 1.0
        rows.append([side, float(TT[a]), op * PT, slp * PT, float(TT[xt]), xp * PT, round(usd, 2), 0, 0, 0, 0, 0, 0, why, pnl_pts / 10.0,
                     mfe / r0, min(mae, 0.0) / r0, r0 * lots * tickets, 0, 0])
        info.append({"loud_t": int(t[lb]) if lb >= 0 else None, "react_t": int(t[i]), "lvl": float(lvl) if lvl else None, "fade": bool(fade),
                     "bars": int(nbs[i, s]) if not fade else 0, "tp": tp * PT, "lots": lots})
        su[-1] = su[-1][:6] + (1,)
        for _ in range(tickets):
            open_pos.append((fi, xt))
        closed.append((xt, usd, int(TT[xt] + srv0)))
        cnt["fired"] += 1
        cool = cool_bars
    tr = np.array(rows, dtype=np.float64) if rows else np.zeros((0, 20))
    cnt.update({"rejected: " + REJ.get(int(k), str(k)): int(nr) for k, nr in sorted(rej.items(), key=lambda x: -x[1])})
    LAST["rows"], LAST["info"] = tr, info
    return tr, su, cnt


LAST = {"rows": None, "info": []}


def trade_info(tr):
    """per row of the last simulate(): the loudest setup candle, the reaction candle, the swept level (for the chart's marks)"""
    return LAST["info"] if LAST["rows"] is tr else [None] * len(tr)
