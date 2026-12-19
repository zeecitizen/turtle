"""overnight_final.py - wrap up overnight_opt.py (stopped by hand 19 Dec 11:30 PM: the $1k/$2k loss limits are out of reach at 2 lots and the
selection score was rising without the Sep-Dec holdout following). Top 5 distinct finished climbs by the selection score only (2022-12 .. 2026-08,
J = net - 3 x drawdown); each: 2 lots and 1 lot, the Sep-Dec 2026 holdout, months since Oct 2025, and a one-step neighbourhood robustness check.
The winner = the best median neighbour J (selection data only); saved as the Turtle TV setting "2026-12-19 overnight best" at 1 lot.
Tester = a hypothesis; MT5 on an M15 chart promotes."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, r"C:\Users\zeesh\turtle\monitor\saad_view")
sys.path.insert(0, r"C:\Users\zeesh\turtle\monitor\saad_view\research")
import overnight_opt as O
from datetime import datetime, timezone

S = json.load(open(O.OUT))
seen, top = set(), []
for a in sorted(S["archive"], key=lambda a: -O.J(a["sel"])):
    k = json.dumps(a["inputs"], sort_keys=True)
    if k in seen:
        continue
    seen.add(k); top.append(a["inputs"])
    if len(top) == 5:
        break


def monthly(cur):
    r = O.run(cur); out = {}
    for x in r[r[:, 1] >= O.RECENT]:
        m = datetime.fromtimestamp(int(x[1]), timezone.utc).strftime("%Y-%m"); o = out.setdefault(m, [0, 0, 0.0])
        o[0] += 1; o[1] += int(x[6] > 0); o[2] += float(x[6])
    return {m: {"n": a, "wr": round(100 * b / a, 1), "net": round(c)} for m, (a, b, c) in sorted(out.items())}


res = []
with ThreadPoolExecutor(O.THREADS) as ex:
    for i, cur in enumerate(top):
        m2 = O.met(cur); m1 = O.met({**cur, "InpLots": "1"})
        neigh = O.evaluate(ex, [{**cur, **ch} for _, ch in O.moves(cur)])
        js = np.array([O.J(x["sel"]) for x in neigh]); wr = np.array([x["sel"]["wr"] for x in neigh]); hn = np.array([x["hold"]["net"] for x in neigh])
        rob = {"n": len(js), "J_self": O.J(m2["sel"]), "J_med": float(np.median(js)), "J_p10": float(np.percentile(js, 10)),
               "wr_med": float(np.median(wr)), "wr_p10": float(np.percentile(wr, 10)), "hold_net_med": float(np.median(hn))}
        res.append({"rank": i + 1, "inputs": cur, "changed": {k: v for k, v in cur.items() if O.S0.get(k) != v}, "lots2": m2, "lots1": m1,
                    "robust": rob, "months": monthly(cur)})
        print(i + 1, json.dumps({"sel": m2["sel"], "rec": m2["rec"], "hold": m2["hold"], "worst1": m1["all"]["worst"], "rob": rob}), flush=True)
win = max(res, key=lambda r: r["robust"]["J_med"])
win["winner"] = True
O.save_setting("2026-12-19 overnight best", {**win["inputs"], "InpLots": "1"})
json.dump(res, open(O.ROOT + r"\research\overnight_final.json", "w"), indent=1)
print("WINNER rank", win["rank"], json.dumps(win["changed"]))
print(json.dumps(win["months"]))
