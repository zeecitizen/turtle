"""append_m15_data.py - extend Turtle TV's 4-year M15 dataset with newer Blueberry exports (Zee 2026-12-09: "can we add this new data as
currently the chart is only showing till 20 oct").

   py monitor/saad_view/append_m15_data.py <M15.csv> <M1.csv> <ticks.csv>      (mt5/ExportBlueberryHistory.mq5 writes all three)
   py monitor/saad_view/append_m15_data.py --rollback <backup folder>

The last stored M15 candle and its minutes are REPLACED from the new exports (an export catches its last candle mid-way); everything before stays
byte-identical (checked). Ticks are appended after the last stored tick, through the same per-second reduction as build_m15_tick_points.py.
Before writing: the small files are copied to simdata/backup_append_<stamp>/ with the .bin sizes, so --rollback truncates the .bin files back.
Restart Turtle TV (server.py) afterwards: it keeps memory maps of the old file sizes."""
import json
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SIMDATA = HERE / "simdata"
sys.path.insert(0, str(HERE))
import sim  # noqa: E402
from build_m15_tick_points import emit_seconds  # noqa: E402

BINS = ("bid4", "ask4", "time4", "sec", "raw_t", "raw_bid", "raw_ask")
SMALL = ("m15.npz", "m15_hford.npy", "m15_realspread.npy", "m15_tick_points.json")


def read_bars(path, frm_t):
    out = []
    for line in Path(path).read_text().splitlines()[1:]:
        f = line.split("\t")
        if len(f) >= 9:
            t = sim._ep(datetime.strptime(f[0] + " " + f[1][:5], "%Y.%m.%d %H:%M"))
            if t >= frm_t:
                out.append((t, *[float(x) for x in f[2:6]], max(int(f[8]), 10) * 0.01))   # as sim.build_m15m1_dataset
    return np.array(sorted(out), dtype=np.float64)


def rollback(folder):
    folder = Path(folder)
    sizes = json.loads((folder / "bin_sizes.json").read_text())
    for name, size in sizes.items():
        with open(SIMDATA / f"m15_tick_{name}.bin", "r+b") as fh:
            fh.truncate(size)
    for f in SMALL:
        shutil.copy2(folder / f, SIMDATA / f)
    print("rolled back to", folder)


def main(m15_csv, m1_csv, ticks_csv):
    z = dict(np.load(SIMDATA / "m15.npz", allow_pickle=True))
    t15o, t1o = z["t15"].astype(np.int64), z["t1"].astype(np.int64)
    cut = int(t15o[-1])                                            # the last stored candle: replaced from the new export
    k15, k1n = int(np.searchsorted(t15o, cut)), int(np.searchsorted(t1o, cut))
    B, M = read_bars(m15_csv, cut), read_bars(m1_csv, cut)
    if not len(B) or int(B[0, 0]) != cut:
        raise SystemExit(f"the M15 export must start at or before the last stored candle {datetime.utcfromtimestamp(cut)}")
    kk = np.searchsorted(B[:, 0], M[:, 0], side="right") - 1
    M = M[(kk >= 0) & (M[:, 0] < B[np.maximum(kk, 0), 0] + 900)]

    raw_t = np.memmap(SIMDATA / "m15_tick_raw_t.bin", dtype=np.float64, mode="r")
    last_tick = float(raw_t[-1])
    del raw_t

    stamp = time.strftime("%Y%m%d_%H%M%S")
    bk = SIMDATA / f"backup_append_{stamp}"
    bk.mkdir()
    for f in SMALL:
        shutil.copy2(SIMDATA / f, bk / f)
    sizes = {n: (SIMDATA / f"m15_tick_{n}.bin").stat().st_size for n in BINS}
    (bk / "bin_sizes.json").write_text(json.dumps(sizes, indent=1))
    print("backup:", bk)

    # 1. candles and minutes
    o15 = np.concatenate([z["o15"][:k15], B[:, 1]]); h15 = np.concatenate([z["h15"][:k15], B[:, 2]])
    l15 = np.concatenate([z["l15"][:k15], B[:, 3]]); c15 = np.concatenate([z["c15"][:k15], B[:, 4]])
    t15 = np.concatenate([t15o[:k15], B[:, 0].astype(np.int64)])
    t1 = np.concatenate([t1o[:k1n], M[:, 0].astype(np.int64)])
    o1 = np.concatenate([z["o1"][:k1n], M[:, 1]]); h1 = np.concatenate([z["h1"][:k1n], M[:, 2]])
    l1 = np.concatenate([z["l1"][:k1n], M[:, 3]]); c1 = np.concatenate([z["c1"][:k1n], M[:, 4]])
    sp1 = np.concatenate([z["sp1"][:k1n], M[:, 5]])
    assert np.all(np.diff(t15) > 0) and np.all(np.diff(t1) > 0), "times not increasing"
    k1, first, m2c, roll = sim._timeline(t15, t1)
    atr, adx = sim._atr_adx(o15, h15, l15, c15)
    safe = int(np.searchsorted(t1o, cut - 86400))                 # m2c / roll look ahead within a day: compare up to a day before the cut
    for nm, new, old in (("k1", k1, z["k1"]), ("first1", first, z["first1"]), ("m2c", m2c, z["m2c"]), ("roll", roll, z["roll"])):
        assert np.array_equal(new[:safe], old[:safe]), f"{nm} changed before the cut"
    assert np.allclose(atr[:k15], z["atr"][:k15]) and np.allclose(adx[:k15], z["adx"][:k15]), "ATR / ADX changed before the cut"
    np.savez_compressed(SIMDATA / "m15.npz", t15=t15, hr15=((t15 // 3600) % 24).astype(np.int64), o15=o15, h15=h15, l15=l15, c15=c15,
                        ef=np.zeros(len(t15)), es=np.zeros(len(t15)), adx=adx, atr=atr, t1=t1, o1=o1, h1=h1, l1=l1, c1=c1, sp1=sp1, k1=k1,
                        first1=first, m2c=m2c, roll=roll, events=np.array([], dtype=object))
    rs = np.load(SIMDATA / "m15_realspread.npy")
    np.save(SIMDATA / "m15_realspread.npy", np.concatenate([rs[:k1n], M[:, 5]]))
    print(f"candles {len(t15o)} -> {len(t15)}, minutes {len(t1o)} -> {len(t1)}, last {datetime.utcfromtimestamp(int(t1[-1]))}")

    # 2. ticks after the last stored one (same reduction as build_m15_tick_points.py)
    handles = {n: open(SIMDATA / f"m15_tick_{n}.bin", "ab") for n in BINS}
    seconds = ticks = 0
    carry = None
    last_bid = last_ask = None
    hf_t, hf_hi, hf_lo = [], [], []                                # per tick: time, bid, for the high/low order of each new minute
    try:
        for chunk in pd.read_csv(ticks_csv, sep="\t", usecols=["<DATE>", "<TIME>", "<BID>", "<ASK>"], chunksize=250_000,
                                 dtype={"<DATE>": str, "<TIME>": str}):
            bid = pd.to_numeric(chunk["<BID>"], errors="coerce").ffill()
            ask = pd.to_numeric(chunk["<ASK>"], errors="coerce").ffill()
            if last_bid is not None:
                bid = bid.fillna(last_bid)
            if last_ask is not None:
                ask = ask.fillna(last_ask)
            if bid.notna().any():
                last_bid = float(bid.dropna().iloc[-1])
            if ask.notna().any():
                last_ask = float(ask.dropna().iloc[-1])
            times = pd.to_datetime(chunk["<DATE>"] + " " + chunk["<TIME>"], format="%Y.%m.%d %H:%M:%S.%f")
            ns = times.to_numpy(dtype="datetime64[ns]").astype(np.int64)
            sel = pd.DataFrame({"t": ns.astype(np.float64) / 1e9, "s": ns // 1_000_000_000, "ms": (ns % 1_000_000_000 // 1_000_000).astype(np.int32),
                                "b": bid.to_numpy(), "a": ask.to_numpy()})
            sel = sel.loc[(sel["t"] > last_tick + 1e-4) & sel["b"].notna() & sel["a"].notna()]
            if sel.empty:
                continue
            sel["t"].to_numpy(dtype=np.float64).tofile(handles["raw_t"])
            sel["b"].to_numpy(dtype=np.float64).tofile(handles["raw_bid"])
            sel["a"].to_numpy(dtype=np.float64).tofile(handles["raw_ask"])
            ticks += len(sel)
            hf_t.append(sel["t"].to_numpy()); hf_hi.append(sel["b"].to_numpy())
            cur = sel[["s", "ms", "b", "a"]]
            if carry is not None:
                cur = pd.concat((carry, cur), ignore_index=True)
            fin = cur["s"].iloc[-1]
            seconds += emit_seconds(cur.loc[cur["s"] < fin], handles)
            carry = cur.loc[cur["s"] == fin]
        if carry is not None:
            seconds += emit_seconds(carry, handles)
    finally:
        for h in handles.values():
            h.flush(); os.fsync(h.fileno()); h.close()

    # 3. the high/low order of each new minute from its ticks (1 high first, 0 low first, -1 no ticks), as m15_hford.npy
    hf = np.load(SIMDATA / "m15_hford.npy")
    new_hf = np.full(len(t1) - k1n, -1, dtype=np.int64)
    if hf_t:
        tt, bb = np.concatenate(hf_t), np.concatenate(hf_hi)
        mins = (tt // 60 * 60).astype(np.int64)
        tnew = t1[k1n:]
        idx = np.searchsorted(tnew, mins)
        ok = (idx < len(tnew)) & (tnew[np.minimum(idx, len(tnew) - 1)] == mins)
        df = pd.DataFrame({"m": idx[ok], "t": tt[ok], "b": bb[ok]})
        g = df.groupby("m")
        th = df.loc[df.groupby("m")["b"].idxmax(), ["m", "t"]].set_index("m")["t"]
        tl = df.loc[df.groupby("m")["b"].idxmin(), ["m", "t"]].set_index("m")["t"]
        m_ = th.index.to_numpy()
        new_hf[m_] = (th.to_numpy() <= tl.reindex(m_).to_numpy()).astype(np.int64)
        del g
    np.save(SIMDATA / "m15_hford.npy", np.concatenate([hf[:k1n], new_hf]))

    man = json.loads((SIMDATA / "m15_tick_points.json").read_text())
    man.update(seconds=int(man["seconds"]) + seconds, ticks=int(man["ticks"]) + ticks, end=datetime.utcfromtimestamp(int(t1[-1])).strftime("%Y.%m.%d"),
               minutes_end=int(t1[-1]), appended=man.get("appended", []) + [{"at": stamp, "ticks_csv": str(ticks_csv), "m1_csv": str(m1_csv),
                                                                              "m15_csv": str(m15_csv), "ticks": ticks, "seconds": seconds}])
    (SIMDATA / "m15_tick_points.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    for n in BINS:                                                 # the engine checks sizes exactly
        exp = {"bid4": 4 * man["seconds"] * 8, "ask4": 4 * man["seconds"] * 8, "time4": 4 * man["seconds"] * 8, "sec": man["seconds"] * 8}.get(n, man["ticks"] * 8)
        assert (SIMDATA / f"m15_tick_{n}.bin").stat().st_size == exp, f"{n} size"
    print(f"ticks +{ticks:,} ({seconds:,} seconds); new minutes with a known high/low order: {(new_hf >= 0).sum():,} of {len(new_hf):,}")
    print("done - restart Turtle TV (server.py)")
    return {"candles_before": int(len(t15o)), "candles": int(len(t15)), "minutes": int(len(t1)), "ticks": int(ticks), "backup": str(bk),
            "last": datetime.utcfromtimestamp(int(t1[-1])).strftime("%Y-%m-%d %H:%M")}


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--rollback":
        rollback(sys.argv[2])
    elif len(sys.argv) == 4:
        main(*sys.argv[1:])
    else:
        print(__doc__)
