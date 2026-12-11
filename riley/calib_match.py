"""Find the session whose ET minute bars match digitized candle bodies (chart minutes + shift = ET minutes)."""
import sys
from datetime import datetime, date
import numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import rc_backtest as rc

_cache = {}
def bars(inst):
    if inst not in _cache:
        bid, _ = rc.load(inst)
        et = [datetime.fromtimestamp(int(t), rc.NY) for t in bid.t]
        days = np.array([d.date() for d in et]); mins = np.array([d.hour * 60 + d.minute for d in et])
        _cache[inst] = (bid, days, mins)
    return _cache[inst]

def match(inst, candles, shift, d0, d1, top=5):
    bid, days, mins = bars(inst)
    res = []
    for day in sorted(set(d for d in days if d0 <= d <= d1)):
        idx = np.nonzero(days == day)[0]
        mm = dict(zip(mins[idx], idx))
        for s in (shift - 1, shift, shift + 1):
            diffs = []
            for m, (hi, lo) in candles.items():
                j = mm.get(m + s)
                if j is None: continue
                diffs += [hi - max(bid.o[j], bid.c[j]), lo - min(bid.o[j], bid.c[j])]
            if len(diffs) < 0.7 * 2 * len(candles): continue
            d = np.array(diffs); off = np.median(d)
            res.append((float(np.mean(np.abs(d - off))), day, s - shift, round(float(off), 1), len(d) // 2))
    res.sort(key=lambda r: r[0])
    return res[:top]

def match_per(inst, candles, shifts, d0, d1, per=5, top=5):
    """candles keyed by chart bar-start minute; data aggregated to `per` minutes; tries every shift (minutes)."""
    bid, _ = rc.load(inst)
    s = rc.aggregate(bid, per * 60)
    et = [datetime.fromtimestamp(int(t), rc.NY) for t in s.t]
    days = np.array([d.date() for d in et]); mins = np.array([d.hour * 60 + d.minute for d in et])
    res = []
    for day in sorted(set(d for d in days if d0 <= d <= d1)):
        idx = np.nonzero(days == day)[0]
        mm = dict(zip(mins[idx], idx))
        for sh in shifts:
            diffs = []
            for m, (hi, lo) in candles.items():
                j = mm.get(m + sh)
                if j is None: continue
                diffs += [hi - max(s.o[j], s.c[j]), lo - min(s.o[j], s.c[j])]
            if len(diffs) < 0.7 * 2 * len(candles): continue
            d = np.array(diffs); off = np.median(d)
            res.append((float(np.mean(np.abs(d - off))), day, sh, round(float(off), 1), len(d) // 2))
    res.sort(key=lambda r: r[0])
    return res[:top]
