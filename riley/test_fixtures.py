"""The spec's worked examples A (short) and B (long, the mirror image), pages 22-23, as deterministic tests.
py riley/test_fixtures.py  ->  prints PASS or fails with the first wrong value."""
from collections import Counter
from dataclasses import replace
from datetime import date, datetime

import numpy as np

import rc_backtest as rc

DAY = date(2026, 1, 12)                                   # QA-01: 09:30 New York = 14:30 UTC
T930 = int(datetime(2026, 1, 12, 9, 30, tzinfo=rc.NY).timestamp())
assert T930 == int(datetime(2026, 1, 12, 14, 30, tzinfo=rc.timezone.utc).timestamp())
FIX = dict(ts=0.25, pv=5.0)                               # fixture A: 0.25 tick, $1.25 per tick, $2 round trip


def bars(rows, mirror=False):
    """rows: {minute after 09:30: (O, H, L, C)}; every other minute 09:00-11:40 is a flat filler at the previous close."""
    t0 = T930 - 30 * 60
    t, o, h, l, c = [], [], [], [], []
    last = 100.0
    for m in range(-30, 131):
        if m in rows:
            O, H, L, C = rows[m]
        else:
            O = H = L = C = last
        if mirror:
            O, H, L, C = 210 - O, 210 - L, 210 - H, 210 - C
        t.append(T930 + m * 60); o.append(O); h.append(H); l.append(L); c.append(C)
        last = rows[m][3] if m in rows else last
    s = rc.Series(np.array(t, dtype=np.int64), np.array(o), np.array(h), np.array(l), np.array(c))
    s.atr = rc.wilder_atr(s.h, s.l, s.c)
    return s


# M1 bars by START minute after 09:30 (the spec lists close times: "09:46" = the bar 09:45-09:46)
ROWS = {15: (110.50, 110.75, 108.50, 109.00),             # closes 09:46: breaks below the 109.50 reference
        16: (109.00, 110.00, 108.75, 109.75),             # closes 09:47: one bullish pullback bar, freezes B = 108.50
        17: (109.75, 110.00, 108.75, 109.00),             # closes 09:48: the confirmation candle
        18: (109.00, 109.10, 108.30, 108.40),             # 09:48-09:49: the sell stop at 108.50 fills
        19: (108.40, 108.40, 104.00, 104.20)}             # 09:49-09:50: the 2R target 104.50 is reached


def run(mirror):
    q = 1 if mirror and False else (-1 if not mirror else 1)
    f = (lambda p: 210 - p) if mirror else (lambda p: p)
    bid = bars(ROWS, mirror)
    zone = rc.Zone(q, *(sorted((f(110.0), f(111.0)))), touches=2, fast=1, latest=0)
    cand = {"side": q, "zone": zone, "touch_j": 0, "X": f(111.25), "ref": f(109.50), "ttl": T930 + 30 * 60,
            "origin": f(100.0), "touch_t": T930 + 13 * 60}
    j = int(np.searchsorted(bid.t, T930 + 15 * 60))
    cfg = replace(rc.Cfg(), entry_slip=0, exit_slip=0, spread_ticks=1, fee_rt=2.0)
    fn = Counter()
    m5, m15 = rc.aggregate(bid, 300), rc.aggregate(bid, 900)
    tr = rc.run_day(DAY, bid, bid, m5, m15, cfg, "FIX", fn, inject={"zones": [zone], "A": 2.0, "cand": cand, "j": j, **FIX})
    return tr, fn, f


def check(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f"{name}: got {got}, want {want}"


for mirror in (False, True):
    tr, fn, f = run(mirror)
    side = "B (long)" if mirror else "A (short)"
    assert tr is not None, f"{side}: no trade, funnel {dict(fn)}"
    check(f"{side} P", tr.P, f(110.00))
    check(f"{side} depth", round(tr.depth, 4), 0.5455)
    check(f"{side} E", tr.E, f(108.50))
    check(f"{side} S", tr.S, f(110.50))
    check(f"{side} T", tr.T, f(100.00))
    check(f"{side} room", tr.room_r, 4.25)
    check(f"{side} signal close 09:48", tr.signal_t, T930 + 18 * 60)
    check(f"{side} contracts", tr.contracts, 1)
    check(f"{side} exit at the 2R target", tr.exit, f(104.50))
    assert tr.reason == "TP_LIMIT", tr.reason
    check(f"{side} gross $", tr.pts * 5.0, 20.0)
    check(f"{side} net $", tr.usd, 18.0)
    check(f"{side} net R", round(tr.net_r, 6), 1.8)
    print(f"{side}: P {tr.P} depth {tr.depth:.4f} E {tr.E} S {tr.S} T {tr.T} room {tr.room_r}R TP {tr.exit} net ${tr.usd} = {tr.net_r:.2f}R  ok")

# risk: loss for one contract 14.50 -> a $14.49 budget sizes zero, $14.50 sizes one (QA-11)
for budget, want in ((14.49, "over_risk_budget"), (14.50, None)):
    bid = bars(ROWS)
    zone = rc.Zone(-1, 110.0, 111.0, 2, 1, 0)
    cand = {"side": -1, "zone": zone, "touch_j": 0, "X": 111.25, "ref": 109.50, "ttl": T930 + 30 * 60, "origin": 100.0, "touch_t": T930 + 13 * 60}
    cfg = replace(rc.Cfg(), cash_risk=budget, fee_rt=2.0)
    fn = Counter()
    tr = rc.run_day(DAY, bid, bid, rc.aggregate(bid, 300), rc.aggregate(bid, 900), cfg, "FIX", fn,
                    inject={"zones": [zone], "A": 2.0, "cand": cand, "j": int(np.searchsorted(bid.t, T930 + 15 * 60)), **FIX})
    assert (fn["over_risk_budget"] == 1) == (want == "over_risk_budget"), (budget, dict(fn))
print("risk budget 14.49 -> skipped, 14.50 -> one contract  ok")
print("PASS")
