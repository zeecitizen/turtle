"""Our-spec Riley engine (rc2.py): his 9 showcased trades first, then the whole history with those 9 sessions held out.
PYTHON BACKTEST = HYPOTHESIS ONLY (CLAUDE.md).   py riley/run_rc2.py [--quick]"""
import sys
from collections import Counter
from dataclasses import replace

import numpy as np

import rc2
import rc_backtest as rc
from calibrate import TRADES

HIS = {(r[1], r[2]) for r in TRADES}


def show(name, s):
    if not s["n"]:
        return f"{name:34s} no trades"
    return (f"{name:34s} n {s['n']:4d}  WR {s['wr']:5.1f}%  exp {s['exp_r']:+.3f}R  sum {s['sum_r']:+7.1f}R  PF {s['pf']:.2f}  "
            f"maxDD {s['dd_r']:5.1f}R  losing streak {s['streak']:2d}  ambiguous {s['amb']}")


def his_days(data, cfg):
    print("\n--- his 9 showcased trades (futures prices minus basis = our CFD prices)")
    hit = 0
    for name, day, inst, q, E, S, T, zone, basis, when in TRADES:
        bid = data[inst][0]
        allday = rc.trading_days(bid)
        prev = allday[allday.index(day) - 1]
        f = Counter()
        trs = rc2.run_day(day, prev, bid, rc.aggregate(bid, 900), cfg, inst, f)
        his = f"his {'LONG ' if q > 0 else 'SHORT'} {when} @{E - basis:.2f} stop {S - basis:.2f}"
        if not trs:
            print(f"  {name} {day} {inst}: {his}  |  ours: no trade  ({dict(f)})")
            continue
        t = trs[0]
        same = t.side == q and abs(t.fill_t - rc2.at(day, *map(int, when.split(':')))) <= 15 * 60
        hit += same
        print(f"  {name} {day} {inst}: {his}  |  ours {'LONG ' if t.side > 0 else 'SHORT'} {rc2.ny(t.fill_t)} @{t.fill:.2f} stop {t.S:.2f} "
              f"[{t.kind} {t.level:.2f}, X {t.X:.2f} {rc2.ny(t.x_t)}, turn {rc2.ny(t.turn_t)}] {t.reason} {t.net_r:+.2f}R"
              f"{'  SAME TRADE' if same else ''}")
    print(f"  => same trade (side, fill within 15 min of his) on {hit} of 9")


def full(data, cfg, label):
    print(f"\n=== {label}")
    for inst in ("NQ", "ES"):
        trs, fn = rc2.backtest(inst, cfg, data[inst])
        out = [t for t in trs if (t.day, inst) not in HIS]
        print(show(f"{inst} all sessions", rc2.stats(trs)))
        print(show(f"{inst} without his 9 days", rc2.stats(out)))
        days = sorted({t.day for t in out})
        if out:
            d = rc.trading_days(data[inst][0])
            a, b = d[int(len(d) * 0.6)], d[int(len(d) * 0.8)]
            parts = [[t for t in out if t.day < a], [t for t in out if a <= t.day < b], [t for t in out if t.day >= b]]
            print("    " + " | ".join(f"{lbl}: {s['n']} tr {s['exp_r']:+.2f}R/tr WR {s['wr']:.0f}%"
                                      for lbl, s in zip((f"<{a}", f"<{b}", f">={b}"), map(rc2.stats, parts))))
            print("    " + " | ".join(f"{y}: {len([t for t in out if t.day.year == y])} tr {sum(t.net_r for t in out if t.day.year == y):+.1f}R"
                                      for y in sorted({t.day.year for t in out})))
            ex = Counter(t.reason for t in out)
            kinds = Counter(t.kind.split('x')[0] for t in out)
            print(f"    exits {dict(ex)}  levels {dict(kinds)}  longs {sum(t.side > 0 for t in out)} shorts {sum(t.side < 0 for t in out)}")
        print("    funnel " + ", ".join(f"{k} {v}" for k, v in fn.items()))


def main():
    data = {i: rc.load(i) for i in ("NQ", "ES")}
    base = rc2.Cfg()
    his_days(data, base)
    his_days(data, replace(base, turn="FILL"))
    if "--his" in sys.argv:
        return
    full(data, base, "BASE (our spec): pause-candle stop entry, stop under the higher low, 2R")
    if "--quick" in sys.argv:
        return
    variants = [
        ("3R target", replace(base, target_r=3.0)),
        ("2R + breakeven at 1.5R", replace(base, be_r=1.5)),
        ("stop beyond the extreme X", replace(base, stop_mode="EXTREME")),
        ("entry beyond the break candle", replace(base, entry="BREAK")),
        ("levels: single M15 swings count", replace(base, min_touches=1)),
        ("his timing: X at 09:40-09:50 or 09:55-10:05", replace(base, timing=True)),
        ("big levels only: overnight + previous day", replace(base, kinds=("ON", "PD"))),
        ("timing + big levels", replace(base, timing=True, kinds=("ON", "PD"))),
    ]
    only = [a for a in sys.argv[1:] if a.startswith("--only=")]
    for label, cfg in variants[int(only[0][7:]):] if only else variants:
        full(data, cfg, label)


if __name__ == "__main__":
    main()
