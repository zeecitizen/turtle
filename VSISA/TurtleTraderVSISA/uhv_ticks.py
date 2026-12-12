"""uhv_ticks.py - Turtle Trader VSISA: the Blueberry XAUUSD tick stream the engine fills on (built by build_xauusd.py).

Arrays: t (UTC seconds, float64), bid, ask (float32, prices x 1e-3: $0.01 = 1e-5). They are memory-mapped from
simdata/uhv_ticks_{t,bid,ask}.npy, so a year of gold ticks (over 100 million) is read from disk only where a trade looks.
(Turtle TV UHV keeps the EUR/USD stream in one uhv_ticks_all.npz loaded into memory; that is too big for gold.)"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SD = HERE / "simdata"
OUT = SD / "uhv_ticks_t.npy"
TICKS = OUT                                                     # detlab lists it among the data files behind its cache key


def build():
    raise SystemExit("no tick data yet: run  py VSISA/TurtleTraderVSISA/build_xauusd.py  (with the 8776 server stopped)")


def load():
    if not OUT.exists():
        build()
    return {k: np.load(SD / f"uhv_ticks_{k}.npy", mmap_mode="r") for k in ("t", "bid", "ask")}


if __name__ == "__main__":
    z = load()
    print("ticks:", len(z["t"]))
