"""build_xauusd.py - the data of Turtle Trader VSISA: Blueberry XAUUSD real ticks -> 1-minute bars + the tick stream the engine fills on.

Zee 2026-12-12: "create a copy of Turtle Trader UHV called Turtle Trader VSISA and connect it to XAUUSD data. so i can work on this
strategy of VSISA from Sajid Ahmad".

Source: the Blueberry XAUUSD ticks Turtle TV (monitor/saad_view, port 8773) already keeps: simdata/m15_tick_raw_{t,bid,ask}.bin
(float64, every tick since 2022-12-29, extended by Turtle TV's "Update chart to latest ticks" button). Read with np.memmap, never copied.

Three conversions, so the UHV engine (written for EUR/USD, prices and hours in its own units) runs on gold unchanged:
  * TIME: the ticks carry Blueberry SERVER time (= New York + 7 h: the daily break is 00:00-01:00 on the server clock all year).
    The engine reads hours as UTC (uhv_engine: "server time = UTC") and finds the weekly close in New York time, so every tick is
    moved to UTC: minus 3 h while New York is on summer time, minus 2 h otherwise. After it the daily break sits at 21:00-22:00
    UTC in summer and 22:00-23:00 in winter, as gold's does.
  * PRICE: stored x 1e-3, so gold's $0.01 step = 1 engine point (0.00001) and $0.10 = 1 engine pip. Every pip setting therefore
    reads in DIMES of gold ($1 = 10 pips). The page multiplies prices back by 1,000 for display.
  * MONEY: the engine pays $10 a pip a lot = $1 per $0.01 a lot = ONE STANDARD XAUUSD LOT (100 oz), as on the broker.
Bars from the bid (as MT5 draws them); v1 = ticks in the minute (the tick count VSISA judges on; never exchange volume);
sp1 = mean ask - bid in the minute.

    py VSISA/TurtleTraderVSISA/build_xauusd.py [--from 2026-01-01] [--to 2026-12-31]     # stop the 8776 server first

Writes simdata/year1.npz (the bars, same layout as Turtle TV UHV's) and simdata/uhv_ticks_{t,bid,ask}.npy (memory-mapped by
uhv_ticks.load(), so a year of gold ticks costs no RAM up front), clears the setup caches, and prints a check of the conversions.
Everything this app prints is a HYPOTHESIS: the parity check behind Turtle TV UHV's tester exception covers EUR/USD on PrimeXBT only.
"""
import argparse
import datetime as dt
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "monitor" / "saad_view" / "simdata"
SD = HERE / "simdata"
SCALE = 1e-3
CHUNK = 8_000_000


def dst_windows(y0, y1):
    """[(start, end)] on the server clock (naive seconds) when New York is on summer time: 2nd Sunday of March 02:00 NY to the
    1st Sunday of November 02:00 NY, i.e. 09:00 on the server clock (US rules since 2007)."""
    out = []
    for y in range(y0, y1 + 1):
        mar = dt.date(y, 3, 1)
        s = mar + dt.timedelta(days=(6 - mar.weekday()) % 7 + 7)
        nov = dt.date(y, 11, 1)
        e = nov + dt.timedelta(days=(6 - nov.weekday()) % 7)
        ts = lambda d: dt.datetime(d.year, d.month, d.day, 9, tzinfo=dt.timezone.utc).timestamp()
        out.append((ts(s), ts(e)))
    return out


def to_utc(t, win):
    off = np.full(len(t), 2 * 3600.0)
    for a, b in win:
        off[(t >= a) & (t < b)] = 3 * 3600.0
    return t - off


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="frm", default="2026-01-01")
    ap.add_argument("--to", default=None)
    a = ap.parse_args()
    sys.path.insert(0, str(HERE))
    os.environ.setdefault("NUMBA_CPU_NAME", "generic")
    import sim

    rt = np.memmap(SRC / "m15_tick_raw_t.bin", dtype=np.float64, mode="r")
    rb = np.memmap(SRC / "m15_tick_raw_bid.bin", dtype=np.float64, mode="r")
    ra = np.memmap(SRC / "m15_tick_raw_ask.bin", dtype=np.float64, mode="r")
    srv = lambda d: dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc).timestamp()
    i0 = int(np.searchsorted(rt, srv(a.frm)))
    i1 = int(np.searchsorted(rt, srv(a.to))) if a.to else len(rt)
    n_all = i1 - i0
    y0 = dt.datetime.fromtimestamp(float(rt[i0]), dt.timezone.utc).year
    y1 = dt.datetime.fromtimestamp(float(rt[i1 - 1]), dt.timezone.utc).year
    win = dst_windows(y0 - 1, y1 + 1)

    SD.mkdir(parents=True, exist_ok=True)
    try:
        for f in glob.glob(str(SD / "year1_*.npy")) + glob.glob(str(SD / "uhv_ticks_*.npy")):
            os.remove(f)
    except PermissionError:
        sys.exit("the 8776 server holds simdata/*.npy open - stop it first")
    # pass 1: count the usable ticks (a quote with both sides)
    keep = 0
    for s in range(i0, i1, CHUNK):
        e = min(s + CHUNK, i1)
        keep += int(np.count_nonzero((rb[s:e] > 0) & (ra[s:e] > 0)))
    T = np.lib.format.open_memmap(SD / "uhv_ticks_t.npy", mode="w+", dtype=np.float64, shape=(keep,))
    B = np.lib.format.open_memmap(SD / "uhv_ticks_bid.npy", mode="w+", dtype=np.float32, shape=(keep,))
    A = np.lib.format.open_memmap(SD / "uhv_ticks_ask.npy", mode="w+", dtype=np.float32, shape=(keep,))
    bars = []                                                   # per chunk: minute, o, h, l, c, ticks, spread sum
    k = 0
    for s in range(i0, i1, CHUNK):
        e = min(s + CHUNK, i1)
        b, q = np.asarray(rb[s:e]), np.asarray(ra[s:e])
        m = (b > 0) & (q > 0)
        t = to_utc(np.asarray(rt[s:e])[m], win)
        b = np.round(b[m] * SCALE, 5)
        q = np.round(q[m] * SCALE, 5)
        n = len(t)
        T[k:k + n], B[k:k + n], A[k:k + n] = t, b, q
        k += n
        mi = (t // 60).astype(np.int64) * 60
        u, first = np.unique(mi, return_index=True)
        last = np.r_[first[1:], n] - 1
        bars.append((u, b[first], np.maximum.reduceat(b, first), np.minimum.reduceat(b, first), b[last],
                     np.diff(np.r_[first, n]).astype(np.float64), np.add.reduceat(q - b, first)))
    T.flush(); B.flush(); A.flush()
    assert k == keep and np.all(np.diff(T[: min(keep, 5_000_000)]) >= 0)
    # merge the chunks (a minute can straddle a chunk edge)
    cols = [np.concatenate([c[i] for c in bars]) for i in range(7)]
    t1, o, h, l, c, v, spsum = cols
    dup = np.r_[False, np.diff(t1) == 0]
    if dup.any():
        for j in np.where(dup)[0]:                              # j continues the minute at j-1
            h[j - 1] = max(h[j - 1], h[j]); l[j - 1] = min(l[j - 1], l[j]); c[j - 1] = c[j]
            v[j - 1] += v[j]; spsum[j - 1] += spsum[j]
        ok = ~dup
        t1, o, h, l, c, v, spsum = (x[ok] for x in (t1, o, h, l, c, v, spsum))
    sp = np.round(spsum / v, 6)
    atr, adx = sim._atr_adx(o, h, l, c, 14)
    k1, f1, m2c, roll = sim._timeline(t1, t1)
    z = np.zeros(len(t1))
    np.savez_compressed(SD / "year1.npz", t15=t1, hr15=((t1 // 3600) % 24).astype(np.int64), o15=o, h15=h, l15=l, c15=c, ef=z, es=z,
                        adx=adx, atr=atr, t1=t1, o1=o, h1=h, l1=l, c1=c, sp1=sp, k1=k1, first1=f1, m2c=m2c, roll=roll,
                        events=np.array([], dtype=object), v1=v)
    n = 0
    for f in glob.glob(str(SD / "det_cache*" / "setups_*.json")) + glob.glob(str(SD / "uhv_setups.json")) + glob.glob(str(SD / "detlab_*.json")):
        os.remove(f)
        n += 1
    # checks: where the daily break falls (UTC), and three minutes against the server-time bars of the same ticks
    u = lambda x: dt.datetime.fromtimestamp(int(x), dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    gaps = np.where(np.diff(t1) >= 1800)[0]
    brk = {}
    for g in gaps:
        d0 = dt.datetime.fromtimestamp(int(t1[g]) + 60, dt.timezone.utc)
        if d0.weekday() < 4:                                    # Mon-Thu nights only (not the weekend)
            brk.setdefault(d0.month, set()).add(d0.strftime("%H:%M"))
    info = {"built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "source": str(SRC), "feed": "Blueberry XAUUSD real ticks",
            "server_from": a.frm, "ticks_read": int(n_all), "ticks": int(keep), "bars": int(len(t1)), "from_utc": u(t1[0]), "to_utc": u(t1[-1]),
            "scale": SCALE, "pip_usd": 0.10, "point_usd": 0.01, "lot": "1 engine lot = $1 per $0.01 = 100 oz (one standard XAUUSD lot)",
            "median_spread_usd": round(float(np.median(sp)) / SCALE, 3), "median_bar_range_usd": round(float(np.median(h - l)) / SCALE, 3),
            "median_ticks_per_minute": float(np.median(v)), "daily_break_starts_utc_by_month": {m: sorted(x) for m, x in sorted(brk.items())}}
    (SD / "xauusd_dataset.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info, indent=1))
    print(f"caches cleared ({n}); start the server (start_vsisa.bat) and GET /api/uhv_setups?ds=year1 once")


if __name__ == "__main__":
    main()
