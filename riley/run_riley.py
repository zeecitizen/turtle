"""Run the Riley Coleman presets on Nasdaq-100 and S&P 500 and print the report (spec VAL-03/04, page 26).
PYTHON BACKTEST = HYPOTHESIS ONLY (CLAUDE.md). py riley/run_riley.py [NQ|ES ...] [--build]"""
import json
import sys
from dataclasses import replace
from datetime import datetime, timezone

import numpy as np

import rc_backtest as rc

FUNNEL = ["days", "days_with_zones", "impulses", "zone_touched", "engaged", "broke", "pullback_started", "signal", "orders", "filled"]
SKIPS = ["no_zones", "impulse_no_zone", "no_reference", "pierced_too_far", "setup_expired", "entry_window_closed", "outside_pullback_bar",
         "retest_new_extreme", "retest_doji", "pullback_too_long", "retest_bad_geometry", "weak_signal_candle", "weak_break_candle", "depth_gate",
         "crossed", "entry_inside_opposing_zone", "no_target", "not_enough_room", "over_risk_budget", "order_expired", "order_cancelled_price",
         "zone_broken_during_setup", "no_0930_bar", "gap_in_window", "news_freeze"]


def line(name, s):
    if s["n"] == 0:
        return f"{name:24s} no trades"
    return (f"{name:24s} n {s['n']:4d}  WR {s['wr']:5.1f}%  avgW {s['avg_win_r']:+.2f}R avgL {s['avg_loss_r']:+.2f}R  exp {s['exp_r']:+.3f}R  "
            f"sum {s['sum_r']:+7.1f}R  PF {s['pf']:.2f}  DD {s['dd_r']:5.1f}R  streak {s['streak']:2d}  ${s['usd']:+8.0f}  ambiguous {s['ambiguous']}")


def split(trades, days):
    d = sorted(days)
    a, b = d[int(len(d) * 0.6)], d[int(len(d) * 0.8)]
    return ([t for t in trades if t.day < a], [t for t in trades if a <= t.day < b], [t for t in trades if t.day >= b]), (a, b)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    insts = args or ["NQ", "ES"]
    if "--build" in sys.argv:
        from datetime import date, timedelta
        start = date(2023, 1, 1)
        days = [start + timedelta(i) for i in range((date.today() - start).days)]
        for inst in insts:
            for side in ("BID", "ASK"):
                dl.build(rc.INSTR[inst]["sym"], side, days)
    out = {}
    for inst in insts:
        data = rc.load(inst)
        bid = data[0]
        f0 = datetime.fromtimestamp(int(bid.t[0]), timezone.utc).date()
        f1 = datetime.fromtimestamp(int(bid.t[-1]), timezone.utc).date()
        days = rc.trading_days(bid)
        print(f"\n===== {rc.INSTR[inst]['name']}  ·  Blueberry CFD 1-minute data {f0} .. {f1}  ·  {len(days)} sessions")
        res = {}
        runs = [(n, c) for n, c in rc.PRESETS.items()] + [
            ("BASE no $50 cap (R)", replace(rc.PRESETS["BASE_PULLBACK"], enforce_budget=False)),
            ("STRUCTURE no $50 cap", replace(rc.PRESETS["MANAGED_STRUCTURE"], enforce_budget=False)),
            ("THRESHOLD no $50 cap", replace(rc.PRESETS["MANAGED_THRESHOLD"], enforce_budget=False)),
            ("BASE 09:58-10:03 freeze", replace(rc.PRESETS["BASE_PULLBACK"], news_freeze=True, enforce_budget=False)),
        ]
        for name, cfg in runs:
            trades, fn = rc.backtest(inst, cfg, data)
            s = rc.stats(trades)
            print(line(name, s))
            parts, (a, b) = split(trades, days)
            print("    " + " | ".join(f"{lbl} {st['n']} tr, {st.get('exp_r', 0):+.2f}R/tr, WR {st.get('wr', 0):.0f}%"
                                      for lbl, st in zip((f"dev <{a}", f"valid <{b}", "untouched last 20%"), map(rc.stats, parts))))
            yrs = sorted({t.day.year for t in trades})
            print("    " + " | ".join(f"{y}: {len([t for t in trades if t.day.year == y])} tr {sum(t.net_r for t in trades if t.day.year == y):+.1f}R"
                                      for y in yrs))
            if name in ("BASE_PULLBACK", "BASE no $50 cap (R)"):
                print("    funnel: " + " -> ".join(f"{k} {fn[k]}" for k in FUNNEL))
                print("    skips:  " + ", ".join(f"{k} {fn[k]}" for k in SKIPS if fn[k]))
                ex = [t for t in trades][:4]
                for t in ex:
                    print(f"    e.g. {t.day} {'SHORT' if t.side < 0 else 'LONG '} zone {t.zone[0]:.2f}-{t.zone[1]:.2f} X {t.X:.2f} ref {t.ref:.2f} B {t.B:.2f} "
                          f"P {t.P:.2f} depth {t.depth:.2f} E {t.E:.2f} S {t.S:.2f} T {t.T:.2f} room {t.room_r:.1f}R fill {t.fill:.2f} "
                          f"exit {t.exit:.2f} {t.reason} {t.net_r:+.2f}R ${t.usd:+.0f}")
            res[name] = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in s.items()}
            res[name]["funnel"] = dict(fn)
            res[name]["trades"] = [{"day": str(t.day), "side": t.side, "E": t.E, "S": t.S, "T": t.T, "fill": t.fill, "exit": t.exit,
                                    "reason": t.reason, "net_r": t.net_r, "usd": t.usd, "contracts": t.contracts, "ambiguous": t.ambiguous}
                                   for t in trades]
        out[inst] = res
    (rc.DATA.parent / "results.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
