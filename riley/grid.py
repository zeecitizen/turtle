"""Sensitivity of the spec's two conflicting numbers (pierce tolerance vs impulse size), every cell reported - no picking.
PYTHON BACKTEST = HYPOTHESIS ONLY."""
import sys
from dataclasses import replace
import rc_backtest as rc
import run_riley as rr
for inst in sys.argv[1:] or ["NQ", "ES"]:
    data = rc.load(inst)
    days = rc.trading_days(data[0])
    print(f"\n== {inst}  (one contract, no $50 cap, FIXED 2R exits; R after 1-tick slip each way and $2 fees)")
    for imp in (2.0, 1.5):
        for pierce in (0.5, 1.0, 1.5, 2.0, 3.0):
            for mode in ("FIXED", "STRUCTURE"):
                cfg = replace(rc.Cfg(), pierce_atr=pierce, min_impulse_atr=imp, enforce_budget=False, exit_mode=mode)
                tr, fn = rc.backtest(inst, cfg, data)
                s = rc.stats(tr)
                parts, _ = rr.split(tr, days)
                ps = [rc.stats(p) for p in parts]
                if s["n"]:
                    print(f"impulse {imp} pierce {pierce:3.1f} {mode:9s} n {s['n']:3d} ({s['n']/len(days)*5:.2f}/wk) WR {s['wr']:4.0f}% exp {s['exp_r']:+.2f}R sum {s['sum_r']:+6.1f}R PF {s['pf']:.2f} "
                          f"| dev {ps[0].get('n',0)} {ps[0].get('sum_r',0):+.1f}R  valid {ps[1].get('n',0)} {ps[1].get('sum_r',0):+.1f}R  last20% {ps[2].get('n',0)} {ps[2].get('sum_r',0):+.1f}R"
                          f" | fits $50: {sum(1 for t in tr if (abs(t.E-t.S)/0.25+2)*0.25*rc.INSTR[inst]['pv']+2 <= 50)} | ambig {s['ambiguous']}")
                else:
                    print(f"impulse {imp} pierce {pierce:3.1f} {mode:9s} no trades  (engaged {fn['engaged']}, broke {fn['broke']}, signal {fn['signal']}, orders {fn['orders']})")
                sys.stdout.flush()
