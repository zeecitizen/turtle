"""Trace the engine through one session: zone map, every M5 impulse check, and the funnel events in order.
py riley/probe_day.py NQ 2025-02-26 [PRESET]   (research tool; Python = hypothesis only)"""
import sys
from collections import Counter
from datetime import date, datetime, timezone

import numpy as np

import rc_backtest as rc


class Log(Counter):
    def __init__(self):
        super().__init__()
        self.seq = []

    def __setitem__(self, k, v):
        if v > self.get(k, 0):
            self.seq.append(k)
        super().__setitem__(k, v)


def ny(t):
    return datetime.fromtimestamp(int(t), timezone.utc).astimezone(rc.NY).strftime("%H:%M")


def main():
    inst, day = sys.argv[1], date.fromisoformat(sys.argv[2])
    cfg = rc.PRESETS[sys.argv[3] if len(sys.argv) > 3 else "BASE_PULLBACK"]
    from dataclasses import replace
    cfg = replace(cfg, enforce_budget=False)
    bid, ask = rc.load(inst)
    m5, m15 = rc.aggregate(bid, 300), rc.aggregate(bid, 900)
    ts = rc.INSTR[inst]["ts"]
    t930 = int(datetime(day.year, day.month, day.day, 9, 30, tzinfo=rc.NY).timestamp())
    j0 = int(np.searchsorted(bid.t, t930))
    k15 = int(np.searchsorted(m15.t, t930)) - 1
    zones, A = rc.zone_map(m15, k15, float(bid.c[j0 - 1]), cfg, ts)
    print(f"{inst} {day}  prev close {bid.c[j0-1]:.2f}  open {bid.o[j0]:.2f}  A (M15 ATR) {A:.2f}  pierce limit {cfg.pierce_atr*A:.2f}")
    for z in zones:
        print(f"  zone {'RES' if z.side < 0 else 'SUP'} {z.lo:.2f}-{z.hi:.2f} touches {z.touches} fast {z.fast}")
    print("  M5 closes 09:45-10:30: d = 3-bar move, V = M5 ATR, need |d| >= %.1fV, eff >= %.2f" % (cfg.min_impulse_atr, cfg.min_efficiency))
    i0 = int(np.searchsorted(m5.t, t930))
    for ic in range(i0 + 2, i0 + 12):
        ia = ic - 2
        V = m5.atr[ia - 1]
        d = m5.c[ic] - m5.o[ia]
        path = abs(m5.c[ia] - m5.o[ia]) + abs(m5.c[ia + 1] - m5.c[ia]) + abs(m5.c[ic] - m5.c[ia + 1])
        print(f"    {ny(m5.t[ia])}-{ny(m5.t[ic]+300)}  open {m5.o[ia]:.2f} -> {m5.c[ic]:.2f}  d {d:+7.2f} = {d/V:+.2f}V  eff {abs(d)/path if path else 0:.2f}"
              f"  low {m5.l[ia:ic+1].min():.2f} high {m5.h[ia:ic+1].max():.2f}")
    f = Log()
    tr = rc.run_day(day, bid, ask, m5, m15, cfg, inst, f)
    print("  events:", " -> ".join(f.seq))
    print("  trade:", tr if tr is None else f"{'SHORT' if tr.side<0 else 'LONG'} E {tr.E} S {tr.S} T {tr.T} fill {ny(tr.fill_t)} {tr.reason} {tr.net_r:+.2f}R")
    print("  M1 bars 09:30-10:00 (bid):")
    for j in range(j0, j0 + 30):
        print(f"    {ny(bid.t[j])} O {bid.o[j]:.2f} H {bid.h[j]:.2f} L {bid.l[j]:.2f} C {bid.c[j]:.2f}")


if __name__ == "__main__":
    main()
