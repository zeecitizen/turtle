"""Download gold futures (GC) trade ticks from London Strategic Edge into data/gold_futures_ticks/.

Zee 2026-11-28: "yes pull the last 4 years". The free plan allows 2,500,000 rows an export and 12,500,000 rows a
day, so this walks backwards from the newest missing trade date in windows sized by /v3/estimate, and stops when
the day's rows are used. Run it again the next day (UTC): it resumes from manifest.json.

    py monitor/TurtleTVUHV/lse_gold_ticks.py            # continue the download
    py monitor/TurtleTVUHV/lse_gold_ticks.py --status   # what is on disk, what is left

The key is read from monitor/.lse_api_key (private, git-ignored) and sent only to download.londonstrategicedge.com.
"""
import datetime as dt
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "gold_futures_ticks"
MANIFEST = OUT / "manifest.json"
BASE = "https://download.londonstrategicedge.com"
START = dt.date(2022, 11, 28)            # four years back from 28 Nov 2026
MAX_ROWS = 2_400_000                     # under the plan's 2,500,000 rows an export
SEL = {"market": "futures", "symbol": "GOLD", "timeframe": "tick", "format": "parquet"}


def key():
    return (ROOT / "monitor" / ".lse_api_key").read_text().strip()


def call(path, params=None, stream_to=None):
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"X-API-Key": key()})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            if stream_to is None:
                return r.status, dict(r.headers), json.loads(r.read().decode("utf-8"))
            h = hashlib.sha256()
            with open(stream_to, "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
                    h.update(b)
            return r.status, dict(r.headers), h.hexdigest()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            body = json.loads(body)
        except ValueError:
            pass
        return e.code, dict(e.headers), body


def load():
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text())
    return {"files": []}


def save(m):
    m["files"].sort(key=lambda f: f["from"])
    MANIFEST.write_text(json.dumps(m, indent=1))


def estimate(a, b):
    st, _, body = call("/v3/estimate", dict(SEL, **{"from": a.isoformat(), "to": b.isoformat()}))
    if st == 404:
        return 0                          # no session in the window
    if st != 200:
        raise RuntimeError(f"estimate {a}..{b}: {st} {body}")
    return int(body["rows"])


def status(m):
    rows = sum(f["rows"] for f in m["files"])
    print(f"{len(m['files'])} files, {rows:,} rows in {OUT}")
    if m["files"]:
        print("covered:", m["files"][0]["from"], "->", m["files"][-1]["to"], "| target start", START)
    st, _, u = call("/v3/usage")
    if st == 200:
        r = u["rows"]
        print(f"today's rows: {r['used_today']:,} of {r['per_day']:,} used, resets in {r['resets_in_seconds'] // 3600} h "
              f"{r['resets_in_seconds'] % 3600 // 60} min | week: {u['weekly']['used_bytes'] / 2**30:.2f} of "
              f"{u['weekly']['allowance_bytes'] / 2**30:.1f} GiB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = load()
    if "--status" in sys.argv:
        return status(m)
    while True:
        end = (dt.date.fromisoformat(m["files"][0]["from"]) - dt.timedelta(days=1)) if m["files"] else dt.date.today()
        if end < START:
            print("done: everything back to", START, "is on disk")
            return status(m)
        days = 35
        while True:                       # largest window ending at `end` that fits one export
            a = max(START, end - dt.timedelta(days=days - 1))
            rows = estimate(a, end)
            if rows <= MAX_ROWS or days == 1:
                break
            days = max(1, int(days * MAX_ROWS / rows * 0.95))
        if rows == 0:                     # nothing traded in the window: record it and move on
            m["files"].append({"from": a.isoformat(), "to": end.isoformat(), "rows": 0, "file": None})
            save(m)
            continue
        name = f"GOLD_futures_tick_{a}_{end}.parquet"
        tmp = OUT / (name + ".part")
        st, hd, body = call("/v3/export", dict(SEL, **{"from": a.isoformat(), "to": end.isoformat()}), stream_to=tmp)
        if st == 429:
            tmp.unlink(missing_ok=True)
            print("stopped by the plan:", body if not isinstance(body, dict) else body.get("message") or body)
            return status(m)
        if st in (502, 503):
            tmp.unlink(missing_ok=True)
            time.sleep(35)
            continue
        if st != 200:
            tmp.unlink(missing_ok=True)
            raise RuntimeError(f"export {a}..{end}: {st} {body}")
        hd = {k.lower(): v for k, v in hd.items()}
        want = hd.get("x-checksum-sha256")
        if want and want != body:
            tmp.unlink(missing_ok=True)
            raise RuntimeError(f"checksum mismatch for {name}")
        tmp.replace(OUT / name)
        got = int(hd.get("x-export-rows", rows))
        m["files"].append({"from": a.isoformat(), "to": end.isoformat(), "rows": got, "file": name,
                           "sha256": body, "bytes": (OUT / name).stat().st_size})
        save(m)
        print(f"{name}  {got:,} rows  {(OUT / name).stat().st_size / 2**20:.1f} MB")
        time.sleep(2)


if __name__ == "__main__":
    main()
