"""Screening Zee's pasted "breakeven-exit mode": a trade still open after N minutes gives up its $2 target and closes at entry + $X on the
next bounce (the stop stays). Slow losers that bounce are saved (-$5,200 -> +$X); slow winners are cut to +$X. Break-even ~1 saved loser per
13 cut winners. Prices: the tester's own Blueberry 1-minute bid bars (m15.npz); a SELL's bounce needs the ask, so the bid must reach
entry - X - spread. Hypothesis only - MT5 promotes."""
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from news_study import OUT, bb_to_utc  # noqa: E402

SPREAD = 0.25
OZ = 200.0
tr = pickle.load(open(OUT / "c_base_trades.pkl", "rb"))
D = np.load(r"C:\Users\zeesh\turtle\monitor\saad_view\simdata\m15.npz")
t1 = D["t1"].astype(np.int64); h1 = D["h1"].astype(np.float64); l1 = D["l1"].astype(np.float64)
p = tr[:, 6]; side = tr[:, 0]; fill = tr[:, 2]; ti = tr[:, 1]; to = tr[:, 4]
H2 = 1735689600.0
half = bb_to_utc(ti) >= H2
for mins in (30, 45, 60, 90, 120):
    for x in (0.10, 0.50, 1.00):
        newp = p.copy(); saved = cut = 0
        for k in range(len(tr)):
            a = ti[k] + mins * 60
            if to[k] <= a:
                continue                                         # closed before the switch: untouched
            i0, i1 = int(np.searchsorted(t1, a)), int(np.searchsorted(t1, to[k]))
            if i1 <= i0:
                continue
            if side[k] > 0:
                hit = np.nonzero(h1[i0:i1] >= fill[k] + x)[0]
            else:
                hit = np.nonzero(l1[i0:i1] <= fill[k] - x - SPREAD)[0]
            if len(hit):                                         # bounced to +x before the real exit (the stop or the $2 target)
                newp[k] = x * OZ
                if p[k] < 0:
                    saved += 1
                else:
                    cut += 1
        d = newp - p
        print(f"after {mins:3d} min, exit at entry +${x:.2f}: saves {saved:2d} losers, cuts {cut:4d} winners | net {newp.sum():>9,.0f} ({d.sum():+,.0f}; "
              f"2023-24 {d[~half].sum():+,.0f}, 2025-26 {d[half].sum():+,.0f}) big losses {(newp < -1000).sum()}")
