"""Relaxed research variants (NOT the spec, NOT Riley's exact rules): longer setup timer, looser overshoot, smaller impulse.
Every cell reported. PYTHON BACKTEST = HYPOTHESIS ONLY."""
import sys
from dataclasses import replace
import rc_backtest as rc
import run_riley as rr
for inst in sys.argv[1:] or ["NQ", "ES"]:
    data = rc.load(inst)
    days = rc.trading_days(data[0])
    print(f"\n== {inst}  one contract, R after 1-tick slip each way and $2 fees; dev / valid / last 20% = 60/20/20 by date")
    for ttl in (30, 60):
        for imp, eff in ((1.5, 0.75), (1.0, 0.6)):
            for style in ("PULLBACK", "EARLY_BREAK"):
                for mode in ("FIXED", "STRUCTURE"):
                    kw = dict(pierce_atr=2.0, setup_ttl=ttl, min_impulse_atr=imp, min_efficiency=eff, enforce_budget=False, exit_mode=mode, entry_style=style)
                    if style == "EARLY_BREAK":
                        kw["stop_anchor"] = "EXTREME"
                    cfg = replace(rc.Cfg(), **kw)
                    tr, fn = rc.backtest(inst, cfg, data)
                    s = rc.stats(tr)
                    lbl = f"ttl {ttl:2d} imp {imp} eff {eff} {style[:5]:5s} {mode[:6]:6s}"
                    if not s["n"]:
                        print(f"{lbl} no trades (engaged {fn['engaged']} broke {fn['broke']} signal {fn['signal']} orders {fn['orders']})"); continue
                    ps = [rc.stats(p) for p in rr.split(tr, days)[0]]
                    fits = sum(1 for t in tr if (abs(t.E - t.S) / 0.25 + 2) * 0.25 * rc.INSTR[inst]["pv"] + 2 <= 50)
                    print(f"{lbl} n {s['n']:3d} ({s['n']/len(days)*5:.2f}/wk) WR {s['wr']:3.0f}% avgW {s['avg_win_r']:+.2f} avgL {s['avg_loss_r']:+.2f} "
                          f"exp {s['exp_r']:+.2f}R sum {s['sum_r']:+6.1f}R PF {s['pf']:.2f} | dev {ps[0].get('n',0)}/{ps[0].get('sum_r',0):+.1f}R "
                          f"valid {ps[1].get('n',0)}/{ps[1].get('sum_r',0):+.1f}R last {ps[2].get('n',0)}/{ps[2].get('sum_r',0):+.1f}R | fit $50 {fits} | ambig {s['ambiguous']}")
                    sys.stdout.flush()
