"""Riley Coleman opening reversal, OUR spec (riley/RILEY_SPEC_OURS.md), built from his videos and his own 9 trades.
Replaces the Gemini spec engine (rc_backtest.py) for signals; reuses its data loading and costs.

THIS IS A PYTHON BACKTEST - A HYPOTHESIS, NOT A PROMOTION (CLAUDE.md).
Data: Blueberry NAS100 / SP500 CFD 1-minute bid bars, priced with micro-futures economics (1-tick spread, 1-tick slip each way,
$2 round trip). Bars, not ticks: a bar that touches both stop and target counts as a loss.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone

import numpy as np

import rc_backtest as rc

NY = rc.NY


@dataclass(frozen=True)
class Cfg:
    # S1 window (New York minutes after midnight)
    start: int = 9 * 60 + 30           # the extreme must be at or after the open
    end: int = 10 * 60 + 30            # no fill at or after this minute
    flat: int = 11 * 60 + 30           # forced exit
    # L levels
    touch_days: int = 5                # M15 swings from the last 5 sessions
    touch_k: int = 2                   # M15 swing: higher/lower than 2 bars each side
    touch_tol: float = 0.25            # swings within 0.25 A belong to one level
    min_touches: int = 2               # Riley: "at least two touches"; 1 = every M15 swing is a level
    # M1 the move into the level
    leg_bars: int = 30                 # leg origin = the opposite extreme in the 30 bars before X
    move_a: float = 2.0                # leg at least 2.0 A (his 9 legs: 2.7-6.9 A)
    near_a: float = 0.25               # X stops short of the level by at most 0.25 A ...
    pierce_a: float = 1.5              # ... or pokes past it by at most 1.5 A (failed breakout)
    # T turn and entry
    pivot_k: int = 2                   # M1 swing highs (lows) that define the trend line of the leg
    turn: str = "LINE"                 # LINE: a close beyond the leg's trend line comes first | FILL: the stop order's fill is the turn
    entry: str = "PAUSE"               # PAUSE: stop beyond the latest pause candle after the break | BREAK: beyond the break candle
    stop_mode: str = "PULLBACK"        # PULLBACK: beyond the lowest low since X (the higher low) | EXTREME: beyond X
    entry_ticks: int = 1
    stop_ticks: int = 1
    min_risk_a: float = 0.25
    max_risk_a: float = 3.0
    # exits
    target_r: float = 2.0
    be_r: float = 0.0                  # 0 = off; else move the stop to entry once price reaches be_r R
    # costs (same as rc_backtest)
    spread_ticks: int = 1
    entry_slip: int = 1
    exit_slip: int = 1
    fee_rt: float = 2.0
    one_per_day: bool = True
    # his selectivity rules (off in BASE)
    timing: bool = False               # X must fall in his reversal minutes: 09:40-09:50 or 09:55-10:05
    kinds: tuple = ()                  # () = every level; e.g. ("ON", "PD") = overnight and previous-day levels only


@dataclass
class Trade:
    day: date
    inst: str
    side: int
    level: float
    kind: str
    X: float
    x_t: int
    turn_t: int
    E: float
    S: float
    T: float
    fill: float = float("nan")
    fill_t: int = 0
    exit: float = float("nan")
    exit_t: int = 0
    reason: str = ""
    r0: float = float("nan")
    net_r: float = 0.0
    usd: float = 0.0
    ambiguous: int = 0
    ret: dict = field(default_factory=dict)


def at(day, hh, mm):
    return int(datetime(day.year, day.month, day.day, hh, mm, tzinfo=NY).timestamp())


def ny(t):
    return datetime.fromtimestamp(int(t), timezone.utc).astimezone(NY).strftime("%H:%M")


# ------------------------------------------------------------------ L: levels known at 09:30
def levels(day, prev, bid, m15, cfg):
    """[(price, side, kind)]; side +1 = support (longs), -1 = resistance (shorts). Every level serves both sides:
    a support is a long level when price falls into it, and the engine only asks which side price came from."""
    t930 = at(day, 9, 30)
    out = []
    # previous regular session high / low / close
    a, b = np.searchsorted(bid.t, at(prev, 9, 30)), np.searchsorted(bid.t, at(prev, 16, 0))
    if b > a:
        out += [(float(bid.h[a:b].max()), "PDH"), (float(bid.l[a:b].min()), "PDL"), (float(bid.c[b - 1]), "PDC")]
    # overnight: previous 16:00 to 09:29
    c = np.searchsorted(bid.t, t930)
    if c > b:
        out += [(float(bid.h[b:c].max()), "ONH"), (float(bid.l[b:c].min()), "ONL")]
    # M15 swings of the last touch_days sessions, clustered; a level needs min_touches swings
    k15 = int(np.searchsorted(m15.t, t930)) - 1
    A = float(m15.atr[k15])
    t0 = t930 - cfg.touch_days * 86400 * 7 // 5
    i0 = int(np.searchsorted(m15.t, t0))
    ph, pl = rc.pivots(m15.h, m15.l, cfg.touch_k, i0, k15 + 1)
    for idx, arr, kind, hi in ((ph, m15.h, "M15H", True), (pl, m15.l, "M15L", False)):
        pts = sorted(float(arr[i]) for i in idx)
        cl = []
        for p in pts:
            if cl and p - cl[-1][-1] <= cfg.touch_tol * A:
                cl[-1].append(p)
            else:
                cl.append([p])
        for g in cl:
            if len(g) >= cfg.min_touches:
                out.append((max(g) if hi else min(g), f"{kind}x{len(g)}"))
    return out, A


# ------------------------------------------------------------------ one session
def run_day(day, prev, bid, m15, cfg, inst, funnel, both=True):
    ts, pv = rc.INSTR[inst]["ts"], rc.INSTR[inst]["pv"]
    t930 = at(day, 9, 30)
    j0 = int(np.searchsorted(bid.t, t930))
    if j0 >= len(bid.t) or bid.t[j0] != t930:
        funnel["no_0930_bar"] += 1
        return []
    lv, A = levels(day, prev, bid, m15, cfg)
    if not np.isfinite(A) or A <= 0:
        return []
    funnel["days"] += 1
    tend, tflat = at(day, 10, 30) + (cfg.end - 630) * 60, at(day, 11, 30) + (cfg.flat - 690) * 60
    O, H, L, C, T = bid.o, bid.h, bid.l, bid.c, bid.t
    sp = cfg.spread_ticks * ts
    AO, AH, AL = O + sp, H + sp, L + sp
    jflat = min(int(np.searchsorted(T, tflat)), len(T) - 1)
    trades = []
    # one state per side; +1 = long (fade a fall), -1 = short (fade a rise)
    st = {q: {"X": None} for q in (+1, -1)}
    open_tr = None
    done = False
    for j in range(j0, jflat + 1):
        # ---- intrabar: open position, then working orders (levels from earlier closes)
        if open_tr is not None:
            tr = open_tr
            q = tr.side
            sl, tp = tr.ret["sl"], tr.T
            if T[j] >= tflat:
                tr.exit, tr.exit_t, tr.reason = ((AO[j] + cfg.exit_slip * ts) if q < 0 else (O[j] - cfg.exit_slip * ts)), int(T[j]), "FLAT"
            else:
                s_hit = (AH[j] >= sl) if q < 0 else (L[j] <= sl)
                t_hit = (AL[j] <= tp) if q < 0 else (H[j] >= tp)
                if s_hit:
                    tr.ambiguous += int(t_hit)
                    tr.exit = (max(sl, AO[j]) + cfg.exit_slip * ts) if q < 0 else (min(sl, O[j]) - cfg.exit_slip * ts)
                    tr.exit_t, tr.reason = int(T[j]), "BE" if tr.ret.get("be") else "SL"
                elif t_hit:
                    tr.exit, tr.exit_t, tr.reason = tp, int(T[j]), "TP"
                elif cfg.be_r > 0 and not tr.ret.get("be"):
                    best = (tr.fill - AL[j]) if q < 0 else (H[j] - tr.fill)
                    if best >= cfg.be_r * tr.r0:
                        tr.ret["sl"], tr.ret["be"] = tr.fill, True      # effective from the next bar
            if tr.exit_t:
                book(tr, cfg, pv)
                trades.append(tr)
                open_tr = None
                if cfg.one_per_day:
                    break
            continue
        if T[j] >= tend:
            break
        filled = None
        for q in (+1, -1):
            s = st[q]
            o = s.get("order")
            if not o:
                continue
            hit = (AH[j] >= o["E"]) if q > 0 else (L[j] <= o["E"])
            if hit:
                f = (max(o["E"], AO[j]) + cfg.entry_slip * ts) if q > 0 else (min(o["E"], O[j]) - cfg.entry_slip * ts)
                if filled is None:
                    filled = (q, f)
        if filled:
            q, f = filled
            s = st[q]
            o = s["order"]
            r0 = abs(f - o["S"])
            Tg = f + q * cfg.target_r * r0
            Tg = rc.up(Tg, ts) if q > 0 else rc.down(Tg, ts)
            tr = Trade(day, inst, q, s["lvl"][0], s["lvl"][1], s["X"], int(T[s["jx"]]), int(T[s["jturn"]]), o["E"], o["S"], Tg,
                       fill=f, fill_t=int(T[j]), r0=r0, ret={"sl": o["S"]})
            funnel["filled"] += 1
            for qq in (+1, -1):
                st[qq] = {"X": None}
            # same bar: the stop counts (worst case), the target is not credited
            if (AH[j] >= tr.S) if q < 0 else (L[j] <= tr.S):
                tr.ambiguous += 1
                tr.exit = (max(tr.S, AO[j]) + cfg.exit_slip * ts) if q < 0 else (min(tr.S, O[j]) - cfg.exit_slip * ts)
                tr.exit_t, tr.reason = int(T[j]), "SL"
                book(tr, cfg, pv)
                trades.append(tr)
                if cfg.one_per_day:
                    break
                continue
            open_tr = tr
            continue
        # ---- at the close of bar j
        for q in (+1, -1):
            step(q, st[q], j, bid, lv, A, cfg, ts, funnel, j0)
    return trades


def step(q, s, j, bid, lv, A, cfg, ts, funnel, j0):
    """advance one side's setup at the close of bar j. q=+1: looking for a low to buy."""
    H, L, O, C = bid.h, bid.l, bid.o, bid.c
    ext = L[j] if q > 0 else H[j]
    # a new extreme (beyond the current X) restarts the setup
    if s["X"] is None or (ext < s["X"] if q > 0 else ext > s["X"]):
        lo = max(j - cfg.leg_bars, 0)
        if (q > 0 and L[j] > L[lo:j].min()) or (q < 0 and H[j] < H[lo:j].max()):
            return                                              # not an extreme of the last leg_bars bars
        s.clear()
        s["X"], s["jx"] = float(ext), j
        jo = lo + int(np.argmax(H[lo:j + 1]) if q > 0 else np.argmin(L[lo:j + 1]))
        s["jo"] = jo
        leg = (H[jo] - ext) if q > 0 else (ext - L[jo])
        s["ok_move"] = leg >= cfg.move_a * A
        # the nearest level on the right side: X near it, or past it by at most pierce_a A
        best = None
        for p, kind in lv:
            if cfg.kinds and not kind.startswith(cfg.kinds):
                continue
            d = (ext - p) * q                                   # >0: X short of the level, <0: X past it
            if -cfg.pierce_a * A <= d <= cfg.near_a * A:
                if best is None or abs(d) < abs(best[2]):
                    best = (p, kind, d)
        s["lvl"] = best
        s["ok_level"] = best is not None
        if cfg.timing:
            m = rc.ny_minute(bid.t[j])
            s["ok_move"] = s["ok_move"] and (580 <= m <= 590 or 595 <= m <= 605)
        if s["ok_move"] and s["ok_level"]:
            funnel["setups"] += 1
            if cfg.turn == "FILL" and cfg.entry == "PAUSE" and pause(q, j, bid):
                s["jturn"] = j
                place(q, s, j, bid, A, cfg, ts, funnel)          # the extreme candle itself (a hammer) can carry the order
        return
    if not (s.get("ok_move") and s.get("ok_level")):
        return
    jx = s["jx"]
    # T2: the trend line of the leg: through the last two M1 swing highs (lows) between the origin and X; if fewer than two,
    # from the origin to the X bar's high (low)
    if "line" not in s:
        k = cfg.pivot_k
        ph, pl = rc.pivots(H, L, k, s["jo"], jx + 1)
        pv = [p for p in (ph if q > 0 else pl) if s["jo"] <= p < jx]
        if s["jo"] not in pv:
            pv = [s["jo"]] + pv
        if len(pv) >= 2:
            a, b = pv[-2], pv[-1]
        else:
            a, b = s["jo"], jx
        ya, yb = (H[a], H[b]) if q > 0 else (L[a], L[b])
        s["line"] = (a, ya, (yb - ya) / (b - a) if b != a else 0.0)
    if "jturn" not in s and cfg.turn == "FILL":
        s["jturn"] = jx
    if "jturn" not in s:
        a, ya, m = s["line"]
        lvl_line = ya + m * (j - a)
        if (q > 0 and C[j] > lvl_line) or (q < 0 and C[j] < lvl_line):
            s["jturn"] = j
            funnel["turns"] += 1
            if cfg.entry == "BREAK":
                place(q, s, j, bid, A, cfg, ts, funnel)
        return
    # T3: after the break (or from X itself when turn is FILL), the latest pause candle (against us, or an inside bar) gets the stop order beyond it
    if cfg.entry == "PAUSE" and pause(q, j, bid):
        place(q, s, j, bid, A, cfg, ts, funnel)


def pause(q, j, bid):
    """a candle against the trade (red for a long), or an inside bar"""
    H, L, O, C = bid.h, bid.l, bid.o, bid.c
    return ((C[j] < O[j]) if q > 0 else (C[j] > O[j])) or (H[j] <= H[j - 1] and L[j] >= L[j - 1])


def place(q, s, j, bid, A, cfg, ts, funnel):
    H, L = bid.h, bid.l
    E = (H[j] + cfg.entry_ticks * ts) if q > 0 else (L[j] - cfg.entry_ticks * ts)
    if cfg.stop_mode == "EXTREME":
        S = s["X"] - q * cfg.stop_ticks * ts
    else:
        seg = L[s["jx"] + 1:j + 1] if q > 0 else H[s["jx"] + 1:j + 1]
        low = (seg.min() if q > 0 else seg.max()) if len(seg) else s["X"]
        S = low - q * cfg.stop_ticks * ts
    r = abs(E - S)
    if r < cfg.min_risk_a * A or r > cfg.max_risk_a * A:
        funnel["risk_out_of_range"] += 1
        s.pop("order", None)
        return
    s["order"] = {"E": float(E), "S": float(S)}
    funnel["orders"] += 1


def book(tr, cfg, pv):
    pts = tr.side * (tr.exit - tr.fill)
    tr.net_r = (pts - cfg.fee_rt / pv) / tr.r0
    tr.usd = pts * pv - cfg.fee_rt


def backtest(inst, cfg, data=None, days=None):
    bid = (data or rc.load(inst))[0]
    m15 = rc.aggregate(bid, 900)
    allday = rc.trading_days(bid)
    funnel, out = Counter(), []
    for i, d in enumerate(allday):
        if i == 0 or (days is not None and d not in days):
            continue
        out += run_day(d, allday[i - 1], bid, m15, cfg, inst, funnel)
    return out, funnel


def stats(trades):
    if not trades:
        return {"n": 0, "wr": 0, "exp_r": 0, "sum_r": 0, "pf": 0, "dd_r": 0, "streak": 0, "amb": 0}
    r = np.array([t.net_r for t in trades])
    w = r > 0
    eq = np.cumsum(r)
    dd = float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max())
    streak = cur = 0
    for x in r:
        cur = cur + 1 if x <= 0 else 0
        streak = max(streak, cur)
    gl = -r[~w].sum()
    return {"n": len(r), "wr": 100 * w.mean(), "exp_r": r.mean(), "sum_r": r.sum(), "pf": r[w].sum() / gl if gl > 0 else float("inf"),
            "dd_r": dd, "streak": streak, "amb": sum(1 for t in trades if t.ambiguous)}
