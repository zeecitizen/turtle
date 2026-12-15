"""Screening: close C MaxPos3's open trades X minutes before a news release (at that minute's bid/ask) instead of holding through it.
Prices from the tester's own 1-minute Blueberry data (m15.npz, server time). Hypothesis only."""
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from news_study import bb_to_utc, load_cal  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)
tr = pickle.load(open(OUT / "c_base_trades.pkl", "rb"))
D = np.load(r"C:\Users\zeesh\turtle\monitor\saad_view\simdata\m15.npz")
t1 = D["t1"].astype(np.int64)
c1 = D["c1"].astype(np.float64)
t1u = bb_to_utc(t1)
LOTS_OZ = 200.0                      # 2 lots x 100 oz
SPREAD = 0.25                        # $ assumed half-spread cost on the forced close (Blueberry ~ $0.18-0.30 spread)
p = tr[:, 6]
u_in, u_out = bb_to_utc(tr[:, 1]), bb_to_utc(tr[:, 4])
H2 = 1735689600.0
ev = load_cal()
T1 = ("Fed Interest Rate Decision", "FOMC Statement", "FOMC Press Conference", "FOMC Meeting Minutes", "CPI m/m", "Core CPI m/m", "CPI y/y",
      "Nonfarm Payrolls", "Unemployment Rate", "PPI m/m", "Core PCE Price Index m/m", "GDP q/q", "Retail Sales m/m", "Fed Chair")
sets = {"T1 (FOMC CPI NFP PPI PCE GDP retail, Fed chair)": sorted({e[0] for e in ev if e[1] >= 2 and any(e[2].startswith(k) for k in T1)}),
        "every high-impact (MT5 importance 3)": sorted({e[0] for e in ev if e[1] == 3}),
        "FOMC + CPI + NFP only": sorted({e[0] for e in ev if any(e[2].startswith(k) for k in ("Fed Interest Rate Decision", "CPI m/m", "Nonfarm Payrolls"))})}


def price_at(tu):
    """the last 1-minute close at or before UTC time tu"""
    k = int(np.searchsorted(t1u, tu, side="right")) - 1
    return c1[max(k, 0)]


for name, ts in sets.items():
    ts = np.array(ts, dtype=np.float64)
    print(f"\n== {name}: {len(ts)} release times")
    for x in (2, 5, 15, 30, 60):
        newp = p.copy()
        hit = 0
        for k in range(len(tr)):
            j = int(np.searchsorted(ts, u_in[k] + x * 60))          # first release at least x min after the entry
            if j >= len(ts):
                continue
            cut = ts[j] - x * 60
            if cut < u_out[k]:                                         # still open at the cut: close at market
                px = price_at(cut)
                newp[k] = tr[k, 0] * (px - tr[k, 2]) * LOTS_OZ - SPREAD * LOTS_OZ
                hit += 1
        d = newp - p
        h1 = d[u_in < H2].sum(); h2 = d[u_in >= H2].sum()
        print(f"  close {x:2d} min before: {hit:3d} trades closed early | net {newp.sum():>9,.0f} ({d.sum():+,.0f}; 2023-24 {h1:+,.0f}, 2025-26 {h2:+,.0f}) "
              f"WR {100 * (newp > 0).mean():.2f}% worst {newp.min():,.0f} big losses {(newp < -1000).sum()}")
