"""Saad C MaxPos3 (the AWS EA) on Turtle TV's 4-year m15 data, every trade against MT5's economic calendar. Python = hypothesis only."""
import csv
import datetime as dt
import json
import os
import pickle
import sys
from pathlib import Path

import numpy as np

SV = Path(r"C:\Users\zeesh\turtle\monitor\saad_view")
os.chdir(SV)
sys.path.insert(0, str(SV)); sys.path.insert(0, r"C:\Users\zeesh\turtle\monitor\strategy_lab")
os.environ.setdefault("NUMBA_CPU_NAME", "generic")
OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)
CAL = Path(r"C:\Users\zeesh\AppData\Roaming\MetaQuotes\Terminal\Common\Files\news_calendar.csv")


def ny_dst_windows_utc(y0=2022, y1=2028):
    w = []
    for y in range(y0, y1 + 1):
        mar = dt.date(y, 3, 1); s = mar + dt.timedelta(days=(6 - mar.weekday()) % 7 + 7)
        nov = dt.date(y, 11, 1); e = nov + dt.timedelta(days=(6 - nov.weekday()) % 7)
        w.append((dt.datetime(s.year, s.month, s.day, 7, tzinfo=dt.timezone.utc).timestamp(), dt.datetime(e.year, e.month, e.day, 6, tzinfo=dt.timezone.utc).timestamp()))
    return w


W = ny_dst_windows_utc()


def bb_to_utc(t):
    """Blueberry server clock (New York + 7 h) -> UTC: -3 h in New York summer time, -2 h otherwise"""
    t = np.asarray(t, dtype=np.float64)
    u = t - 7200.0
    for a, b in W:
        m = (t - 10800.0 >= a) & (t - 10800.0 < b)
        u[m] = t[m] - 10800.0
    return u


def load_cal():
    ev = []
    for r in csv.DictReader(open(CAL, encoding="latin-1")):
        if r["time_mode"] != "0":
            continue
        t = dt.datetime.strptime(r["server_time"], "%Y.%m.%d %H:%M").replace(tzinfo=dt.timezone.utc).timestamp() - int(r["server_offset_s"])
        ev.append((t, int(r["importance"]), r["name"]))
    ev.sort()
    return ev


def run(sets=None, tag="base", ds="m15"):
    import sim
    ins = json.load(open(SV / "settings" / "C_maxpos3_export.json", encoding="utf-8"))["ea_inputs"]
    ins = {**ins, **(sets or {})}
    tr, su, st = sim.simulate(ins, ds=ds)
    tr = tr[tr[:, 10] == 0]
    return tr


if __name__ == "__main__":
    tr = run()
    pickle.dump(tr, open(OUT / "c_base_trades.pkl", "wb"))
    u_in, u_out = bb_to_utc(tr[:, 1]), bb_to_utc(tr[:, 4])
    p = tr[:, 6]
    print(f"trades {len(tr)} wins {(p > 0).sum()} losses {(p <= 0).sum()} WR {100 * (p > 0).mean():.2f}% net ${p.sum():,.0f} avg win ${p[p > 0].mean():.0f} avg loss ${p[p <= 0].mean():.0f}")
    big = np.where(p < -1000)[0]
    print("losses below -$1000:", len(big), " total", round(p[big].sum()))
    ev = load_cal()
    print("calendar events (timed):", len(ev))
    et = np.array([e[0] for e in ev])
    for k in big[np.argsort(u_in[big])]:
        a, b = u_in[k], u_out[k]
        nxt = int(np.searchsorted(et, a))
        within = [e for e in ev[max(0, nxt - 40):nxt + 60] if a - 3600 <= e[0] <= b + 600 and e[1] == 3]
        nh = next((e for e in ev[nxt:nxt + 200] if e[1] == 3), None)
        f = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc).strftime("%Y-%m-%d %a %H:%M")   # noqa: E731
        print(f"{f(a)} -> {f(b)[11:]} UTC  {'BUY ' if tr[k, 0] > 0 else 'SELL'} ${p[k]:,.0f} held {(b - a) / 60:.0f} min | next high-impact in {(nh[0] - a) / 3600:.1f} h ({nh[2][:28]})"
              + (f" | high-impact while open: {', '.join(sorted({e[2][:22] for e in within}))[:120]}" if within else ""))
