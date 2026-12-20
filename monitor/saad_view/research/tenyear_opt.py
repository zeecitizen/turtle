"""tenyear_opt.py - the best version of the save "2026-12-20 01-50-51" (36% WR, +$924k on 2023-26) judged on TEN years (Zee 2026-12-20:
"we finally have a setting with a great R:R ... i want you to run some tests to find out the best possible version of this setting", and on the
data: "there maybe a chance of overfitting more than if we would have tested the result on more than 4 years").

On the 10-year dataset m15y (build_m15_10y.py) the save loses money in 6 of the 7 years 2016-2022 it was never tuned on; its +$924k is 2025-26.
The search:
  data   choose on 2016-2022 (7 years the save never saw); 2023-2026 is the check (shown, never used to choose)
  score  J = net - 2 x drawdown in PRICE-NORMALISED dollars (each trade's P&L x 2000 / entry price: gold at $1,100 in 2016 and $4,000 in 2026
         moves different dollar amounts for the same idea); a move must raise J and not lower either half (2016-19, 2020-22) by more than 2 %
  rule   at least 100 trades in 2016-2022
  moves  ~45 inputs one step either way (entry filters, stop, the Exit Lab target / partial / trail / exits, day limits) as overnight_opt.py;
         hours and range boxes may only be switched back ON (switching them off carves out single losers)
  starts the save as it is, and the save with every box and hour ticked (its boxes look fitted to 2025-26)
  then   iterated local search (3-5 random moves, climb again) until the time budget ends; final: per-year tables, the 2023-26 check and a
         one-step robustness check; the best saved as the Turtle TV setting "2026-12-20 10y best" (ds m15y)
Tester = a hypothesis; MT5 promotes (2016-2022 in MT5 needs these minutes as a custom symbol).

    py research/tenyear_opt.py [hours=3]        (RESUME=1 carries on from research/tenyear_opt.json)
"""
import json, os, random, sys, time, hashlib
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, r"C:\Users\zeesh\turtle\monitor\saad_view")
sys.path.insert(0, r"C:\Users\zeesh\turtle\monitor\saad_view\research")
import server, sim, rbox
import overnight_opt as O                                            # its move set (GRID / CHOICE / k-grids, hours and boxes on-only)

ROOT = r"C:\Users\zeesh\turtle\monitor\saad_view"
START = "2026-12-20 01-50-51"
DS = "m15y"
HOURS = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
OUT = ROOT + r"\research\tenyear_opt.json"
THREADS = int(os.environ.get("THREADS", "7"))
ts = lambda y, m=1, d=1: int(datetime(y, m, d, tzinfo=timezone.utc).timestamp())
S0, S1, MID = ts(2016), ts(2023), ts(2020)
YEARS = list(range(2016, 2027))
S_START = {k: str(v) for k, v in json.load(open(ROOT + rf"\settings\saved\{START}.json"))["inputs"].items()}
O.S0 = S_START                                                       # moves() compares against this
random.seed(20122026)
CACHE, NRUN = {}, [0]


def all_ticked(cur):
    out = dict(cur, InpBandsB="1" * 21, InpBandsS="1" * 21, InpBandOff="0", InpHours="1" * 24)
    for k, _, _, lab in rbox.FAM:
        for s in "BS":
            out[f"TvBox_{k}_{s}"] = "1" * len(lab)
    return out


def run(cur):
    inp = server.full_inputs(cur)
    if float(inp.get("InpAtrMaxUsd", 0)) >= 30:
        inp["InpAtrMaxUsd"] = "0"
    tr = sim.simulate(inp, ds=DS)[0]
    NRUN[0] += 1
    return tr[tr[:, 10] == 0]


def norm(r):
    return r[:, 6] * 2000.0 / np.maximum(r[:, 2], 1.0)


def jscore(r):
    if len(r) == 0:
        return -1e12
    r = r[np.argsort(r[:, 4], kind="stable")]
    p = norm(r); eq = np.concatenate([[0.0], np.cumsum(p)])
    return float(p.sum() - 2 * (np.maximum.accumulate(eq) - eq).max())


def stats(r, normed=False):
    if len(r) == 0:
        return {"n": 0, "wr": 0.0, "net": 0, "pf": None, "dd": 0, "worst": 0}
    r = r[np.argsort(r[:, 4], kind="stable")]
    p = norm(r) if normed else r[:, 6]
    eq = np.concatenate([[0.0], np.cumsum(p)]); gl = -p[p <= 0].sum()
    return {"n": int(len(p)), "wr": round(100 * float((p > 0).mean()), 1), "net": round(float(p.sum())), "pf": round(float(p[p > 0].sum() / gl), 2) if gl > 0 else None,
            "dd": round(float((np.maximum.accumulate(eq) - eq).max())), "worst": round(float(p.min()))}


def met(cur):
    key = hashlib.sha1(json.dumps(cur, sort_keys=True).encode()).hexdigest()
    if key not in CACHE:
        r = run(cur); t = r[:, 1]
        sel, chk = r[(t >= S0) & (t < S1)], r[t >= S1]
        h1, h2 = sel[sel[:, 1] < MID], sel[sel[:, 1] >= MID]
        yr = {}
        for y in YEARS:
            x = r[(t >= ts(y)) & (t < ts(y + 1))]
            yr[y] = stats(x)
        CACHE[key] = {"J": jscore(sel), "J1": jscore(h1), "J2": jscore(h2), "Jchk": jscore(chk), "sel": stats(sel), "chk": stats(chk), "all": stats(r),
                      "sel_norm": stats(sel, True), "years": yr, "green_years_sel": sum(1 for y in range(2016, 2023) if yr[y]["net"] > 0)}
    return CACHE[key]


def ok(m):
    return m["sel"]["n"] >= 100


def soft(m):
    return m["J"] - max(0, 100 - m["sel"]["n"]) * 500


def climb(ex, cur, log, tmax, label):
    cm = met(cur)
    while time.time() < tmax:
        mv = O.moves(cur)
        cands = [{**cur, **ch} for _, ch in mv]
        res = list(ex.map(met, cands))
        base = soft(cm); best = None
        for (lab, _), c, m in zip(mv, cands, res):
            s = soft(m)
            if s <= base + max(50, 0.003 * abs(base)):
                continue
            if m["J1"] < cm["J1"] - 0.02 * abs(cm["J1"]) - 200 or m["J2"] < cm["J2"] - 0.02 * abs(cm["J2"]) - 200:
                continue
            if best is None or s > best[0]:
                best = (s, lab, c, m)
        if best is None:
            break
        _, lab, cur, cm = best
        log(f"[{label}] {lab:38s} J {cm['J']:10,.0f} | 2016-22 n {cm['sel']['n']} wr {cm['sel']['wr']} net ${cm['sel']['net']:,} PF {cm['sel']['pf']} green {cm['green_years_sel']}/7"
            f" | 2023-26 net ${cm['chk']['net']:,} PF {cm['chk']['pf']}")
    return cur, cm


def save_setting(name, cur, m):
    inp = server.full_inputs(cur)
    if float(inp.get("InpAtrMaxUsd", 0)) >= 30:
        inp["InpAtrMaxUsd"] = "0"
    inp = {k: str(v) for k, v in inp.items()}
    dfl = {k: str(v) for k, v in server.full_inputs({}).items()}
    d = {"name": name, "inputs": inp, "changed": {k: v for k, v in inp.items() if dfl.get(k) != v}, "ds": DS, "mode": "ea",
         "result": {"n": m["all"]["n"], "net": m["all"]["net"], "pf": m["all"]["pf"], "wr": m["all"]["wr"], "worst_loss": m["all"]["worst"], "dd": m["all"]["dd"]},
         "lab": {}, "lab_describe": ""}
    json.dump(d, open(ROOT + rf"\settings\saved\{name}.json", "w"), indent=1)


def main():
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    t0 = time.time(); tend = t0 + HOURS * 3600
    logf = open(ROOT + r"\research\tenyear_opt.log", "a", encoding="utf-8")

    def log(s):
        s = f"[{(time.time() - t0) / 60:6.1f} min, {NRUN[0]} runs] {s}"
        print(s, flush=True); logf.write(s + "\n"); logf.flush()

    resumed = os.environ.get("RESUME") == "1" and os.path.exists(OUT)
    if resumed:
        st = json.load(open(OUT)); st.setdefault("resumes", []).append(datetime.now().isoformat())
    else:
        st = {"start": START, "ds": DS, "started": datetime.now().isoformat(), "s0": met(S_START), "s0_ticked": met(all_ticked(S_START)), "best": None, "pool": []}
    log(f"START {START} on {DS}: 2016-22 {json.dumps(st['s0']['sel'])} | 2023-26 {json.dumps(st['s0']['chk'])}")

    def save():
        json.dump(st, open(OUT, "w"), indent=1, default=str)

    def consider(cur, m, tag):
        st["pool"].append({"J": m["J"], "inputs": cur, "sel": m["sel"], "chk": m["chk"], "green": m["green_years_sel"], "tag": tag})
        if ok(m) and (st["best"] is None or m["J"] > st["best"]["metrics"]["J"]):
            st["best"] = {"inputs": cur, "metrics": m, "tag": tag}
            save_setting("2026-12-20 10y best", cur, m)
            log(f"  NEW BEST ({tag}): J {m['J']:,.0f} | 2016-22 ${m['sel']['net']:,} PF {m['sel']['pf']} green {m['green_years_sel']}/7 | 2023-26 ${m['chk']['net']:,} PF {m['chk']['pf']}")
        save()

    with ThreadPoolExecutor(THREADS) as ex:
        if not resumed:
            for tag, s in (("as saved", dict(S_START)), ("every box ticked", all_ticked(S_START))):
                if time.time() > tend - 900:
                    break
                cur, cm = climb(ex, s, log, tend - 900, f"climb from {tag}")
                consider(cur, cm, f"climb from {tag}")
        it = 0
        while time.time() < tend - 900:
            it += 1
            pool = sorted(st["pool"], key=lambda z: -z["J"])[:4]
            cur = dict(random.choice(pool)["inputs"])
            mv = O.moves(cur)
            for _ in range(random.randint(3, 5)):
                _, ch = random.choice(mv); cur = {**cur, **ch}
            cur, cm = climb(ex, cur, log, tend - 900, f"kick {it}")
            consider(cur, cm, f"kick {it}")
        b = st["best"]
        if b:
            cur = b["inputs"]
            neigh = list(ex.map(met, [{**cur, **ch} for _, ch in O.moves(cur)]))
            js = np.array([x["J"] for x in neigh])
            b["robust"] = {"neighbours": len(js), "J_self": b["metrics"]["J"], "J_median": float(np.median(js)), "J_p10": float(np.percentile(js, 10)),
                           "chk_net_median": float(np.median([x["chk"]["net"] for x in neigh]))}
            log(f"FINAL best: {json.dumps(b['metrics']['years'])} robust {b['robust']}")
        st["finished"] = datetime.now().isoformat(); st["runs"] = NRUN[0]
        save()
    log("DONE")


if __name__ == "__main__":
    main()
