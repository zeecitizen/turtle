"""C MaxPos3 on the 4-year m15 tester: exit variants (the EA's own InpX* / InpMaxBars inputs). Hypothesis only - MT5 promotes."""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from news_study import bb_to_utc, run  # noqa: E402

H2 = 1735689600.0          # 2025-01-01 UTC: halves 2023-24 / 2025-26


def stats(tr):
    p = tr[:, 6]
    o = np.argsort(tr[:, 4])
    eq = np.cumsum(p[o])
    dd = float(np.max(np.maximum.accumulate(np.r_[0, eq])[1:] - eq)) if len(p) else 0.0
    u = bb_to_utc(tr[:, 1])
    h1, h2 = p[u < H2], p[u >= H2]
    gl = -p[p < 0].sum()
    return {"n": len(p), "wr": round(100 * (p > 0).mean(), 2), "net": round(p.sum()), "pf": round(p[p > 0].sum() / gl, 2) if gl else 99, "dd": round(dd),
            "worst": round(p.min()), "big": int((p < -1000).sum()), "h1": round(h1.sum()), "h2": round(h2.sum()), "h1_wr": round(100 * (h1 > 0).mean(), 2),
            "h2_wr": round(100 * (h2 > 0).mean(), 2)}


VARIANTS = [("base", {})]
VARIANTS += [(f"close after {n} candles", {"InpXMaxBars": str(n)}) for n in (2, 3, 4, 6, 8, 12, 16)]
VARIANTS += [(f"no progress {n} candles (<{r}R)", {"InpXStaleBars": str(n), "InpXStaleR": str(r)}) for n in (2, 4, 8) for r in (0.05, 0.2)]
VARIANTS += [(f"stop to entry{r:+}R after {n} candles", {"InpXDecayBars": str(n), "InpXDecayR": str(r)}) for n in (2, 4, 8, 16) for r in (-0.5, -0.25, 0.0)]
VARIANTS += [(f"stop capped at ${c}", {"InpXLossCap": str(c)}) for c in (6, 10, 15, 20)]

if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    res = {}
    for name, sets in VARIANTS:
        if only and only not in name:
            continue
        t0 = time.time()
        tr = run(sets)
        s = stats(tr)
        res[name] = {"sets": sets, **s}
        print(f"{name:34s} n {s['n']:4d} WR {s['wr']:6.2f}% net {s['net']:>9,} PF {s['pf']:5.2f} DD {s['dd']:>7,} worst {s['worst']:>7,} big {s['big']:3d} | "
              f"2023-24 {s['h1']:>8,} ({s['h1_wr']}%) 2025-26 {s['h2']:>8,} ({s['h2_wr']}%)  [{time.time() - t0:.0f}s]", flush=True)
    out = Path(__file__).resolve().parent / "out" / f"exit_grid{('_' + only.replace(' ', '_')) if only else ''}.json"
    out.write_text(json.dumps(res, indent=1))
