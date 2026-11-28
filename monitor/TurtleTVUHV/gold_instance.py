"""gold_instance.py - Turtle TV UHV on GOLD FUTURES (GC) ticks, as a second instance beside the EUR/USD one.

Zee 2026-11-28: "i want the turtle TV UHV to work on a new dataset for GOLD FUTURES (GC CONTRACTS)".

The UHV engine, filters and detectors are written in EUR/USD units (1 pip = 0.0001, 1 point = 0.00001) and were checked against
MT5 in those units, so NOTHING in them is changed. Instead:

  * the instance is a MIRROR of this folder's code in monitor/TurtleTVGold (generated, git-ignored; rerun `mirror` after any code
    change here), with its own simdata/ and settings/ and its own port 8775;
  * gold prices are stored SCALED by 1e-4, so that $1.00 of gold = 1 "pip" (0.0001) and gold's $0.10 tick = 1 "point" (0.00001).
    Every pip setting therefore reads in DOLLARS of gold, and a gold minute has about the pip range of a EUR/USD minute.
    The mirror's chart multiplies prices back by 10,000 for display.
  * money: the engine pays $10 a pip a lot, so 1 lot = 10 oz = one MICRO gold contract (MGC); 10 lots = one GC contract.

Data = London Strategic Edge "GOLD" futures trade ticks (data/gold_futures_ticks/*.parquet, see lse_gold_ticks.py): time (UTC),
price, size. They are TRADES, not quotes, so bid and ask are rebuilt with the tick rule at a one-tick spread: a trade on an uptick
is taken as at the ask (bid = price - 0.10), on a downtick as at the bid (ask = price + 0.10), unchanged = as the trade before.
Minute bars as in append_ticks.py (from the bid), except v1 = CONTRACTS traded (real volume), not a tick count.
The series is the vendor's continuous "active" contract, NOT adjusted at contract rolls: a roll shows as a gap at a daily break.

    py monitor/TurtleTVUHV/gold_instance.py mirror     # copy the code, patch the price display
    py monitor/TurtleTVUHV/gold_instance.py build      # (stop the 8775 server first) rebuild the dataset from the parquet files
    monitor/TurtleTVGold/start_gold.bat                # the server on http://127.0.0.1:8775/

Everything this instance prints is a HYPOTHESIS: the MT5 parity check covers EUR/USD on PrimeXBT ticks, not futures trades with
rebuilt quotes.
"""
import datetime as dt
import glob
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GOLD = HERE.parent / "TurtleTVGold"
SRC = ROOT / "data" / "gold_futures_ticks"
SCALE = 1e-4            # $1 of gold -> 0.0001 (one engine pip)
TICK = 0.10             # GC minimum price step, $
PORT = 8775
SKIP_DIRS = {"simdata", "runs", "research", "asks", "__pycache__", "settings"}
SKIP_FILES = {"server.log", "prof.out"}


def mirror():
    GOLD.mkdir(exist_ok=True)
    n = 0
    for p in HERE.iterdir():
        if p.is_dir():
            if p.name in SKIP_DIRS:
                continue
            shutil.copytree(p, GOLD / p.name, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
            n += 1
        elif p.name not in SKIP_FILES:
            shutil.copy2(p, GOLD / p.name)
            n += 1
    if not (GOLD / "settings").exists():                       # the EUR/USD saves as a starting point; gold's own saves live on here
        shutil.copytree(HERE / "settings", GOLD / "settings")
    for d in ("simdata", "runs"):
        (GOLD / d).mkdir(exist_ok=True)
    js = GOLD / "static" / "app.js"
    s = js.read_text(encoding="utf-8")
    for old, new in (
        ("const f2 = (v) => (v == null ? '–' : Math.abs(+v) < 10 ? (+v).toFixed(5) : (+v).toFixed(2));",
         "const f2 = (v) => (v == null ? '–' : Math.abs(+v) < 1 && Math.abs(+v) > 0.05 ? (+v * 10000).toFixed(1) : Math.abs(+v) < 10 ? (+v).toFixed(5) : (+v).toFixed(2));"),
        ("priceFormatter: (v) => (Math.abs(v) >= 10 ? Math.round(v).toLocaleString('en-US') : Number(v).toFixed(5)) },",
         "priceFormatter: (v) => (Math.abs(v) >= 10 ? Math.round(v).toLocaleString('en-US') : (Number(v) * 10000).toFixed(1)) },"),
        ("v = (x) => `<b style=\"color:${col}\">${Number(x).toFixed(5)}</b>`;",
         "v = (x) => `<b style=\"color:${col}\">${(Number(x) * 10000).toFixed(1)}</b>`;"),
        ("\"EURUSD · PrimeXBT ticks · 1 min\"", "\"GOLD futures (GC) · LSE trade ticks · 1 min\""),
    ):
        assert s.count(old) == 1, "app.js changed: update gold_instance.mirror() -> " + old[:50]
        s = s.replace(old, new)
    js.write_text(s, encoding="utf-8")
    html = GOLD / "static" / "index.html"
    h = html.read_text(encoding="utf-8")
    span = "?"
    info = GOLD / "simdata" / "gold_dataset.json"
    if info.exists():
        d = json.loads(info.read_text())
        span = d["from"][:10] + " to " + d["to"][:10]
    for old, new in (
        (">EURUSD · PrimeXBT ticks · 1 min<", ">GOLD futures (GC) · LSE trade ticks · 1 min<"),
        (">2026 · 1-minute · EUR/USD · PrimeXBT ticks (Mar 6 – Nov 4)<", ">1-minute · GOLD futures (GC) · LSE trade ticks (" + span + ")<"),
    ):
        assert h.count(old) == 1, "index.html changed: update gold_instance.mirror() -> " + old[:50]
        h = h.replace(old, new)
    a, b = h.find("<title>"), h.find("</title>")
    if a >= 0 and b > a:
        h = h[:a] + "<title>Turtle TV UHV - GOLD futures" + h[b:]
    html.write_text(h, encoding="utf-8")
    (GOLD / "start_gold.bat").write_text(
        "@echo off\r\nrem Turtle TV UHV on gold futures ticks: http://127.0.0.1:%d/  (a generated mirror of monitor\\TurtleTVUHV - see gold_instance.py)\r\n"
        "cd /d C:\\Users\\zeesh\\turtle\r\nset TTV_PORT=%d\r\n"
        "start \"\" \"C:\\Users\\zeesh\\AppData\\Local\\Programs\\Python\\Python312-arm64\\pythonw.exe\" monitor\\TurtleTVGold\\server.py\r\n"
        "timeout /t 3 >nul\r\nstart \"\" http://127.0.0.1:%d/\r\n" % (PORT, PORT, PORT), encoding="ascii")
    (GOLD / "GENERATED.txt").write_text("Generated by monitor/TurtleTVUHV/gold_instance.py mirror on %s. Do not edit the code here: edit "
                                        "TurtleTVUHV and mirror again. simdata/ and settings/ are this instance's own.\n" % dt.date.today())
    print(f"mirrored {n} entries into {GOLD}")


def load_ticks():
    import duckdb
    man = json.loads((SRC / "manifest.json").read_text())
    files = [str(SRC / f["file"]).replace("\\", "/") for f in man["files"] if f.get("file")]
    q = "select epoch_ns(time) as t, price, size from read_parquet([%s]) order by time" % ",".join("'%s'" % f for f in files)
    r = duckdb.sql(q).fetchnumpy()
    return r["t"].astype(np.int64) / 1e9, r["price"].astype(np.float64), r["size"].astype(np.float64), len(files)


def build():
    sys.path.insert(0, str(HERE))
    os.environ.setdefault("NUMBA_CPU_NAME", "generic")
    import sim
    SD = GOLD / "simdata"
    SD.mkdir(parents=True, exist_ok=True)
    try:
        for f in glob.glob(str(SD / "year1_*.npy")):
            os.remove(f)
    except PermissionError:
        sys.exit("the 8775 server holds simdata/year1_*.npy open - stop it first")
    T, P, S, nf = load_ticks()
    assert (np.diff(T) >= 0).all()
    d = np.sign(np.diff(P, prepend=P[0]))                       # tick rule: last non-zero price change
    idx = np.where(d != 0, np.arange(len(d)), 0)
    np.maximum.accumulate(idx, out=idx)
    side = d[idx]
    side[side == 0] = 1.0                                       # before the first change: taken as at the ask
    bid = np.round((P - np.where(side > 0, TICK, 0.0)) * SCALE, 5)
    ask = np.round((P + np.where(side < 0, TICK, 0.0)) * SCALE, 5)
    m = (T // 60).astype(np.int64) * 60
    t1, first = np.unique(m, return_index=True)
    last = np.r_[first[1:], len(m)] - 1
    o, c = bid[first], bid[last]
    h, l = np.maximum.reduceat(bid, first), np.minimum.reduceat(bid, first)
    v = np.add.reduceat(S, first)
    sp = np.round(np.add.reduceat(ask - bid, first) / (last - first + 1), 6)
    atr, adx = sim._atr_adx(o, h, l, c, 14)
    k1, f1, m2c, roll = sim._timeline(t1, t1)
    z = np.zeros(len(t1))
    np.savez_compressed(SD / "year1.npz", t15=t1, hr15=((t1 // 3600) % 24).astype(np.int64), o15=o, h15=h, l15=l, c15=c, ef=z, es=z,
                        adx=adx, atr=atr, t1=t1, o1=o, h1=h, l1=l, c1=c, sp1=sp, k1=k1, first1=f1, m2c=m2c, roll=roll,
                        events=np.array([], dtype=object), v1=v)
    np.savez(SD / "uhv_ticks_all.npz", t=T.astype(np.float64), bid=bid.astype(np.float32), ask=ask.astype(np.float32))
    n = 0
    for f in glob.glob(str(SD / "det_cache" / "setups_*.json")) + glob.glob(str(SD / "uhv_setups.json")) + glob.glob(str(SD / "detlab_*.json")):
        os.remove(f)
        n += 1
    u = lambda x: dt.datetime.fromtimestamp(int(x), dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    gaps = np.where(np.diff(t1) >= 1800)[0]
    jump = (o[gaps + 1] - c[gaps]) / SCALE
    big = np.argsort(-np.abs(jump))[:8]
    info = {"built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "files": nf, "ticks": int(len(T)), "bars": int(len(t1)),
            "from": u(t1[0]), "to": u(t1[-1]), "contracts": float(S.sum()), "scale": SCALE, "tick_usd": TICK,
            "median_bar_range_usd": float(np.median(h - l) / SCALE), "median_bar_volume": float(np.median(v)),
            "largest_break_gaps_usd": [[u(t1[gaps[i]]), u(t1[gaps[i] + 1]), round(float(jump[i]), 1)] for i in sorted(big)]}
    (SD / "gold_dataset.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))
    print(f"caches cleared ({n}); start the server and GET /api/uhv_setups?ds=year1 once")


if __name__ == "__main__":
    {"mirror": mirror, "build": build}[sys.argv[1] if len(sys.argv) > 1 else ""]()
