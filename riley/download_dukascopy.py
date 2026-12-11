"""Download Dukascopy 1-minute BID and ASK candles for the Nasdaq-100 and S&P 500 index CFDs (one file per day per side).
Saved as riley/data/<SYM>_<side>_m1.npz with UTC epoch seconds and OHLC (prices /1000). Not exchange futures data: no real volume."""
import lzma, struct, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent / "data"
RAW = OUT / "raw"


def fetch(sym, side, d):
    f = RAW / sym / side / f"{d:%Y%m%d}.bin"
    if f.exists():
        return f
    url = f"https://datafeed.dukascopy.com/datafeed/{sym}/{d.year}/{d.month - 1:02d}/{d.day:02d}/{side}_candles_min_1.bi5"
    for k in range(6):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()
            raw = lzma.decompress(b) if b else b""
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(raw)
            return f
        except Exception as e:                      # noqa: BLE001
            if "404" in str(e):
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(b"")
                return f
            time.sleep(2 ** k)
    print("FAILED", sym, side, d, flush=True)
    return None


def build(sym, side, days):
    ts, o, h, l, c = [], [], [], [], []
    for d in days:
        f = RAW / sym / side / f"{d:%Y%m%d}.bin"
        if not f.exists():
            continue
        raw = f.read_bytes()
        base = int(time.mktime(d.timetuple())) - time.timezone if False else int((d - date(1970, 1, 1)).days) * 86400
        for i in range(len(raw) // 24):
            t, op, cl, lo, hi, vol = struct.unpack(">5if", raw[i * 24:(i + 1) * 24])
            if vol <= 0:                            # Dukascopy pads closed minutes with flat zero-volume candles
                continue
            ts.append(base + t); o.append(op / 1000); c.append(cl / 1000); l.append(lo / 1000); h.append(hi / 1000)
    np.savez(OUT / f"{sym}_{side}_m1.npz", t=np.array(ts, dtype=np.int64), o=np.array(o), h=np.array(h), l=np.array(l), c=np.array(c))
    print(sym, side, len(ts), "minutes", flush=True)


if __name__ == "__main__":
    start = date.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else "2022-01-01")
    end = date.today() - timedelta(days=1)
    days = [start + timedelta(i) for i in range((end - start).days + 1)]
    days = [d for d in days if d.weekday() != 5]   # no Saturday sessions
    days_new_first = days[::-1]                     # the server is slow (10-20 s a file, 503 when pushed): newest first, gently
    for sym, side in (("USATECHIDXUSD", "BID"), ("USA500IDXUSD", "BID"), ("USATECHIDXUSD", "ASK"), ("USA500IDXUSD", "ASK")):
        if True:
            with ThreadPoolExecutor(3) as ex:
                for n, _ in enumerate(ex.map(lambda d: fetch(sym, side, d), days_new_first)):
                    if n % 250 == 0:
                        print(sym, side, n, "/", len(days), flush=True)
            build(sym, side, days)
