"""How do the C MaxPos3 losers differ from winners? holding time, hour (UTC), news proximity. Screening only (removing trades post hoc)."""
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from news_study import bb_to_utc, load_cal  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)
tr = pickle.load(open(OUT / "c_base_trades.pkl", "rb"))
p = tr[:, 6]
u_in, u_out = bb_to_utc(tr[:, 1]), bb_to_utc(tr[:, 4])
held = (u_out - u_in) / 60
win, loss = p > 0, p < -1000
print(f"held minutes: winners median {np.median(held[win]):.1f}, p90 {np.percentile(held[win], 90):.0f}, p99 {np.percentile(held[win], 99):.0f} | big losers median {np.median(held[loss]):.0f}, p10 {np.percentile(held[loss], 10):.0f}")
for m in (15, 30, 45, 60, 90, 120, 180, 240):
    w_after = (win & (held > m)).sum(); l_after = (loss & (held > m)).sum()
    print(f"  still open after {m:3d} min: winners {w_after:4d} ({100 * w_after / win.sum():.1f}%, ${p[win & (held > m)].sum():,.0f})  big losers {l_after:2d} of {loss.sum()}")
hr = ((u_in % 86400) // 3600).astype(int)
print("\nby entry hour UTC: trades / big losses / net")
for h in range(24):
    m = hr == h
    if m.sum():
        print(f"  {h:02d}h  {m.sum():4d}  {int((loss & m).sum()):2d}  {p[m].sum():>9,.0f}  loss rate {100 * (loss & m).sum() / m.sum():.1f}%")
dow = (((u_in // 86400) + 4) % 7).astype(int)
print("by weekday (0 Sun):", {d: (int((dow == d).sum()), int((loss & (dow == d)).sum()), round(float(p[dow == d].sum()))) for d in range(7)})

ev = load_cal()
T1 = ("Fed Interest Rate Decision", "FOMC Statement", "FOMC Press Conference", "FOMC Meeting Minutes", "CPI m/m", "Core CPI m/m", "CPI y/y",
      "Nonfarm Payrolls", "Unemployment Rate", "PPI m/m", "Core PCE Price Index m/m", "GDP q/q", "Retail Sales m/m", "Fed Chair")
tier = {"T1": [e[0] for e in ev if e[1] >= 2 and any(e[2].startswith(k) for k in T1)], "high": [e[0] for e in ev if e[1] == 3]}
for name, ts in tier.items():
    ts = np.array(sorted(set(ts)))
    print(f"\n== news set {name}: {len(ts)} event times")
    for before in (30, 60, 120, 240, 480):
        for after in (30, 60, 120):
            # an entry is blocked if some event e has  e - before <= entry <= e + after
            i = np.searchsorted(ts, u_in - after * 60)
            blocked = (i < len(ts)) & (ts[np.minimum(i, len(ts) - 1)] <= u_in + before * 60)
            print(f"  block {before:3d} min before .. {after:3d} after: blocks {blocked.sum():4d} trades ({100 * blocked.mean():.1f}%) - wins {int((win & blocked).sum())}, "
                  f"big losses {int((loss & blocked).sum())} | net removed ${p[blocked].sum():>9,.0f} -> net ${p[~blocked].sum():,.0f}  WR {100 * (p[~blocked] > 0).mean():.2f}%")
    # trades OPEN across an event (entered before it, closed after it)
    j = np.searchsorted(ts, u_in)
    nxt = ts[np.minimum(j, len(ts) - 1)]
    across = (j < len(ts)) & (nxt < u_out)
    print(f"  open across an event: {across.sum()} trades - wins {int((win & across).sum())} big losses {int((loss & across).sum())}, their net ${p[across].sum():,.0f}")
