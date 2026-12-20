"""build_m15_10y.py - Turtle TV's 10-year 15-minute dataset "m15y" (Zee 2026-12-20: "pull the data and append so that we have the data of past
10 years instead of having just 4 years 2023 - 2026 -> we'll have now loaded the data for 10 years that is 2016 - 2026").

Blueberry has no intraday gold history before late 2022 (its M15 export holds one bar a day for 2015-2021), so:
  2016-01-01 .. 2022-12-29  HistData.com XAUUSD 1-minute BID candles (data/histdata_xauusd/<year>.zip). Their clock is New York local time
                            (with daylight saving, whatever their notes say): Blueberry server time = HistData time + 7 h. Checked on 2023,
                            where both exist: median |close difference| $0.09-0.12 in every month at +7 h, $1+ at any other shift.
                            Minutes inside Blueberry's daily break and weekends dropped.
                            No ask in HistData: spread = Blueberry's median spread for that server hour in 2023 (a model, not a quote).
                            (Dukascopy bid+ask was the first choice; its server rate-limits / blocks after a few dozen files.)
  2022-12-29 .. now         the existing 4-year Blueberry dataset "m15" (m15.npz + its real-tick files), unchanged
Minutes from HistData have no ticks: each one becomes ONE pseudo-second with four points (open, first extreme, second extreme, close) on both bid
and ask - MT5's "1-minute OHLC" model; the extreme order is the engine's own guess (close >= open: low first).
Raw ticks (exit fills, range-box volume weights) are the 4-year files: older minutes have none, and the engine then fills at the level.

Writes simdata/m15y.npz, m15y_realspread.npy, m15y_hford.npy, m15y_tick_{bid4,ask4,time4,sec}.bin, m15y_tick_points.json. m15 is not touched.
    py monitor/saad_view/build_m15_10y.py
Tester = a hypothesis; MT5 promotes (MT5 needs a custom symbol with these minutes for 2016-2022)."""
import json, lzma, os, shutil, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SIMDATA = HERE / "simdata"
HIST = HERE.parents[1] / "data" / "histdata_xauusd"
sys.path.insert(0, str(HERE))
import sim  # noqa: E402

START = datetime(2016, 1, 1)


def read_side(path, day_utc):
    raw = lzma.decompress(path.read_bytes()) if path.stat().st_size else b""
    a = np.frombuffer(raw, dtype=">u4").reshape(-1, 6) if raw else np.zeros((0, 6), dtype=">u4")
    if not len(a):
        return None
    vol = np.frombuffer(a[:, 5].astype(">u4").tobytes(), dtype=">f4").astype(np.float64)
    t = day_utc + a[:, 0].astype(np.int64)
    o, c, lo, hi = (a[:, k].astype(np.float64) / 1000.0 for k in (1, 2, 3, 4))
    return t, o, hi, lo, c, vol


def load_dukascopy():
    rows = []
    for yd in sorted(DUKA.glob("20*")):
        for md in sorted(yd.glob("*")):
            for fb in sorted(md.glob("*_BID.bi5")):
                day = datetime(int(yd.name), int(md.name), int(fb.name[:2]), tzinfo=timezone.utc)
                fa = fb.with_name(fb.name.replace("_BID", "_ASK"))
                if not fa.exists():
                    continue
                d0 = int(day.timestamp())
                b, a = read_side(fb, d0), read_side(fa, d0)
                if b is None or a is None or len(b[0]) != len(a[0]):
                    continue
                keep = (b[5] > 0) | (a[5] > 0)                     # a closed market repeats the last price with zero volume
                rows.append(np.column_stack([b[0][keep], *(x[keep] for x in b[1:5]), *(x[keep] for x in a[1:5])]))
    M = np.concatenate(rows)
    return M[np.argsort(M[:, 0], kind="stable")]


def load_histdata():
    import zipfile
    parts = []
    for y in range(2015, 2023):
        f = HIST / f"{y}.zip"
        if not f.exists():
            continue
        z = zipfile.ZipFile(f)
        n = [x for x in z.namelist() if x.endswith(".csv")][0]
        df = pd.read_csv(z.open(n), sep=";", header=None, names=["t", "o", "h", "l", "c", "v"], dtype={"t": str})
        t = pd.to_datetime(df.t, format="%Y%m%d %H%M%S").to_numpy().astype("datetime64[s]").astype(np.int64) + 7 * 3600   # -> Blueberry server time
        parts.append(np.column_stack([t, df.o, df.h, df.l, df.c]))
    M = np.concatenate(parts)
    return M[np.argsort(M[:, 0], kind="stable")]


def utc_to_server(t_utc):
    """Blueberry's clock = New York local time + 7 h (UTC+2 in US winter, UTC+3 in US summer)"""
    ny = pd.to_datetime(t_utc, unit="s", utc=True).tz_convert("America/New_York")
    off = np.array([o.total_seconds() for o in ny.map(lambda x: x.utcoffset())], dtype=np.int64)
    return (t_utc + off + 7 * 3600).astype(np.int64)


def main():
    z = dict(np.load(SIMDATA / "m15.npz", allow_pickle=True))
    t1o, t15o = z["t1"].astype(np.int64), z["t15"].astype(np.int64)
    first = int(t1o[0])
    print("existing m15 starts", datetime.utcfromtimestamp(first), "| candles", len(t15o), "minutes", len(t1o))

    M = load_histdata()
    ts = M[:, 0].astype(np.int64)
    # Blueberry's own trading minutes: drop the minutes of the day the broker never quotes (its daily break)
    mod_have = np.zeros(1440, bool); mod_have[np.unique((t1o % 86400) // 60)] = True
    sel = (ts >= sim._ep(START)) & (ts < first) & mod_have[(ts % 86400) // 60]
    dow = ((ts // 86400) + 4) % 7                                  # 0 = Sunday
    sel &= (dow >= 1) & (dow <= 5)                                 # Blueberry quotes Monday 01:00 - Friday close (server)
    M, ts = M[sel], ts[sel]
    _, u = np.unique(ts, return_index=True); M, ts = M[u], ts[u]
    bo, bh, bl, bc = (M[:, k] for k in range(1, 5))
    y23 = (t1o >= sim._ep(datetime(2023, 1, 1))) & (t1o < sim._ep(datetime(2024, 1, 1)))
    hr_sp = pd.Series(z["sp1"][y23]).groupby(((t1o[y23] // 3600) % 24)).median().reindex(range(24)).ffill().bfill().to_numpy()
    sp = np.maximum(hr_sp[(ts // 3600) % 24], 0.10)
    ao, ah, al, ac = bo + sp, bh + sp, bl + sp, bc + sp
    print("spread model by server hour ($):", [round(float(x), 2) for x in hr_sp])
    print("histdata minutes", len(ts), datetime.utcfromtimestamp(int(ts[0])), "->", datetime.utcfromtimestamp(int(ts[-1])),
          "| spread median", round(float(np.median(sp)), 3))

    # the 15-minute candles of the older minutes (bid)
    k = ts // 900 * 900
    starts = np.r_[0, np.flatnonzero(np.diff(k)) + 1]; ends = np.r_[starts[1:], len(k)]
    t15n = k[starts]
    o15n, c15n = bo[starts], bc[ends - 1]
    h15n = np.maximum.reduceat(bh, starts); l15n = np.minimum.reduceat(bl, starts)

    # seam: the old part must end before the first stored candle / minute
    assert t15n[-1] < t15o[0] and ts[-1] < t1o[0]
    gap = float(z["o15"][0] - c15n[-1])
    print(f"seam: HistData last close {c15n[-1]:.2f} at {datetime.utcfromtimestamp(int(t15n[-1]))} -> Blueberry first open {z['o15'][0]:.2f} "
          f"at {datetime.utcfromtimestamp(int(t15o[0]))} (difference {gap:+.2f})")

    t15 = np.concatenate([t15n, t15o]); t1 = np.concatenate([ts, t1o])
    o15 = np.concatenate([o15n, z["o15"]]); h15 = np.concatenate([h15n, z["h15"]]); l15 = np.concatenate([l15n, z["l15"]]); c15 = np.concatenate([c15n, z["c15"]])
    o1 = np.concatenate([bo, z["o1"]]); h1 = np.concatenate([bh, z["h1"]]); l1 = np.concatenate([bl, z["l1"]]); c1 = np.concatenate([bc, z["c1"]])
    sp1 = np.concatenate([sp, z["sp1"]])
    assert np.all(np.diff(t15) > 0) and np.all(np.diff(t1) > 0)
    k1, first1, m2c, roll = sim._timeline(t15, t1)
    atr, adx = sim._atr_adx(o15, h15, l15, c15)
    np.savez_compressed(SIMDATA / "m15y.npz", t15=t15, hr15=((t15 // 3600) % 24).astype(np.int64), o15=o15, h15=h15, l15=l15, c15=c15,
                        ef=np.zeros(len(t15)), es=np.zeros(len(t15)), adx=adx, atr=atr, t1=t1, o1=o1, h1=h1, l1=l1, c1=c1, sp1=sp1, k1=k1,
                        first1=first1, m2c=m2c, roll=roll, events=np.array([], dtype=object))
    np.save(SIMDATA / "m15y_realspread.npy", np.concatenate([sp, np.load(SIMDATA / "m15_realspread.npy")]))
    np.save(SIMDATA / "m15y_hford.npy", np.concatenate([np.full(len(ts), -1, dtype=np.int64), np.load(SIMDATA / "m15_hford.npy")]))

    # per-second points: one pseudo-second per Dukascopy minute, then the 4-year files byte for byte
    lowfirst = bc >= bo
    e1b, e2b = np.where(lowfirst, bl, bh), np.where(lowfirst, bh, bl)
    e1a, e2a = np.where(lowfirst, al, ah), np.where(lowfirst, ah, al)
    new = {"sec": ts.astype(np.int64), "bid4": np.column_stack([bo, e1b, e2b, bc]).ravel(), "ask4": np.column_stack([ao, e1a, e2a, ac]).ravel(),
           "time4": np.repeat(ts.astype(np.int64), 4)}
    man = json.loads((SIMDATA / "m15_tick_points.json").read_text(encoding="utf-8"))
    for n in ("sec", "bid4", "ask4", "time4"):
        dst = SIMDATA / f"m15y_tick_{n}.bin"
        with open(dst, "wb") as fo:
            new[n].tofile(fo)
            with open(SIMDATA / f"m15_tick_{n}.bin", "rb") as fi:
                shutil.copyfileobj(fi, fo, 64 * 1024 * 1024)
    sec_old = np.memmap(SIMDATA / "m15_tick_sec.bin", dtype=np.int64, mode="r")
    assert int(sec_old[0]) > int(ts[-1]), "the 4-year tick seconds must start after the last HistData minute"
    out = {"seconds": int(man["seconds"]) + len(ts), "ticks": int(man["ticks"]), "raw_from": "m15", "start": datetime.utcfromtimestamp(int(t1[0])).strftime("%Y.%m.%d"),
           "end": man.get("end"), "minutes_end": int(t1[-1]), "histdata_minutes": int(len(ts)), "histdata_until": int(ts[-1]),
           "built": datetime.now().isoformat(timespec="seconds"), "source": "2016-2022 HistData XAUUSD M1 bid (server clock = HistData + 7 h; spread = Blueberry 2023 median by server hour); 2022-12-29 on: m15 (Blueberry real ticks)"}
    (SIMDATA / "m15y_tick_points.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for n, size in (("sec", out["seconds"] * 8), ("bid4", 4 * out["seconds"] * 8), ("ask4", 4 * out["seconds"] * 8), ("time4", 4 * out["seconds"] * 8)):
        assert (SIMDATA / f"m15y_tick_{n}.bin").stat().st_size == size, n
    yrs = pd.Series(pd.to_datetime(t15, unit="s").year).value_counts().sort_index().to_dict()
    print("m15y candles", len(t15), "minutes", len(t1), "| candles per year", yrs)
    print("done - restart Turtle TV (server.py)")


if __name__ == "__main__":
    main()
