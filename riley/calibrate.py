"""Gate-by-gate audit of the spec against Riley Coleman's own showcased trades.
Each trade was located by matching candles digitized from his video frames against our CFD minute bars (fit error and
runner-up in RILEY_CALIBRATION.md). Prices below are HIS futures prices; `basis` = futures - our CFD that day.
Every rule is measured on its own (the engine stops at the first failure and would hide the rest).
py riley/calibrate.py        (research tool; Python = hypothesis only)"""
from collections import Counter
from dataclasses import replace
from datetime import date, datetime, timezone

import numpy as np

import rc_backtest as rc

# day, inst, side (+1 long), entry, stop, target, zone (lo, hi) as drawn on his chart (None = "not on this chart"), basis,
# approximate New York minute of his fill read off the chart (his chart is Mountain time and stamps bars at their close)
TRADES = [
    ("T0", date(2025, 10, 14), "ES", +1, 6614.50, 6605.75, 6631.75, (6605.75, 6614.25), 40.6, "09:53"),
    ("T1", date(2025, 2, 26), "NQ", +1, 21238.25, 21216.00, 21305.25, None, 46.1, "09:47"),
    ("T2", date(2025, 1, 14), "NQ", -1, 21087.25, 21129.75, None, (21130.0, 21140.0), 145.5, "09:46"),
    ("T3", date(2025, 3, 13), "NQ", +1, 19374.00, 19342.50, None, (19380.0, 19405.0), 2.4, "10:02"),
    ("T4", date(2025, 3, 14), "NQ", -1, 19583.75, 19609.75, None, (19590.0, 19625.0), 2.7, "09:56"),
    ("T6", date(2025, 7, 1), "NQ", +1, 22659.00, 22615.75, 22792.75, (22597.0, 22640.0), 215.7, "11:57"),
    ("T7", date(2025, 9, 8), "NQ", -1, 23848.25, 23870.25, 23804.00, (23870.0, 23885.0), 39.0, "10:00"),
    ("T8", date(2025, 10, 30), "ES", +1, 6881.75, 6874.25, 6912.25, (6865.5, 6872.0), 30.9, "09:46"),
    ("T9", date(2026, 1, 22), "ES", +1, 6939.00, 6930.00, 6963.50, (6933.0, 6935.0), 33.3, "10:26"),
]


def ny(t):
    return datetime.fromtimestamp(int(t), timezone.utc).astimezone(rc.NY).strftime("%H:%M")


def at(day, hhmm):
    h, m = map(int, hhmm.split(":"))
    return int(datetime(day.year, day.month, day.day, h, m, tzinfo=rc.NY).timestamp())


def audit(row, data, cfg):
    name, day, inst, q, E, S, T, zone, basis, when = row
    bid = data[inst]
    m5, m15 = rc.aggregate(bid, 300), rc.aggregate(bid, 900)
    ts = rc.INSTR[inst]["ts"]
    E, S = E - basis, S - basis
    T = None if T is None else T - basis
    zone = None if zone is None else (zone[0] - basis, zone[1] - basis)
    t930 = at(day, "09:30")
    jt = int(np.searchsorted(bid.t, at(day, when)))
    H, L, O, C = bid.h, bid.l, bid.o, bid.c
    # entry bar: the bar nearest his chart time whose range crosses E from the losing side
    hits = [j for j in range(jt - 6, jt + 7)
            if ((q > 0 and H[j] >= E and C[j - 1] < E) or (q < 0 and L[j] <= E and C[j - 1] > E))]
    if not hits:
        return {"name": name, "error": "entry price not crossed near " + when}
    je = min(hits, key=lambda j: abs(j - jt))
    j0 = je - 30                                                   # his extreme: the 30 minutes before the fill
    jx = j0 + int(np.argmin(L[j0:je]) if q > 0 else np.argmax(H[j0:je]))
    X = float(L[jx] if q > 0 else H[jx])
    # engine context
    k15 = int(np.searchsorted(m15.t, t930)) - 1
    jo = int(np.searchsorted(bid.t, t930))
    zones, A = rc.zone_map(m15, k15, float(bid.c[jo - 1]), cfg, ts)
    eng = [z for z in zones if z.side == q]
    near = min((0.0 if z.lo <= X <= z.hi else min(abs(X - z.lo), abs(X - z.hi))) / A for z in eng) if eng else float("nan")
    # impulse into X: best 3-bar M5 window that ends at or within 10 minutes after the bar holding X
    best = None
    ix = int(np.searchsorted(m5.t, bid.t[jx], side="right")) - 1
    for ic in range(ix - 2, ix + 3):
        ia = ic - 2
        if ia < 1 or m5.t[ia] < t930:                          # IMP: the three bars must lie inside the session
            continue
        V = m5.atr[ia - 1]
        d = (m5.c[ic] - m5.o[ia]) * (-q)                      # move INTO the level, positive when against his side
        path = abs(m5.c[ia] - m5.o[ia]) + abs(m5.c[ia + 1] - m5.c[ia]) + abs(m5.c[ic] - m5.c[ia + 1])
        nd = sum(1 for i in (ia, ia + 1, ic) if (m5.c[i] - m5.o[i]) * (-q) > 0)
        cand = (d / V, abs(d) / path if path else 0, nd, ny(m5.t[ia]))
        if best is None or cand[0] > best[0]:
            best = cand
    # pierce past his zone (in A)
    pierce = float("nan") if zone is None else max(0.0, (zone[0] - X) if q > 0 else (X - zone[1])) / A
    # reference: engine definition (latest M1 k=2 pivot within 30 bars before X, on the far side of X)
    k = cfg.k1
    ph, pl = rc.pivots(H, L, k, max(jx - cfg.reference_bars - k, 0), je)
    piv = [p for p in (ph if q > 0 else pl) if jx - cfg.reference_bars <= p < jx]
    ref = float(H[piv[-1]] if q > 0 else L[piv[-1]]) if piv else None
    jb = None
    if ref is not None:
        for j in range(jx + 1, je + 1):
            if (q > 0 and C[j] >= ref + ts) or (q < 0 and C[j] <= ref - ts):
                jb = j
                break
    # the candle he entered beyond (the bar before the entry bar)
    js = je - 1
    rng = H[js] - L[js]
    body = abs(C[js] - O[js]) / rng if rng else 0
    endband = ((H[js] - C[js]) if q > 0 else (C[js] - L[js])) / rng if rng else 1
    dirn = (C[js] - O[js]) * q > 0
    # bars from X to entry that went his way vs against (pullback count after the break)
    pb = None
    if jb is not None:
        pb = sum(1 for j in range(jb + 1, je) if (C[j] - O[j]) * q < 0)
    r0 = abs(E - S)
    # which earlier bar's extreme his stop order sits just beyond (smallest gap, bars between X and the fill)
    gaps = [(abs(E - (H[j] if q > 0 else L[j])), j) for j in range(jx, je)]
    g, jtrig = min(gaps)
    trig = (f"bar {ny(bid.t[jtrig])} ({'X bar' if jtrig == jx else f'+{jtrig - jx} after X'}, "
            f"{'with' if (C[jtrig] - O[jtrig]) * q > 0 else 'against'} him, range {(H[jtrig] - L[jtrig]) / A:.2f}A), gap {g:.2f}")
    stop_vs_x = (S - X) * (-q) / A                                # >0: stop beyond X
    return {
        "name": name, "day": str(day), "inst": inst, "side": "LONG" if q > 0 else "SHORT",
        "entry": f"{ny(bid.t[je])} @{E:.2f}", "X": f"{ny(bid.t[jx])} {X:.2f}", "A": A,
        "eng_zone": "none on his side" if not eng else f"{near:.2f}A away", "his_zone": "not drawn" if zone is None else f"{zone[0]:.2f}-{zone[1]:.2f}",
        "impulse": f"{best[0]:+.2f}V eff {best[1]:.2f} {best[2]}/3 dir ({best[3]})" if best else "n/a",
        "pierce_A": pierce,
        "ref": "none" if ref is None else f"{ref:.2f} ({abs(ref - X) / A:.2f}A from X)",
        "break": "never before entry" if jb is None else f"{ny(bid.t[jb])} (+{jb - jx} bars from X)",
        "x_to_entry": je - jx,
        "pullback_bars": pb,
        "signal": f"{'with' if dirn else 'AGAINST'} him, body {body:.2f}, end band {endband:.2f}",
        "trigger": trig,
        "stop_beyond_X_A": stop_vs_x,
        "entry_from_X_A": abs(E - X) / A,
        "stop": f"{r0:.2f} pts = {r0 / ts:.0f} ticks = {r0 / A:.2f}A",
        "room_R": float("nan") if T is None else abs(T - E) / r0,
    }


def main():
    cfg = replace(rc.PRESETS["BASE_PULLBACK"], enforce_budget=False)
    data = {i: rc.load(i)[0] for i in ("NQ", "ES")}
    rows = [audit(r, data, cfg) for r in TRADES]
    for r in rows:
        print("\n" + "  ".join(f"{k} {v:.2f}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items()))
    print("\nengine on the same sessions:")
    for name, day, inst, *_ in TRADES:
        bid = data[inst]
        f = Counter()
        tr = rc.run_day(day, bid, bid, rc.aggregate(bid, 300), rc.aggregate(bid, 900), cfg, inst, f)
        print(f"  {name} {day} {inst}: {'TRADE ' + ('LONG' if tr.side > 0 else 'SHORT') if tr else 'no trade'}  "
              + ", ".join(f"{k} {v}" for k, v in f.items() if k not in ("days",)))


if __name__ == "__main__":
    main()
