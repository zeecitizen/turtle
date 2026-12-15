"""What separates C MaxPos3's big losers at ENTRY? Loss rate by feature bin, both halves. A filter pays only if the trades it removes lose
more than ~1 in 13 (avg loss $4,892 vs avg win $399); the base rate is 1 in 30. Screening only."""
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
t1 = D["t1"].astype(np.int64); c1 = D["c1"].astype(np.float64)
t15 = D["t15"].astype(np.int64); h15, l15, c15, o15 = (D[k].astype(np.float64) for k in ("h15", "l15", "c15", "o15"))
atr15 = D["atr"].astype(np.float64) if "atr" in D else None
adx15 = D["adx"].astype(np.float64) if "adx" in D else None
p = tr[:, 6]; side = tr[:, 0]; big = p < -1000; win = p > 0
u_in = bb_to_utc(tr[:, 1]); H2 = 1735689600.0; half = u_in >= H2
k15 = np.searchsorted(t15, tr[:, 1], side="right") - 2          # the last CLOSED 15-min candle before the entry
k15 = np.clip(k15, 100, len(t15) - 1)


def px(ts):
    k = np.searchsorted(t1, ts, side="right") - 1
    return c1[np.clip(k, 0, len(c1) - 1)]


feat = {}
for hrs in (1, 4, 24):
    feat[f"move {hrs}h before entry, with the trade (ATR)"] = side * (px(tr[:, 1]) - px(tr[:, 1] - hrs * 3600)) / atr15[k15]
feat["ADX(14) at entry"] = adx15[k15]
feat["ATR(14) / ATR 100 candles ago"] = atr15[k15] / atr15[k15 - 96]
feat["entry hour UTC"] = (u_in % 86400) // 3600
# stacking: other positions open at this entry, same side, and how far in loss they were
open_same, worst_open = np.zeros(len(tr)), np.zeros(len(tr))
for k in range(len(tr)):
    m = (tr[:, 1] < tr[k, 1]) & (tr[:, 4] > tr[k, 1]) & (side == side[k])
    open_same[k] = m.sum()
    if m.any():
        now = px(tr[k, 1])
        worst_open[k] = np.min(side[m] * (now - tr[m, 2]))
feat["same-side positions already open"] = open_same
feat["worst open same-side position's P&L at entry ($ per oz)"] = np.where(open_same > 0, worst_open, np.nan)


def table(name, x, bins):
    print(f"\n{name}")
    for a, b in zip(bins[:-1], bins[1:]):
        m = (x >= a) & (x < b)
        if m.sum() < 15:
            continue
        r = [100 * big[m & (half == h)].sum() / max(1, (m & (half == h)).sum()) for h in (False, True)]
        flag = "  <== above 7.7% in BOTH halves" if min(r) > 7.7 else ""
        print(f"  [{a:>7.2f}, {b:>7.2f})  trades {m.sum():4d}  big losses {big[m].sum():3d}  loss rate {100 * big[m].mean():5.1f}%  (2023-24 {r[0]:4.1f}%, 2025-26 {r[1]:4.1f}%)  net ${p[m].sum():>9,.0f}{flag}")


qs = lambda x: np.r_[np.unique(np.nanpercentile(x, [0, 10, 25, 50, 75, 90]))[:6], np.nanmax(x) + 1e-9]   # noqa: E731
for name, x in feat.items():
    if name.startswith("same-side"):
        table(name, x, np.array([0, 1, 2, 3, 9]))
    elif name.startswith("worst open"):
        table(name, x, np.array([-1e9, -10, -5, -2, 0, 1e9]))
    elif name == "entry hour UTC":
        continue
    else:
        table(name, x, qs(x))
# a narrow news window: FOMC / CPI / NFP only
ev = load_cal()
ts = np.array(sorted({e[0] for e in ev if any(e[2].startswith(k) for k in ("Fed Interest Rate Decision", "CPI m/m", "Nonfarm Payrolls"))}))
print("\nFOMC + CPI + NFP only, entry window (before, after) in minutes:")
for before, after in ((30, 30), (60, 30), (60, 60), (120, 60), (240, 60), (480, 60)):
    i = np.searchsorted(ts, u_in - after * 60)
    m = (i < len(ts)) & (ts[np.minimum(i, len(ts) - 1)] <= u_in + before * 60)
    print(f"  {before:3d} / {after:3d}: blocks {m.sum():3d} trades, big losses {big[m].sum():2d} ({100 * big[m].mean() if m.sum() else 0:.1f}%), net removed ${p[m].sum():,.0f} "
          f"(2023-24 ${p[m & ~half].sum():,.0f}, 2025-26 ${p[m & half].sum():,.0f})")
# per-day damage of stacking: worst days
days = (u_in // 86400).astype(int)
dp = {}
for d, v in zip(days, p):
    dp[d] = dp.get(d, 0) + v
w = sorted(dp.items(), key=lambda x: x[1])[:8]
import datetime as dt  # noqa: E402
print("\nworst days:", [(dt.datetime.utcfromtimestamp(d * 86400).strftime("%Y-%m-%d"), round(v)) for d, v in w])
