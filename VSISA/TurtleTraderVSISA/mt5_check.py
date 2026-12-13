"""mt5_check.py - does vsisa_engine.py trade like VSISA.mq5? The same EA in MT5's Strategy Tester on the same Blueberry ticks, trade by trade.

Zee 2026-12-13 asked for the VSISA engine in Turtle Trader VSISA; it is a Python port of the EA, so it means nothing until MT5 agrees
(CLAUDE.md). This is that check.

  py VSISA/TurtleTraderVSISA/mt5_check.py install                  # once: XAUUSD_BB (Blueberry's own ticks) into the Blueberry rig C:\\mt5_rig_bb
  py VSISA/TurtleTraderVSISA/mt5_check.py run [from] [to] [ml]     # MT5 run, no delay, then the engine on the same window, compared
                                                                   #   ml = off (meta / regime / exhaustion off) | on (v1.30 defaults)

XAUUSD_BB = the custom symbol Zee's Blueberry terminal holds (built by mt5/BbTickClone.mq5 from BlueberryMarkets-Demo XAUUSD: the feed this
app's data comes from), Jan 1 - Oct 17 2026. It is defined in the rig as a copy of the rig's own XAUUSD.pi (market execution, margin) with
Blueberry's specs and sessions (mt5/BbSymbolDef.mq5), then its tick and bar files are copied in while the rig is closed.
"""
import html
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "monitor" / "strategy_lab"))
sys.path.insert(0, str(HERE))
import axi_rig  # noqa: E402

RIG = "bb"
LIVE_CUSTOM = Path(r"C:\Users\zeesh\AppData\Roaming\MetaQuotes\Terminal\27280402C90F04230EE7E17540AE21E1\bases\Custom")
SYMBOL = "XAUUSD_BB"
OUT = HERE / "simdata" / "mt5_check"
NO_WINDOW = 0x08000000
ML_OFF = {"InpMetaMode": "0", "InpRegimeMode": "0", "InpExhMode": "0"}


def install():
    R = Path(axi_rig.RIGS[RIG])
    axi_rig.kill_rig(RIG)
    scripts = R / "MQL5" / "Scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    src = (ROOT / "mt5" / "BbSymbolDef.mq5").read_text(encoding="utf-8")
    src = src.replace('input string InpOrigin = "XAUUSD_TK";', 'input string InpOrigin = "XAUUSD.pi";')   # the Blueberry rig's own gold symbol
    (scripts / "BbSymbolDef.mq5").write_text(src, encoding="utf-8")
    log = R / "compile.log"
    log.unlink(missing_ok=True)
    subprocess.run([str(R / "MetaEditor64.exe"), "/portable", f"/compile:{scripts / 'BbSymbolDef.mq5'}", f"/log:{log}"], creationflags=NO_WINDOW)
    if "Result: 0 errors" not in log.read_text(encoding="utf-16", errors="ignore"):
        sys.exit("BbSymbolDef did not compile")
    (R / "script.ini").write_text("[StartUp]\r\nScript=BbSymbolDef\r\nSymbol=XAUUSD.pi\r\nPeriod=M1\r\n", encoding="utf-16")
    proc = subprocess.Popen([str(R / "terminal64.exe"), "/portable", f"/config:{R / 'script.ini'}"])
    for _ in range(180):
        if proc.poll() is not None:
            break
        time.sleep(1)
    axi_rig.kill_rig(RIG)
    logs = sorted((R / "MQL5" / "Logs").glob("*.log"), key=lambda p: p.stat().st_mtime)
    lines = [ln.split("\t")[-1] for ln in logs[-1].read_text(encoding="utf-16", errors="ignore").splitlines() if "[bbdef]" in ln] if logs else []
    print("\n".join(lines[-3:]) or "no [bbdef] lines in the rig's log")
    for sub in ("ticks", "history"):
        dst = R / "Bases" / "Custom" / sub / SYMBOL
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(LIVE_CUSTOM / sub / SYMBOL, dst)
        print(sub, "copied:", sum(f.stat().st_size for f in dst.rglob("*") if f.is_file()) // 2 ** 20, "MB")


def deals(report):
    """the deal rows of an MT5 report: (server time, type, direction, volume, price, commission, swap, profit, comment)"""
    raw = Path(report).read_bytes()
    txt = raw.decode("utf-16", errors="ignore") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8", errors="ignore")
    i = txt.find("Deals")
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", txt[i:], re.S):
        td = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(td) >= 13 and re.match(r"\d{4}\.\d\d\.\d\d \d\d:\d\d:\d\d", td[0]) and td[3] in ("buy", "sell"):
            num = lambda s: float(s.replace(" ", "") or 0)   # noqa: E731
            out.append({"t": td[0], "type": td[3], "dir": td[4], "vol": num(td[5]), "price": num(td[6]), "comm": num(td[8]), "swap": num(td[9]),
                        "profit": num(td[10]), "comment": td[12]})
    return out


def mt5_trades(report):
    """pair in / out deals into trades (one position per in-deal, FIFO per direction)"""
    ds, openq, out = deals(report), [], []
    for d in ds:
        if d["dir"] == "in":
            openq.append(d)
        elif d["dir"] == "out" and openq:
            side = 1 if d["type"] == "sell" else -1                       # the closing deal is the opposite way
            cand = [n for n, o in enumerate(openq) if (o["type"] == "buy") == (side > 0)] or list(range(len(openq)))
            # several positions open at once: the one whose price move explains the deal's profit
            k = min(cand, key=lambda n: abs((d["price"] - openq[n]["price"]) * side * d["vol"] * 100 - d["profit"]))
            o = openq.pop(k)
            out.append({"side": side, "t_in": o["t"], "in": o["price"], "t_out": d["t"], "out": d["price"], "usd": d["profit"] + d["comm"] + o["comm"] + d["swap"],
                        "why": d["comment"]})
    return out


def run(frm="2026.07.01", to="2026.10.16", ml="off", skip_mt5=False):
    OUT.mkdir(parents=True, exist_ok=True)
    sets = dict(ML_OFF) if ml == "off" else {"InpMlLog": "true", "InpMlTag": "77"}
    r = {}
    if not skip_mt5:
      print("compile:", axi_rig.compile_ea("VSISA", rig=RIG))
      t0 = time.time()
      # deposit $200k: the rig's XAUUSD_BB inherits XAUUSD.pi's ~10% gold margin ($13,970 per 0.28 lot), so on $25k MT5 refuses the second
      # position ("not enough money", found 2026-12-13 on 13 Feb 06:30) - a fact about that test account, not about the EA's logic
      r = axi_rig.run("VSISA", SYMBOL, "M5", sets, frm=frm, to=to, deposit=200000, exec_mode=0, tag=f"vsisa_check_{ml}", rig=RIG, timeout=7200)
      print("MT5:", {k: r.get(k) for k in ("net", "pf", "trades", "error")}, f"{time.time() - t0:.0f} s")
    if r.get("error"):
        sys.exit(r["error"])
    report = Path(axi_rig.RIGS[RIG]) / "reports" / f"vsisa_check_{ml}.htm"
    shutil.copy(report, OUT / report.name)
    M = mt5_trades(report)
    import os
    os.environ.setdefault("NUMBA_CPU_NAME", "generic")
    import numpy as np
    import vsisa_engine as V
    tr, su, cnt = V.simulate({**sets, "InpVxDelay": "0"} if ml == "off" else {"InpVxDelay": "0"})
    srv = lambda t: datetime.fromtimestamp(t + float(V.srv_off(np.array([t]))[0]), timezone.utc).strftime("%Y.%m.%d %H:%M:%S")   # noqa: E731
    a = datetime.strptime(frm, "%Y.%m.%d").replace(tzinfo=timezone.utc).timestamp() - 3 * 3600
    b = datetime.strptime(to, "%Y.%m.%d").replace(tzinfo=timezone.utc).timestamp() - 2 * 3600
    end_of_test = {k for k in ()}
    E = [{"side": int(x[0]), "t_in": srv(x[1]), "in": round(x[2] * 1000, 2), "t_out": srv(x[4]), "out": round(x[5] * 1000, 2), "usd": x[6], "why": int(x[13])}
         for x in tr if a <= x[1] < b]
    key = lambda d: (d["t_in"][:16], d["side"])   # noqa: E731
    em, mm = {key(d): d for d in E}, {key(d): d for d in M}
    both = sorted(set(em) & set(mm))
    both_cmp = [k for k in both if "end of test" not in mm[k]["why"]]
    same_exit = [k for k in both_cmp if em[k]["t_out"][:16] == mm[k]["t_out"][:16] and abs(em[k]["out"] - mm[k]["out"]) <= 0.05]
    rep = {"window": [frm, to], "ml": ml, "mt5_trades": len(M), "engine_trades": len(E), "same_entry": len(both), "same_entry_and_exit": len(same_exit), "closed_by_end_of_test": len(both) - len(both_cmp),
           "mt5_net": round(sum(d["usd"] for d in M), 2), "engine_net": round(sum(d["usd"] for d in E), 2),
           "only_mt5": [mm[k] for k in sorted(set(mm) - set(em))][:40], "only_engine": [em[k] for k in sorted(set(em) - set(mm))][:40],
           "exit_differs": [{"mt5": mm[k], "engine": em[k]} for k in both_cmp if k not in same_exit][:40]}
    f = OUT / f"check_{ml}_{frm}_{to}.json".replace(":", "")
    f.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if not isinstance(v, list)}, indent=1))
    print("only MT5:", len(set(mm) - set(em)), " only engine:", len(set(em) - set(mm)), " same entry, other exit:", len(both_cmp) - len(same_exit), " ->", f)
    return rep


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "install":
        install()
    elif cmd == "run":
        run(*sys.argv[2:5], skip_mt5="--compare" in sys.argv)
    else:
        print(__doc__)
