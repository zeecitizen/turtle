"""MT5 Strategy Tester runs of Saad_C_MaxPos3 on PXBT XAUUSDp M15 (the live account's broker and symbol), random delay, one run each.
    py mt5_saad.py <tag> <from> <to> [Input=Value ...]"""
import json
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\Users\zeesh\turtle\monitor\strategy_lab")
sys.path.insert(0, r"C:\Users\zeesh\turtle\VSISA\TurtleTraderVSISA")
import axi_rig  # noqa: E402
import mt5_check as M  # noqa: E402

OUT = Path(__file__).resolve().parent / "out" / "mt5_runs"
OUT.mkdir(exist_ok=True)


def run(tag, frm, to, sets, deposit=200000):
    t0 = time.time()
    r = axi_rig.run("Saad_C_MaxPos3", "XAUUSDp", "M15", sets, frm=frm, to=to, deposit=deposit, exec_mode=-1, tag=tag, rig="pxbt", timeout=14400)
    rep = Path(axi_rig.RIGS["pxbt"]) / "reports" / f"{tag}.htm"
    if not rep.exists():
        return {"tag": tag, "error": r.get("error") or "no report"}
    shutil.copy(rep, OUT / rep.name)
    T = M.mt5_trades(rep)
    p = [t["usd"] for t in T]
    big = [t for t in T if t["usd"] < -1000]
    eq, peak, dd = 0.0, 0.0, 0.0
    for t in sorted(T, key=lambda x: x["t_out"]):
        eq += t["usd"]; peak = max(peak, eq); dd = max(dd, peak - eq)
    res = {"tag": tag, "sets": sets, "from": frm, "to": to, "trades": len(T), "wins": sum(1 for x in p if x > 0), "net": round(sum(p), 2),
           "wr": round(100 * sum(1 for x in p if x > 0) / max(1, len(p)), 2), "dd": round(dd), "worst": round(min(p), 2) if p else 0,
           "big_losses": [(t["t_in"], t["side"], round(t["usd"])) for t in big], "report_net": r.get("net"), "secs": round(time.time() - t0)}
    (OUT / f"{tag}.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    tag, frm, to = sys.argv[1:4]
    sets = dict(a.split("=", 1) for a in sys.argv[4:])
    r = run(tag, frm, to, sets)
    print(json.dumps({k: v for k, v in r.items() if k != "big_losses"}))
    for b in r.get("big_losses", []):
        print("  big loss", b)
