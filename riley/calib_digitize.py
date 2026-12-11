"""Digitize 1-min candles from a chart screenshot by colour (used to locate Riley Coleman's showcased trades; frames are NOT kept in the repo)."""
import numpy as np
from PIL import Image

def masks(a, scheme):
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    if scheme == "rg":    # NinjaTrader red/green
        up = (g > 140) & (r < 120) & (b < 120)
        dn = (r > 170) & (g < 90) & (b < 90)
    else:                 # cyan / white candles
        up = (r > 200) & (g > 200) & (b > 200)
        dn = (b > 180) & (g > 150) & (r < 90)
    return up | dn

def digitize(path, ycal, xcal, box, scheme="rg", exclude=()):
    """ycal ((y1,p1),(y2,p2)), xcal ((x1,min1),(x2,min2)) minutes since midnight chart-time; box (x0,y0,x1,y1)."""
    a = np.asarray(Image.open(path).convert("RGB"))
    m = masks(a, scheme)
    x0, y0, x1, y1 = box
    keep = np.zeros_like(m); keep[y0:y1, x0:x1] = True
    for ex in exclude:
        keep[ex[1]:ex[3], ex[0]:ex[2]] = False
    m &= keep
    (ya, pa), (yb, pb) = ycal
    (xa, ma), (xb, mb) = xcal
    ppm = (xb - xa) / (mb - ma)
    out = {}
    for x in range(x0, x1):
        ys = np.nonzero(m[:, x])[0]
        if len(ys) < 2: continue
        minute = int(round(ma + (x - xa) / ppm))
        hi = pa + (ys.min() - ya) * (pb - pa) / (yb - ya)
        lo = pa + (ys.max() - ya) * (pb - pa) / (yb - ya)
        h, l = out.get(minute, (-1e18, 1e18))
        out[minute] = (max(h, hi), min(l, lo))
    return out

def bucket(c, per):
    """merge per-minute columns into bars of `per` minutes (chart minute floored to the bar start)."""
    out = {}
    for m, (h, l) in c.items():
        k = m - m % per
        H, L = out.get(k, (-1e18, 1e18))
        out[k] = (max(H, h), min(L, l))
    return out
