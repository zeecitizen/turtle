"""Riley Coleman opening-reversal strategy: Python research backtester.

Follows "Requirements Specification - Opening reversal Expert Advisor v1.0" (riley coleman strategy/Requirements-Specification.pdf):
signal pages 7-13 (zones, impulse, break, retest, confirmation, entry, target room), risk page 14, exits page 17, inputs pages 20-21,
fill model SIM-01 (page 21). Broker plumbing (order reconciliation, ownership, recovery, faults; pages 15-16, 18, 25) is out of scope:
it cannot change a backtest.

THIS IS A PYTHON BACKTEST - A HYPOTHESIS, NOT A PROMOTION (CLAUDE.md). Data: Blueberry MT5 1-minute bid candles of the
NAS100 / SP500 index CFDs (mt5/RileyIndexExport.mq5 -> riley/import_blueberry.py), not MNQ/MES exchange futures. No exchange volume.

Departures from the spec, stated openly:
  * no economic calendar: the news blackout is off (optionally a crude daily 09:58-10:03 freeze, NewsFreeze)
  * 1-minute OHLC fills: a bar that could hit two levels is resolved against us and counted ("ambiguous")
  * partial exits need >= 2 contracts; R results use one contract
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

NY = ZoneInfo("America/New_York")
DATA = Path(__file__).resolve().parent / "data"

# NYSE full holidays (cash market closed) 2022-2026
HOLIDAYS = {date.fromisoformat(s) for s in """
2022-01-17 2022-02-21 2022-04-15 2022-05-30 2022-06-20 2022-07-04 2022-09-05 2022-11-24 2022-12-26
2023-01-02 2023-01-16 2023-02-20 2023-04-07 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-11-23 2023-12-25
2024-01-01 2024-01-15 2024-02-19 2024-03-29 2024-05-27 2024-06-19 2024-07-04 2024-09-02 2024-11-28 2024-12-25
2025-01-01 2025-01-09 2025-01-20 2025-02-17 2025-04-18 2025-05-26 2025-06-19 2025-07-04 2025-09-01 2025-11-27 2025-12-25
2026-01-01 2026-01-19 2026-02-16 2026-04-03 2026-05-25 2026-06-19 2026-07-03 2026-09-07 2026-11-26 2026-12-25""".split()}

INSTR = {  # tick size, $ per point for one MICRO contract
    "NQ": {"sym": "NAS100", "ts": 0.25, "pv": 2.0, "name": "Nasdaq-100 (Blueberry NAS100 CFD, MNQ economics)"},
    "ES": {"sym": "SP500", "ts": 0.25, "pv": 5.0, "name": "S&P 500 (Blueberry SP500 CFD, MES economics)"},
}


@dataclass(frozen=True)
class Cfg:
    # session (New York clock, minutes after midnight)
    start: int = 9 * 60 + 30
    end: int = 10 * 60 + 30            # entry cutoff (exclusive)
    flat: int = 11 * 60 + 30           # forced exit
    news_freeze: bool = False          # crude stand-in for the calendar: no new orders 09:58-10:03
    # zones
    atr: int = 14
    zone_bars: int = 192
    k15: int = 3
    k1: int = 2
    min_touches: int = 2
    separation: int = 4
    cluster_atr: float = 0.35
    pierce_atr: float = 0.50
    outer_fraction: float = 0.25
    max_zones: int = 3
    # impulse
    min_impulse_atr: float = 2.0
    min_efficiency: float = 0.75
    gap_atr: float = 0.25
    gap_gate: bool = False
    reference_bars: int = 30
    setup_ttl: int = 15
    # trigger
    entry_style: str = "PULLBACK"      # PULLBACK | EARLY_BREAK
    depth_gate: bool = False
    min_depth: float = 0.40
    max_depth: float = 0.85
    pullback_max: int = 4
    body_min: float = 0.55
    end_band: float = 0.30
    # orders
    trigger_mode: str = "SIGNAL"       # SIGNAL | STRICT
    stop_anchor: str = "RETEST"        # RETEST | EXTREME
    entry_ticks: int = 1
    buffer_ticks: int = 2
    order_ttl: int = 3
    # risk / costs
    cash_risk: float = 50.0
    enforce_budget: bool = True        # False = take every valid setup with one contract (pure R research)
    max_contracts: int = 1
    entry_slip: int = 1
    exit_slip: int = 1
    spread_ticks: int = 1              # futures-style spread when ask_real is False
    ask_real: bool = False             # True = Dukascopy's real CFD ask (stress test)
    fee_rt: float = 2.0                # $ round trip per contract (ASSUMPTION - use the real NinjaTrader figure)
    # management
    exit_mode: str = "FIXED"           # FIXED | STRUCTURE | THRESHOLD
    min_room_r: float = 2.0
    fixed_r: float = 2.0
    structure_tight_r: float = 3.0
    breakeven_r: float = 1.25
    tight_r: float = 2.5


PRESETS = {
    "BASE_PULLBACK": Cfg(),
    "EARLY_BREAK": Cfg(entry_style="EARLY_BREAK", stop_anchor="EXTREME"),
    "DEPTH_FILTER": Cfg(depth_gate=True),
    "MANAGED_STRUCTURE": Cfg(exit_mode="STRUCTURE"),
    "MANAGED_THRESHOLD": Cfg(exit_mode="THRESHOLD"),
}


# ------------------------------------------------------------------ data
@dataclass
class Series:
    t: np.ndarray
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    atr: np.ndarray = field(default=None)


def wilder_atr(h, l, c, n=14):
    tr = np.empty(len(c))
    tr[0] = h[0] - l[0]
    tr[1:] = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    a = np.full(len(c), np.nan)
    if len(c) >= n:
        a[n - 1] = tr[:n].mean()
        for i in range(n, len(c)):
            a[i] = (a[i - 1] * (n - 1) + tr[i]) / n
    return a


def aggregate(m1: Series, sec: int) -> Series:
    key = m1.t // sec
    cut = np.flatnonzero(np.diff(key)) + 1
    st = np.r_[0, cut]
    en = np.r_[cut, len(key)] - 1
    s = Series(key[st] * sec, m1.o[st], np.maximum.reduceat(m1.h, st), np.minimum.reduceat(m1.l, st), m1.c[en])
    s.atr = wilder_atr(s.h, s.l, s.c)
    return s


def load(inst: str):
    sym = INSTR[inst]["sym"]
    b = np.load(DATA / f"{sym}_BID_m1.npz")
    fa = DATA / f"{sym}_ASK_m1.npz"
    a = np.load(fa) if fa.exists() else b                      # no ASK file yet: the real-spread stress test is not available
    t = np.intersect1d(b["t"], a["t"])
    ib, ia = np.searchsorted(b["t"], t), np.searchsorted(a["t"], t)
    bid = Series(t, b["o"][ib], b["h"][ib], b["l"][ib], b["c"][ib])
    ask = Series(t, a["o"][ia], a["h"][ia], a["l"][ia], a["c"][ia])
    bid.atr = wilder_atr(bid.h, bid.l, bid.c)
    return bid, ask


# ------------------------------------------------------------------ helpers
def up(p, ts):
    return math.ceil(round(p / ts, 8)) * ts


def down(p, ts):
    return math.floor(round(p / ts, 8)) * ts


def pivots(h, l, k, lo_i=0, hi_i=None):
    """indices of pivot highs / lows (BAR-06): exceeds all k earlier, >= all k later; a bar that is both is rejected."""
    hi_i = len(h) if hi_i is None else hi_i
    ph, pl = [], []
    for i in range(max(lo_i, k), hi_i - k):
        isH = all(h[i] > h[i - j] for j in range(1, k + 1)) and all(h[i] >= h[i + j] for j in range(1, k + 1))
        isL = all(l[i] < l[i - j] for j in range(1, k + 1)) and all(l[i] <= l[i + j] for j in range(1, k + 1))
        if isH and isL:
            continue
        if isH:
            ph.append(i)
        if isL:
            pl.append(i)
    return ph, pl


def strong(o, h, l, c, side, cfg):
    rng = h - l
    if rng <= 0:
        return False
    body = abs(c - o) / rng
    if side < 0:
        return c < o and body >= cfg.body_min and (c - l) / rng <= cfg.end_band
    return c > o and body >= cfg.body_min and (h - c) / rng <= cfg.end_band


# ------------------------------------------------------------------ zones (ZON-01..07)
@dataclass
class Zone:
    side: int          # -1 resistance (short), +1 support (long)
    lo: float
    hi: float
    touches: int
    fast: int
    latest: int        # M15 index of the latest member
    broken: bool = False


def zone_map(m15: Series, last: int, ref_close: float, cfg: Cfg, ts: float):
    """morning map from the 192 completed M15 bars ending at index `last` (inclusive)."""
    first = last - cfg.zone_bars + 1
    if first < cfg.k15 or np.isnan(m15.atr[last]):
        return [], None
    A = float(m15.atr[last])
    H, L, O, C = m15.h, m15.l, m15.o, m15.c
    ph, pl = pivots(H, L, cfg.k15, first, last + 1)        # published only once i+k <= last
    D = H[first:last + 1].max() - L[first:last + 1].min()
    if D <= 0:
        return [], A
    top, bot = H[first:last + 1].max(), L[first:last + 1].min()
    out = []
    for side, idx in ((-1, ph), (1, pl)):
        price = (lambda i: H[i]) if side < 0 else (lambda i: L[i])
        rest = sorted(idx, key=lambda i: (price(i), i))
        while rest:
            m0 = price(rest[0])
            cl = [i for i in rest if price(i) - m0 <= cfg.cluster_atr * A]
            rest = [i for i in rest if i not in cl]
            kept = []
            for i in sorted(cl):
                if not kept or i - kept[-1] >= cfg.separation:
                    kept.append(i)
            if len(kept) < cfg.min_touches:
                continue
            if side < 0:
                lo, hi = min(max(O[i], C[i]) for i in kept), max(H[i] for i in kept)
                fast = sum(1 for i in kept if i + 2 <= last and (H[i] - min(L[i + 1], L[i + 2])) / m15.atr[i] >= 1.0)
            else:
                lo, hi = min(L[i] for i in kept), max(min(O[i], C[i]) for i in kept)
                fast = sum(1 for i in kept if i + 2 <= last and (max(H[i + 1], H[i + 2]) - L[i]) / m15.atr[i] >= 1.0)
            lo, hi = down(lo, ts), up(hi, ts)
            lt = max(kept)
            after = C[lt + 1:last + 1]
            if side < 0 and (after > hi + cfg.pierce_atr * A).any():
                continue
            if side > 0 and (after < lo - cfg.pierce_atr * A).any():
                continue
            if side < 0 and not (hi >= top - cfg.outer_fraction * D and lo > ref_close):
                continue
            if side > 0 and not (lo <= bot + cfg.outer_fraction * D and hi < ref_close):
                continue
            out.append(Zone(side, lo, hi, len(kept), fast, lt))
    rank = lambda z: (-z.fast, -z.touches, -z.latest, min(abs(z.lo - ref_close), abs(z.hi - ref_close)), z.lo)
    out.sort(key=rank)
    chosen = []
    for side in (-1, 1):
        best = [z for z in out if z.side == side]
        if best:
            chosen.append(best[0])
    for z in out:
        if len(chosen) >= cfg.max_zones:
            break
        if z in chosen:
            continue
        if all(z.hi < y.lo or z.lo > y.hi for y in chosen):
            chosen.append(z)
    return chosen, A


# ------------------------------------------------------------------ one session
@dataclass
class Trade:
    day: date
    side: int
    zone: tuple
    X: float
    ref: float
    B: float
    P: float
    depth: float
    E: float
    S: float
    T: float
    room_r: float
    fill: float = float("nan")
    fill_t: int = 0
    r0: float = float("nan")
    exit: float = float("nan")
    exit_t: int = 0
    reason: str = ""
    pts: float = 0.0
    net_r: float = 0.0
    usd: float = 0.0
    contracts: int = 1
    mfe_r: float = 0.0
    mae_r: float = 0.0
    ambiguous: int = 0
    signal_t: int = 0
    touch_t: int = 0
    origin: float = 0.0
    cash_open: float = 0.0


def ny_minute(t):
    d = datetime.fromtimestamp(int(t), timezone.utc).astimezone(NY)
    return d.hour * 60 + d.minute


def run_day(day, bid, ask, m5, m15, cfg: Cfg, inst, funnel, inject=None):
    """one New York session. inject (tests only): {"zones", "A", "cand", "j"} starts in ENGAGED at bar j with a frozen context."""
    ts, pv = (inject or {}).get("ts", INSTR.get(inst, {}).get("ts")), (inject or {}).get("pv", INSTR.get(inst, {}).get("pv"))
    t930 = int(datetime(day.year, day.month, day.day, 9, 30, tzinfo=NY).timestamp())
    tend, tflat = t930 + (cfg.end - cfg.start) * 60, t930 + (cfg.flat - cfg.start) * 60
    j0 = np.searchsorted(bid.t, t930)
    if j0 >= len(bid.t) or bid.t[j0] != t930:
        funnel["no_0930_bar"] += 1
        return None
    jend = np.searchsorted(bid.t, tend)
    if jend - j0 != (tend - t930) // 60 or bid.t[jend - 1] != tend - 60:
        funnel["gap_in_window"] += 1
        return None
    jflat = np.searchsorted(bid.t, tflat)
    k15 = np.searchsorted(m15.t, t930) - 1                     # last completed M15 bar (starts 09:15)
    if k15 < 0 or m15.t[k15] + 900 > t930:
        funnel["no_map"] += 1
        return None
    zones, A = (inject["zones"], inject["A"]) if inject else zone_map(m15, k15, float(bid.c[j0 - 1]), cfg, ts)
    funnel["days"] += 1
    if not zones:
        funnel["no_zones"] += 1
        return None
    funnel["days_with_zones"] += 1
    cash_open = float(bid.o[j0])
    O, H, L, C, T = bid.o, bid.h, bid.l, bid.c, bid.t
    if cfg.ask_real:
        AO, AH, AL = ask.o, ask.h, ask.l
    else:
        sp = cfg.spread_ticks * ts
        AO, AH, AL = O + sp, H + sp, L + sp

    st = "SCAN"
    cand = None
    trade = None
    used_imp = set()
    jstart = j0
    if inject:
        st, cand, jstart = "ENGAGED", dict(inject["cand"]), inject["j"]
    for j in range(jstart, jflat + 1 if jflat < len(T) else len(T)):
        tclose = int(T[j]) + 60
        # ---------------- intrabar: working order and open position (levels set at earlier closes)
        if st == "WORKING":
            q = trade.side
            if T[j] >= cand["expiry"]:
                funnel["order_expired"] += 1
                st, cand, trade = "SCAN", None, None
            else:
                hit = (L[j] <= trade.E) if q < 0 else (AH[j] >= trade.E)
                cancel = (AH[j] >= cand["cancel"]) if q < 0 else (L[j] <= cand["cancel"])
                if hit:
                    if cancel:
                        trade.ambiguous += 1
                    if q < 0:
                        f = min(trade.E, O[j]) - cfg.entry_slip * ts
                    else:
                        f = max(trade.E, AO[j]) + cfg.entry_slip * ts
                    trade.fill, trade.fill_t = f, int(T[j])
                    trade.r0 = abs(f - trade.S)
                    cand["sl"] = trade.S
                    cand["tp"] = (f + q * cfg.fixed_r * trade.r0) if cfg.exit_mode == "FIXED" else None
                    if cand["tp"] is not None:
                        cand["tp"] = up(cand["tp"], ts) if q > 0 else down(cand["tp"], ts)
                    cand["best"] = 0.0
                    cand["be"] = False
                    cand["tight"] = False
                    cand["fill_j"] = j
                    cand["be_j"] = None
                    funnel["filled"] += 1
                    st = "OPEN"
                    # same bar: the stop counts (worst case); the target is not credited in the fill bar
                    if (AH[j] >= trade.S) if q < 0 else (L[j] <= trade.S):
                        trade.ambiguous += 1
                        _exit(trade, cand, j, T, O, AO, ts, cfg, pv, "SL", stop=True)
                        st = "DONE"
                    else:
                        _track(trade, cand, j, H, L, AH, AL)
                    if st == "OPEN" and cand["tp"] is not None and ((AL[j] <= cand["tp"]) if q < 0 else (H[j] >= cand["tp"])):
                        trade.ambiguous += 1
                elif cancel:
                    funnel["order_cancelled_price"] += 1
                    st, cand, trade = "SCAN", None, None
        elif st == "OPEN":
            q = trade.side
            if T[j] >= tflat:
                trade.exit = (AO[j] + cfg.exit_slip * ts) if q < 0 else (O[j] - cfg.exit_slip * ts)
                trade.exit_t, trade.reason = int(T[j]), "FORCED"
                _book(trade, cfg, pv)
                st = "DONE"
            else:
                sl, tp = cand["sl"], cand["tp"]
                s_hit = (AH[j] >= sl) if q < 0 else (L[j] <= sl)
                t_hit = tp is not None and ((AL[j] <= tp) if q < 0 else (H[j] >= tp))
                if s_hit:
                    if t_hit:
                        trade.ambiguous += 1
                    _exit(trade, cand, j, T, O, AO, ts, cfg, pv, cand.get("sl_why", "SL"), stop=True)
                    st = "DONE"
                elif t_hit:
                    trade.exit, trade.exit_t, trade.reason = tp, int(T[j]), "TP_LIMIT"
                    _book(trade, cfg, pv)
                    st = "DONE"
                else:
                    _track(trade, cand, j, H, L, AH, AL)
                    _manage(trade, cand, j, bid, AH, AL, ts, cfg)
        if st == "DONE":
            break
        if tclose > tflat:
            break
        # ---------------- at the close: M15 invalidation, then M5 impulse, then M1 logic (BAR-03)
        if tclose % 900 == 0:
            i15 = np.searchsorted(m15.t, tclose - 900)
            if i15 < len(m15.t) and m15.t[i15] == tclose - 900:
                for z in zones:
                    if not z.broken and ((z.side < 0 and m15.c[i15] > z.hi + cfg.pierce_atr * A) or
                                         (z.side > 0 and m15.c[i15] < z.lo - cfg.pierce_atr * A)):
                        z.broken = True
                        if cand and cand["zone"] is z and st in ("ENGAGED", "BROKEN", "RETEST", "WORKING"):
                            funnel["zone_broken_during_setup"] += 1
                            st, cand, trade = "SCAN", None, None
        if st in ("ENGAGED", "BROKEN", "RETEST") and tclose >= cand["ttl"]:
            funnel["setup_expired"] += 1
            st, cand = "SCAN", None
        if st in ("ENGAGED", "BROKEN", "RETEST") and tclose >= tend:
            funnel["entry_window_closed"] += 1
            st, cand = "SCAN", None
        if st == "SCAN" and tclose % 300 == 0 and tclose < tend:
            c = _impulse(tclose, t930, bid, m5, zones, A, cfg, used_imp, funnel, j)
            if c:
                st, cand = "ENGAGED", c
                funnel["engaged"] += 1
                continue                                        # M1 monitoring starts at the next completed bar
        if st == "ENGAGED":
            q = cand["side"]
            cand["X"] = max(cand["X"], H[j]) if q < 0 else min(cand["X"], L[j])
            z = cand["zone"]
            if (q < 0 and cand["X"] > z.hi + cfg.pierce_atr * A) or (q > 0 and cand["X"] < z.lo - cfg.pierce_atr * A):
                funnel["pierced_too_far"] += 1
                st, cand = "SCAN", None
                continue
            if (q < 0 and C[j] <= cand["ref"] - ts) or (q > 0 and C[j] >= cand["ref"] + ts):
                funnel["broke"] += 1
                cand["B"] = L[j] if q < 0 else H[j]
                cand["break_j"] = j
                if cfg.entry_style == "EARLY_BREAK":
                    if strong(O[j], H[j], L[j], C[j], q, cfg):
                        cand["P"] = cand["X"]
                        cand["depth"] = float("nan")
                        st, trade = _arm(cand, j, bid, zones, cfg, ts, pv, funnel, day, cash_open, tend, tflat, tclose)
                    else:
                        funnel["weak_break_candle"] += 1
                        st, cand = "SCAN", None
                    continue
                st = "BROKEN"
            continue
        if st == "BROKEN":
            q = cand["side"]
            opp = (C[j] > O[j]) if q < 0 else (C[j] < O[j])
            if not opp:                                         # directional candle or doji: extend B
                cand["B"] = min(cand["B"], L[j]) if q < 0 else max(cand["B"], H[j])
                continue
            if (q < 0 and L[j] < cand["B"]) or (q > 0 and H[j] > cand["B"]):
                funnel["outside_pullback_bar"] += 1
                st, cand = "SCAN", None
                continue
            if (q < 0 and H[j] >= cand["X"]) or (q > 0 and L[j] <= cand["X"]):
                funnel["retest_new_extreme"] += 1
                st, cand = "SCAN", None
                continue
            cand["n_pb"] = 1
            cand["P"] = H[j] if q < 0 else L[j]
            st = "RETEST"
            funnel["pullback_started"] += 1
            continue
        if st == "RETEST":
            q = cand["side"]
            if C[j] == O[j]:
                funnel["retest_doji"] += 1
                st, cand = "SCAN", None
                continue
            opp = (C[j] > O[j]) if q < 0 else (C[j] < O[j])
            if (q < 0 and H[j] >= cand["X"]) or (q > 0 and L[j] <= cand["X"]):
                funnel["retest_new_extreme"] += 1
                st, cand = "SCAN", None
                continue
            if opp:
                cand["n_pb"] += 1
                cand["P"] = max(cand["P"], H[j]) if q < 0 else min(cand["P"], L[j])
                if cand["n_pb"] > cfg.pullback_max:
                    funnel["pullback_too_long"] += 1
                    st, cand = "SCAN", None
                continue
            # the first candle back in the trade direction: the signal candle, evaluated once
            cand["P"] = max(cand["P"], H[j]) if q < 0 else min(cand["P"], L[j])
            B, P, X = cand["B"], cand["P"], cand["X"]
            if not ((B < P < X) if q < 0 else (X < P < B)) or X == B:
                funnel["retest_bad_geometry"] += 1
                st, cand = "SCAN", None
                continue
            cand["depth"] = abs(P - B) / abs(X - B)
            if not strong(O[j], H[j], L[j], C[j], q, cfg):
                funnel["weak_signal_candle"] += 1
                st, cand = "SCAN", None
                continue
            if cfg.depth_gate and not (cfg.min_depth <= cand["depth"] < cfg.max_depth):
                funnel["depth_gate"] += 1
                st, cand = "SCAN", None
                continue
            funnel["signal"] += 1
            st, trade = _arm(cand, j, bid, zones, cfg, ts, pv, funnel, day, cash_open, tend, tflat, tclose)
            continue
    if st == "OPEN":                                            # data ran out (should not happen inside the window)
        trade.exit, trade.exit_t, trade.reason = float(C[min(j, len(C) - 1)]), int(T[min(j, len(T) - 1)]), "DATA_END"
        _book(trade, cfg, pv)
        st = "DONE"
    return trade if (trade is not None and st == "DONE") else None


def _impulse(tclose, t930, bid, m5, zones, A, cfg, used, funnel, j):
    """IMP-01..06 at an M5 close: the last three completed contiguous M5 bars inside the session."""
    ic = np.searchsorted(m5.t, tclose - 300)
    if ic >= len(m5.t) or m5.t[ic] != tclose - 300 or ic < 3:
        return None
    ia, ib = ic - 2, ic - 1
    if not (m5.t[ib] == m5.t[ic] - 300 and m5.t[ia] == m5.t[ib] - 300 and m5.t[ia] >= t930):
        return None
    V = m5.atr[ia - 1]
    if not V or np.isnan(V) or V <= 0:
        return None
    o, c = m5.o, m5.c
    d = c[ic] - o[ia]
    path = abs(c[ia] - o[ia]) + abs(c[ib] - c[ia]) + abs(c[ic] - c[ib])
    if path <= 0:
        return None
    eff = abs(d) / path
    bull = sum(1 for i in (ia, ib, ic) if c[i] > o[i])
    bear = sum(1 for i in (ia, ib, ic) if c[i] < o[i])
    if d >= cfg.min_impulse_atr * V and bull >= 2 and eff >= cfg.min_efficiency:
        q = -1
    elif d <= -cfg.min_impulse_atr * V and bear >= 2 and eff >= cfg.min_efficiency:
        q = 1
    else:
        return None
    funnel["impulses"] += 1
    key = int(m5.t[ia])
    if key in used:
        return None
    used.add(key)
    if cfg.gap_gate:
        gap = (m5.l[ic] - m5.h[ia]) if q < 0 else (m5.l[ia] - m5.h[ic])
        if gap < cfg.gap_atr * V:
            funnel["no_gap"] += 1
            return None
    # the M1 bars of c
    jc0 = np.searchsorted(bid.t, m5.t[ic])
    jc1 = np.searchsorted(bid.t, m5.t[ic] + 300)
    best = None
    for z in zones:
        if z.broken or z.side != q:
            continue
        if (q < 0 and not o[ia] < z.lo) or (q > 0 and not o[ia] > z.hi):
            continue
        touch = None
        for jj in range(jc0, jc1):
            if bid.h[jj] >= z.lo and bid.l[jj] <= z.hi:
                touch = jj
                break
        if touch is None:
            continue
        X = bid.h[touch:jc1].max() if q < 0 else bid.l[touch:jc1].min()
        if (q < 0 and X > z.hi + cfg.pierce_atr * A) or (q > 0 and X < z.lo - cfg.pierce_atr * A):
            funnel["pierced_too_far"] += 1
            continue
        if best is None or touch < best[1]:
            best = (z, touch, X)
    if best is None:
        funnel["impulse_no_zone"] += 1
        return None
    z, touch, X = best
    funnel["zone_touched"] += 1
    # BRK-01: the latest M1 pivot (k=2) before the touch, within 30 bars, confirmed by engagement, beyond X's side
    lo_i = max(touch - cfg.reference_bars, cfg.k1)
    ph, pl = pivots(bid.h, bid.l, cfg.k1, lo_i - cfg.k1, jc1)
    cands = [p for p in (pl if q < 0 else ph) if lo_i <= p < touch and p + cfg.k1 <= jc1 - 1]
    cands = [p for p in cands if (bid.l[p] < X if q < 0 else bid.h[p] > X)]
    if not cands:
        funnel["no_reference"] += 1
        return None
    p = cands[-1]
    return {"side": q, "zone": z, "touch_j": touch, "X": float(X), "ref": float(bid.l[p] if q < 0 else bid.h[p]),
            "ttl": int(bid.t[touch]) + 60 + cfg.setup_ttl * 60, "origin": float(o[ia]), "touch_t": int(bid.t[touch])}


def _arm(cand, j, bid, zones, cfg, ts, pv, funnel, day, cash_open, tend, tflat, tclose):
    q = cand["side"]
    O, H, L, C = bid.o[j], bid.h[j], bid.l[j], bid.c[j]
    B, P, X = cand["B"], cand["P"], cand["X"]
    if cfg.news_freeze:
        m = ny_minute(tclose)
        if 9 * 60 + 58 <= m < 10 * 60 + 3:
            funnel["news_freeze"] += 1
            return "SCAN", None
    anchor = X if cfg.stop_anchor == "EXTREME" else P
    if q < 0:
        E = down((min(L, B) if cfg.trigger_mode == "STRICT" else L) - cfg.entry_ticks * ts, ts)
        S = up(anchor + cfg.buffer_ticks * ts, ts)
    else:
        E = up((max(H, B) if cfg.trigger_mode == "STRICT" else H) + cfg.entry_ticks * ts, ts)
        S = down(anchor - cfg.buffer_ticks * ts, ts)
    if not q * (E - S) > 0:
        funnel["crossed"] += 1
        return "SCAN", None
    # TGT-01/02: closest anchor ahead among the impulse origin, the cash open and the near edge of unbroken opposing zones
    anchors = [cand["origin"], cash_open]
    for z in zones:
        if z.broken or z.side == q:
            continue
        if z.lo <= E <= z.hi:
            funnel["entry_inside_opposing_zone"] += 1
            return "SCAN", None
        anchors.append(z.lo if q > 0 else z.hi)
    ahead = [a for a in anchors if q * (a - E) > 0]
    if not ahead:
        funnel["no_target"] += 1
        return "SCAN", None
    Tg = min(ahead, key=lambda a: q * (a - E))
    Dd = q * (E - S)
    room_r = q * (Tg - E) / Dd
    need = max(cfg.min_room_r, cfg.fixed_r) if cfg.exit_mode == "FIXED" else cfg.min_room_r
    if room_r < need:
        funnel["not_enough_room"] += 1
        return "SCAN", None
    if cfg.exit_mode == "FIXED":
        tp = E + q * cfg.fixed_r * Dd
        tp = up(tp, ts) if q > 0 else down(tp, ts)
        if q * (tp - Tg) > 0:
            funnel["not_enough_room"] += 1
            return "SCAN", None
    # RSK: stressed loss for one contract (entry + exit slip, fees)
    loss1 = (Dd / ts + cfg.entry_slip + cfg.exit_slip) * ts * pv + cfg.fee_rt
    n = min(cfg.max_contracts, int(cfg.cash_risk // loss1)) if cfg.enforce_budget else 1
    if n < 1:
        funnel["over_risk_budget"] += 1
        return "SCAN", None
    funnel["orders"] += 1
    expiry = min(tclose + cfg.order_ttl * 60, tend, tflat)
    cand["expiry"] = expiry
    cand["cancel"] = S if cfg.stop_anchor == "EXTREME" else P
    tr = Trade(day, q, (cand["zone"].lo, cand["zone"].hi), X, cand["ref"], B, P, cand["depth"], E, S, Tg, room_r,
               contracts=n, signal_t=tclose, touch_t=cand["touch_t"], origin=cand["origin"], cash_open=cash_open)
    cand["T"] = Tg
    return "WORKING", tr


def _track(trade, cand, j, H, L, AH, AL):
    q = trade.side
    fav = (trade.fill - AL[j]) if q < 0 else (H[j] - trade.fill)
    adv = (AH[j] - trade.fill) if q < 0 else (trade.fill - L[j])
    trade.mfe_r = max(trade.mfe_r, fav / trade.r0)
    trade.mae_r = max(trade.mae_r, adv / trade.r0)


def _manage(trade, cand, j, bid, AH, AL, ts, cfg):
    """MGT-02: STRUCTURE / THRESHOLD stop changes at the close, effective from the next bar."""
    if cfg.exit_mode == "FIXED":
        return
    q, F, R0 = trade.side, trade.fill, trade.r0
    H, L, C = bid.h, bid.l, bid.c
    curR = (F - AL[j]) / R0 if q < 0 else (H[j] - F) / R0          # the best executable mark of this bar, in R
    if not cand["be"]:
        if cfg.exit_mode == "STRUCTURE":
            go = (C[j] <= cand["B"] - ts) if q < 0 else (C[j] >= cand["B"] + ts)
        else:
            go = curR >= cfg.breakeven_r
        if go and ((F < cand["sl"]) if q < 0 else (F > cand["sl"])):
            cand["sl"], cand["be"], cand["be_j"], cand["sl_why"] = F, True, j, "BE"
    tightR = cfg.structure_tight_r if cfg.exit_mode == "STRUCTURE" else cfg.tight_r
    if not cand["tight"] and (curR >= tightR or ((AL[j] <= cand["T"]) if q < 0 else (H[j] >= cand["T"]))):
        cand["tight"] = True
    if cand["tight"]:
        new = (H[j] + ts) if q < 0 else (L[j] - ts)
        if (new < cand["sl"] - 1e-9) if q < 0 else (new > cand["sl"] + 1e-9):
            cand["sl"], cand["sl_why"] = new, "CANDLE_TRAIL"
        return
    if cand["be"]:
        p = j - cfg.k1                                          # a pivot confirmed at this close
        if p > cand["fill_j"] and p + cfg.k1 > cand["be_j"] and p - cfg.k1 >= 0:   # formed after entry, confirmed after breakeven
            k = cfg.k1
            if q < 0:
                isP = all(H[p] > H[p - i] for i in range(1, k + 1)) and all(H[p] >= H[p + i] for i in range(1, k + 1))
                new = H[p] + cfg.buffer_ticks * ts
                if isP and new < cand["sl"] - 1e-9:
                    cand["sl"], cand["sl_why"] = new, "SWING_TRAIL"
            else:
                isP = all(L[p] < L[p - i] for i in range(1, k + 1)) and all(L[p] <= L[p + i] for i in range(1, k + 1))
                new = L[p] - cfg.buffer_ticks * ts
                if isP and new > cand["sl"] + 1e-9:
                    cand["sl"], cand["sl_why"] = new, "SWING_TRAIL"


def _exit(trade, cand, j, T, O, AO, ts, cfg, pv, why, stop):
    q = trade.side
    sl = cand["sl"]
    if q < 0:
        trade.exit = max(sl, AO[j]) + cfg.exit_slip * ts
    else:
        trade.exit = min(sl, O[j]) - cfg.exit_slip * ts
    trade.exit_t, trade.reason = int(T[j]), why
    _book(trade, cfg, pv)


def _book(trade, cfg, pv):
    q = trade.side
    trade.pts = q * (trade.exit - trade.fill)
    fee_pts = cfg.fee_rt / pv
    trade.net_r = (trade.pts - fee_pts) / trade.r0
    trade.usd = (trade.pts * pv - cfg.fee_rt) * trade.contracts


# ------------------------------------------------------------------ the whole history
def trading_days(bid):
    d0 = datetime.fromtimestamp(int(bid.t[0]), timezone.utc).date() + timedelta(days=4)
    d1 = datetime.fromtimestamp(int(bid.t[-1]), timezone.utc).date()
    out = []
    d = d0
    while d <= d1:
        if d.weekday() < 5 and d not in HOLIDAYS:
            out.append(d)
        d += timedelta(1)
    return out


def backtest(inst, cfg: Cfg, data=None):
    from collections import Counter
    bid, ask = data or load(inst)
    m5, m15 = aggregate(bid, 300), aggregate(bid, 900)
    funnel = Counter()
    trades = []
    for day in trading_days(bid):
        tr = run_day(day, bid, ask, m5, m15, cfg, inst, funnel)
        if tr is not None:
            trades.append(tr)
    return trades, funnel


def stats(trades):
    if not trades:
        return {"n": 0}
    r = np.array([t.net_r for t in trades])
    usd = np.array([t.usd for t in trades])
    w = r > 0
    eq = np.cumsum(usd)
    dd = float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max())
    eqr = np.cumsum(r)
    ddr = float((np.maximum.accumulate(np.r_[0, eqr])[1:] - eqr).max())
    streak = cur = 0
    for x in r:
        cur = cur + 1 if x <= 0 else 0
        streak = max(streak, cur)
    gw, gl = r[w].sum(), -r[~w].sum()
    return {"n": len(r), "wr": 100 * w.mean(), "avg_win_r": r[w].mean() if w.any() else 0, "avg_loss_r": r[~w].mean() if (~w).any() else 0,
            "exp_r": r.mean(), "sum_r": r.sum(), "pf": gw / gl if gl > 0 else float("inf"), "dd_r": ddr, "usd": usd.sum(), "dd_usd": dd,
            "streak": streak, "ambiguous": sum(1 for t in trades if t.ambiguous)}
