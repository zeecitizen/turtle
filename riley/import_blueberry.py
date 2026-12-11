r"""Blueberry MT5 1-minute index bars (mt5/RileyIndexExport.mq5 -> Common\Files\riley_<SYM>_M1.csv) -> riley/data/<SYM>_BID_m1.npz (UTC).
Blueberry's server clock = New York + 7 h all year (its 16:30 volume jump is the 09:30 New York open in January and in July)."""
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

COMMON = Path(r"C:\Users\zeesh\AppData\Roaming\MetaQuotes\Terminal\Common\Files")
OUT = Path(__file__).resolve().parent / "data"

for sym in ("NAS100", "SP500"):
    d = pd.read_csv(COMMON / f"riley_{sym}_M1.csv")
    ny = pd.to_datetime(d.time, unit="s") - timedelta(hours=7)
    utc = ny.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
    ok = utc.notna().to_numpy()
    t = ((utc[ok] - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(seconds=1)).to_numpy().astype(np.int64)
    OUT.mkdir(exist_ok=True)
    np.savez(OUT / f"{sym}_BID_m1.npz", t=t, o=d.open.to_numpy()[ok], h=d.high.to_numpy()[ok], l=d.low.to_numpy()[ok], c=d.close.to_numpy()[ok],
             v=d.tickvol.to_numpy()[ok])
    print(sym, ok.sum(), "minutes", pd.Timestamp(t[0], unit="s"), "..", pd.Timestamp(t[-1], unit="s"), "UTC; dropped", (~ok).sum(), "DST-ambiguous")
