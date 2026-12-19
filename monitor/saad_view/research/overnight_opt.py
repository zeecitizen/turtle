"""overnight_opt.py - make the 99.7% save "2026-12-18 04-45-02" trade again in today's gold without big losses (Zee 2026-12-19: "check what you
can do here to optimize so that its trading in these months (current ones) too.. and not loosing too much again.. write maybe an algorithm to
try all possible optimizations and run it. in the end bring me the best setting possible").

Why it went quiet: its ATR filter only allows $2-$4 (InpAtrMaxUsd 4); gold's 15-minute ATR has been $7-$15 since Oct 2025, so its last trade
was 2025-10-02. Opening the filter alone brings trades back with losses of ~$12k each at 2 lots.

The search (Overview tester, sim.simulate on Blueberry m15, 2 lots = a hypothesis; MT5 on an M15 chart promotes):
  data   choose on 2022-12 .. 2026-08 ("sel"); 2026-09-01 .. the end is a HOLDOUT the search never sees, reported at the end
  rules  worst single loss at 2 lots no worse than -WCAP (three tracks: $1,000 / $2,000 / $3,000)
         it must trade in the recent months: in at least 9 of the 11 sel months since 2025-10, and 60+ trades there
  score  J = net - 3 x max drawdown (sel); a move is taken only if J rises overall and neither half (2023-24 / 2025-26) loses > 2 %
  stage A  a grid over the volatility levers (ATR cap / floor, stop size, loss cap, max risk, max positions)
  stage B  greedy hill-climb from the best stage-A starts over ~45 inputs (entry filters, stop, Exit Lab target / partial / trail / exits)
  stage C  iterated local search: kick the best settings with 3-5 random moves and climb again, until the time budget runs out
  final  holdout + a one-step neighbourhood robustness check of each track's best; winners saved as Turtle TV saved settings

    py research/overnight_opt.py [hours=8]
"""
import json, os, random, sys, time, hashlib
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, r"C:\Users\zeesh\turtle\monitor\saad_view")
import server, sim

ROOT = r"C:\Users\zeesh\turtle\monitor\saad_view"
START = "2026-12-18 04-45-02"
HOURS = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
OUT = ROOT + r"\research\overnight_opt.json"
THREADS = int(os.environ.get("THREADS", "7"))
ts = lambda y, m, d=1: int(datetime(y, m, d, tzinfo=timezone.utc).timestamp())
SEL_END, MID, RECENT = ts(2026, 9), ts(2025, 1), ts(2025, 10)
WCAPS = [1000, 2000, 3000]
S0 = {k: str(v) for k, v in json.load(open(ROOT + rf"\settings\saved\{START}.json"))["inputs"].items()}
DFL = {k: str(v) for k, v in server.full_inputs({}).items()}
random.seed(19122026)

# (input, grid) - a move = one step either way on the grid; values off the grid snap to the nearest
GRID = {
    "InpAtrMinUsd": [0, 1, 1.5, 2, 2.5, 3, 4, 5, 6],
    "InpAtrMaxUsd": [3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 30],    # 30 = effectively off (0 is off; kept as the last step)
    "InpEmaFast": [8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32],
    "InpEmaSlow": [40, 48, 56, 64, 70, 74, 80, 90, 100, 120],
    "InpWickMin": [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5],
    "InpBodyMax": [0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.7],
    "InpNoseMax": [0.05, 0.1, 0.15, 0.2, 0.25, 0.3],
    "InpMaruBody": [0.5, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85],
    "InpMinRangeAtr": [0, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2],
    "InpTouchPips": [2, 3, 4, 5, 6.5, 8, 10, 13, 16, 20],
    "InpBreakBars": [2, 3, 4, 5, 6, 7, 8, 10],
    "InpBreakPips": [1, 2, 3, 4, 5, 6, 8, 10, 13, 16],
    "InpEmaGapPips": [0, 1, 2.5, 5, 7.5, 10, 15, 20, 30],
    "InpChopEr": [0, 0.02, 0.03, 0.05, 0.07, 0.1, 0.12, 0.15],
    "InpAdxMin": [0, 15, 20, 25, 30],
    "InpSessFrom": [0, 1, 2, 3, 4, 5, 6, 7, 8],
    "InpSessTo": [18, 19, 20, 21, 22, 23, 24],
    "InpSlAtrMult": [0.8, 1.0, 1.2, 1.4, 1.5, 1.7, 1.9, 2.2, 2.5, 3.0],
    "InpMaxRiskUsd": [0, 4, 6, 8, 10, 12, 15, 20, 25, 30],
    "InpXLossCap": [0, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20],
    "InpMaxPos": [1, 2, 3],
    "InpDayTargetUsd": [0, 500, 1000, 1500, 2000, 3000, 5000],
    "InpDayLossPct": [0, 0.5, 1, 2, 3],
    "InpXTgt": [1, 2, 3, 4],
    "InpXP1R": [0, 0.5, 0.75, 1, 1.5, 2, 2.75, 3.5],
    "InpXP1Frac": [0.25, 0.5, 0.75],
    "InpXTr": [0, 1, 2, 3, 4, 5],
    "InpXTrAct": [0, 0.5, 1, 1.25, 1.5, 1.75, 2, 2.5, 3],
    "InpXCx": [0, 1, 2, 3, 6],
    "InpXCxN": [1, 2, 3, 4],
    "InpXCxWhen": [0, 1, 2],
    "InpXCxAfter": [0, 1, 2, 4],
    "InpXBeR": [0, 0.5, 0.75, 1, 1.5, 2],
    "InpXMaxBars": [0, 8, 16, 32, 64],
    "InpXFriHour": [0, 18, 20],
}
# the target's / trail's k means different things per type: their own grids
TGT_K = {2: [0.5, 0.75, 1, 1.25, 1.5, 2, 2.5, 3, 4], 3: [0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6], 4: [3, 5, 8, 10, 13, 16, 20, 26, 32, 40]}
TR_K = {1: [2, 3, 5, 8, 10, 13, 16, 20, 26], 2: [1, 1.5, 2, 2.5, 3, 4, 5], 3: [25, 40, 50, 60, 70, 80], 4: [0], 5: [0]}
CHOICE = {"InpSkipDow": ["-1", "1", "2", "3", "4", "5"], "InpStar": ["true", "false"], "InpHammer": ["true", "false"], "InpUsePin": ["true", "false"],
          "InpMarubozu": ["true", "false"], "InpLongRule": ["0", "1", "2"], "InpShortLine": ["0", "1", "2"]}   # no buys / sells off: that carves out losers
CACHE, NRUN = {}, [0]


def fmt(v):
    return f"{v:g}" if isinstance(v, float) else str(v)


def snap(g, v):
    return int(np.argmin([abs(float(v) - x) for x in g]))


def run(cur):
    inp = server.full_inputs(cur)
    if float(inp.get("InpAtrMaxUsd", 0)) >= 30:
        inp["InpAtrMaxUsd"] = "0"
    tr = sim.simulate(inp, ds="m15")[0]
    NRUN[0] += 1
    return tr[tr[:, 10] == 0]


def stats(r):
    if len(r) == 0:
        return dict(n=0, L=0, wr=0.0, net=0.0, dd=0.0, worst=0.0, pf=0.0)
    r = r[np.argsort(r[:, 4])]; p = r[:, 6]
    eq = np.concatenate([[0.0], np.cumsum(p)])
    gl = -p[p <= 0].sum()
    return dict(n=len(p), L=int((p <= 0).sum()), wr=round(100 * float((p > 0).mean()), 2), net=round(float(p.sum())),
                dd=round(float((np.maximum.accumulate(eq) - eq).max())), worst=round(float(p.min())), pf=round(float(p[p > 0].sum() / max(gl, 1.0)), 2))


def months(r):
    return {datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m") for t in r[:, 1]}


def met(cur):
    key = hashlib.sha1(json.dumps(cur, sort_keys=True).encode()).hexdigest()
    if key not in CACHE:                                         # metrics only (trade arrays for ~30k runs would not fit in memory)
        CACHE[key] = _met(cur)
    return CACHE[key]


def _met(cur):
    r = run(cur); t = r[:, 1]
    sel, hold = r[t < SEL_END], r[t >= SEL_END]
    h1, h2, rec = sel[sel[:, 1] < MID], sel[sel[:, 1] >= MID], sel[sel[:, 1] >= RECENT]
    m = {"sel": stats(sel), "h1": stats(h1), "h2": stats(h2), "rec": stats(rec), "hold": stats(hold), "all": stats(r)}
    m["rec_months"] = len(months(rec)); m["hold_months"] = len(months(hold))
    return m


def J(s):
    return s["net"] - 3 * s["dd"]


def ok(m, wcap):
    return m["sel"]["worst"] >= -wcap and m["rec_months"] >= 9 and m["rec"]["n"] >= 60


def soft(m, wcap):
    """the score with the rules as penalties (so a climb can walk toward the feasible region)"""
    pen = max(0, -wcap - m["sel"]["worst"]) * 20 + max(0, 9 - m["rec_months"]) * 20000 + max(0, 60 - m["rec"]["n"]) * 1000
    return J(m["sel"]) - pen


def moves(cur):
    out = []
    for k, g in GRID.items():
        i = snap(g, cur.get(k, DFL.get(k, "0")))
        for j in (i - 1, i + 1):
            if 0 <= j < len(g):
                ch = {k: fmt(g[j])}
                if k == "InpXTgt" and g[j] in TGT_K:            # a new target type: a middle k for it
                    ch["InpXTgtK"] = fmt(TGT_K[g[j]][len(TGT_K[g[j]]) // 2])
                if k == "InpXTr" and g[j] in TR_K:
                    ch["InpXTrK"] = fmt(TR_K[g[j]][len(TR_K[g[j]]) // 2])
                if k == "InpSlAtrMult" and cur.get("InpSlMode") != "2":
                    ch["InpSlMode"] = "2"
                out.append((f"{k} {cur.get(k)}->{fmt(g[j])}", ch))
    for k, opts in CHOICE.items():
        for c in opts:
            if cur.get(k, DFL.get(k)) != c:
                out.append((f"{k} {cur.get(k)}->{c}", {k: c}))
    for kk, src, grids in (("InpXTgtK", "InpXTgt", TGT_K), ("InpXTrK", "InpXTr", TR_K)):
        t = int(float(cur.get(src, "0")))
        if t in grids and len(grids[t]) > 1:
            g = grids[t]; i = snap(g, cur.get(kk, "0"))
            for j in (i - 1, i + 1):
                if 0 <= j < len(g):
                    out.append((f"{kk} {cur.get(kk)}->{fmt(g[j])}", {kk: fmt(g[j])}))
    h = (cur.get("InpHours") or "1" * 24).ljust(24, "1")
    for b in range(24):                                          # an hour back on only (hours off would carve out single losers)
        if h[b] == "0":
            out.append((f"hour {b} on", {"InpHours": h[:b] + "1" + h[b + 1:]}))
    for k in [k for k in cur if k.startswith("TvBox_")]:          # a range box back on (no new boxes off: too few trades per box to judge)
        s = cur[k]
        for b in range(len(s)):
            if s[b] == "0":
                out.append((f"{k} box {b} on", {k: s[:b] + "1" + s[b + 1:]}))
    return out


def evaluate(ex, cands):
    return list(ex.map(lambda c: met(c), cands))


def climb(ex, cur, wcap, log, tmax, label):
    cm = met(cur); steps = 0
    while time.time() < tmax:
        mv = moves(cur)
        cands = [{**cur, **ch} for _, ch in mv]
        res = evaluate(ex, cands)
        base, b1, b2 = soft(cm, wcap), J(cm["h1"]), J(cm["h2"])
        best = None
        for (lab, _), c, m in zip(mv, cands, res):
            s = soft(m, wcap)
            if s <= base + max(200, 0.003 * abs(base)):
                continue
            if J(m["h1"]) < b1 - 0.02 * abs(b1) - 500 or J(m["h2"]) < b2 - 0.02 * abs(b2) - 500:
                continue                                          # neither half may lose more than 2 %
            if best is None or s > best[0]:
                best = (s, lab, c, m)
        if best is None:
            break
        _, lab, cur, cm = best; steps += 1
        log(f"[{label} W{wcap}] {lab:38s} J {soft(cm, wcap):10,.0f} ok {ok(cm, wcap)} | sel n {cm['sel']['n']} wr {cm['sel']['wr']} net {cm['sel']['net']:,} "
            f"dd {cm['sel']['dd']:,} worst {cm['sel']['worst']:,} | rec n {cm['rec']['n']} m {cm['rec_months']} wr {cm['rec']['wr']} net {cm['rec']['net']:,}")
    return cur, cm


def summary(cur, m):
    return {"inputs": cur, "changed": {k: v for k, v in cur.items() if S0.get(k) != v}, "metrics": m}


def save_setting(name, cur):
    """the track's best as a Turtle TV saved setting (same schema as the start's file); primary.txt untouched"""
    inp = server.full_inputs(cur)
    if float(inp.get("InpAtrMaxUsd", 0)) >= 30:
        inp["InpAtrMaxUsd"] = "0"
    inp = {k: str(v) for k, v in inp.items()}
    tr = sim.simulate(inp, ds="m15")[0]
    d = {"name": name, "inputs": inp, "changed": {k: v for k, v in inp.items() if DFL.get(k) != v}, "ds": "m15", "mode": "ea",
         "result": sim.score(tr), "lab": {}, "lab_describe": ""}
    json.dump(d, open(ROOT + rf"\settings\saved\{name}.json", "w"), indent=1)


def main():
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)    # keep Windows awake while this runs
    t0 = time.time(); tend = t0 + HOURS * 3600
    logf = open(ROOT + r"\research\overnight_opt.log", "a", encoding="utf-8")

    def log(s):
        s = f"[{(time.time() - t0) / 60:6.1f} min, {NRUN[0]} runs] {s}"
        print(s, flush=True); logf.write(s + "\n"); logf.flush()

    RESUMED = os.environ.get("RESUME") == "1" and os.path.exists(OUT)
    if RESUMED:                                                   # carry on after an interruption (the run died with a Claude session on 19 Dec)
        state = json.load(open(OUT)); state.setdefault("resumes", []).append(datetime.now().isoformat()); state["hours"] = HOURS
    else:
        state = {"start": START, "started": datetime.now().isoformat(), "hours": HOURS, "s0": met(S0), "stageA": [], "best": {}, "archive": []}
    log(f"START {START}: {json.dumps(state['s0'])}")

    def save():
        json.dump(state, open(OUT, "w"), indent=1, default=str)

    def consider(cur, m, wcap_tag=""):
        for w in WCAPS:
            if ok(m, w) and (str(w) not in state["best"] or J(m["sel"]) > J(state["best"][str(w)]["metrics"]["sel"])):
                state["best"][str(w)] = summary(cur, m)
                log(f"  NEW BEST W{w}{wcap_tag}: sel n {m['sel']['n']} wr {m['sel']['wr']} net {m['sel']['net']:,} dd {m['sel']['dd']:,} worst {m['sel']['worst']:,}"
                    f" | rec n {m['rec']['n']} wr {m['rec']['wr']} net {m['rec']['net']:,}")
        if m["rec"]["n"] >= 60 and m["rec_months"] >= 9:
            state["archive"].append({"sel": m["sel"], "rec": m["rec"], "hold": m["hold"], "rec_months": m["rec_months"], "inputs": cur})

    def snap_best():                                              # each track's best so far, loadable in Turtle TV even if the night is cut short
        for w, b in state["best"].items():
            if b.get("snapped") != J(b["metrics"]["sel"]):
                save_setting(f"2026-12-19 overnight W{w}", b["inputs"]); b["snapped"] = J(b["metrics"]["sel"])

    with ThreadPoolExecutor(THREADS) as ex:
        if not RESUMED:
            # ---- stage A: the volatility levers on a grid
            grid = []
            for amax in (5, 8, 12, 30):
                for amin in (0, 2):
                    for slm in (1.0, 1.4, 1.7, 2.2):
                        for lcap in (0, 4, 6, 8, 12):
                            for mr in (0, 10, 20):
                                for mp in (1, 3):
                                    grid.append({**S0, "InpAtrMaxUsd": fmt(amax), "InpAtrMinUsd": fmt(amin), "InpSlAtrMult": fmt(slm), "InpXLossCap": fmt(lcap),
                                                 "InpMaxRiskUsd": fmt(mr), "InpMaxPos": fmt(mp)})
            log(f"stage A: {len(grid)} settings")
            res = evaluate(ex, grid)
            for c, m in zip(grid, res):
                consider(c, m, " (stage A)")
                state["stageA"].append({"inputs": {k: c[k] for k in ("InpAtrMaxUsd", "InpAtrMinUsd", "InpSlAtrMult", "InpXLossCap", "InpMaxRiskUsd", "InpMaxPos")},
                                        "sel": m["sel"], "rec": m["rec"], "rec_months": m["rec_months"]})
            save()
            log(f"stage A done in {(time.time() - t0) / 60:.1f} min: {NRUN[0] / max(1e-9, (time.time() - t0) / 60):.0f} runs a minute")

            # ---- stage B: climb from the best stage-A starts, per loss cap
            starts = {}
            for w in WCAPS:
                sc = sorted(zip(grid, res), key=lambda z: -soft(z[1], w))
                picked = []
                for c, m in sc:                                       # 3 different starts per track
                    if all(sum(c[k] != p[k] for k in ("InpAtrMaxUsd", "InpSlAtrMult", "InpXLossCap", "InpMaxRiskUsd")) >= 2 for p in picked):
                        picked.append(c)
                    if len(picked) == 3:
                        break
                starts[w] = picked
            budget_b = t0 + (tend - t0) * 0.55
            tops = {w: [] for w in WCAPS}
            for rnd in range(3):
                for w in WCAPS:
                    if time.time() > budget_b:
                        break
                    cur, cm = climb(ex, starts[w][rnd], w, log, budget_b, f"B{rnd}")
                    consider(cur, cm); tops[w].append((soft(cm, w), cur)); save(); snap_best()
        else:                                                     # resume: the archive of finished climbs is the pool to kick from
            tops = {w: [(soft(a, w), a["inputs"]) for a in state["archive"]] for w in WCAPS}
            starts = {w: [c for _, c in sorted(tops[w], key=lambda z: -z[0])[:3]] for w in WCAPS}
            log(f"RESUMED from {OUT}: {len(state['archive'])} finished climbs in the archive")

        # ---- stage C: kick and climb again
        it = 0
        while time.time() < tend - 1200:
            w = WCAPS[it % len(WCAPS)]; it += 1
            pool = sorted(tops[w], key=lambda z: -z[0])[:3] or [(0, starts[w][0])]
            cur = dict(random.choice(pool)[1])
            mv = moves(cur)
            for _ in range(random.randint(3, 5)):
                lab, ch = random.choice(mv); cur = {**cur, **ch}
            cur, cm = climb(ex, cur, w, log, tend - 1200, f"C{it}")
            consider(cur, cm); tops[w].append((soft(cm, w), cur)); save(); snap_best()

        # ---- final: holdout and one-step robustness of each track's best
        for w, b in state["best"].items():
            cur = b["inputs"]; m = met(cur)
            neigh = evaluate(ex, [{**cur, **ch} for _, ch in moves(cur)])
            js = np.array([J(x["sel"]) for x in neigh]); wrs = np.array([x["sel"]["wr"] for x in neigh])
            b["robust"] = {"neighbours": len(js), "J_median": float(np.median(js)), "J_p10": float(np.percentile(js, 10)),
                           "J_self": J(m["sel"]), "wr_median": float(np.median(wrs)), "wr_p10": float(np.percentile(wrs, 10)),
                           "share_ok": float(np.mean([ok(x, int(w)) for x in neigh]))}
            log(f"FINAL W{w}: {json.dumps(m)} robust {b['robust']}")
            b["saved_as"] = f"2026-12-19 overnight W{w}"
            save_setting(b["saved_as"], cur)
        state["finished"] = datetime.now().isoformat(); state["runs"] = NRUN[0]
        save()
    log("DONE")


if __name__ == "__main__":
    main()
