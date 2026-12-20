"""boxopt.py - "Choose the best range boxes for me automatically" (Zee 2026-12-20, Range boxes page: "Pressing this will select deselect diff
rangeboxes -> sort of like an optimizer -> and see which ones should be check/unchecked to bring out the best possible version of the loaded strategy").

The boxes: the 21 + 21 price bands (InpBandsB / InpBandsS, skipped not stood aside: InpBandOff 0), the 24 entry hours (InpHours) and the ten
range-box families of rbox.py (TvBox_<family>_<B|S>). Each is a tick (trade there) or an untick (skip entries there).

Guards against fitting the past (the reason a box optimizer is dangerous: unticking the boxes that hold the few losers always "works" in-sample):
  * boxes are judged from ONE run with every box ticked: an unticked box has no trades to judge. A box needs >= MIN_BOX trades in the choosing period
  * every candidate is a real tester run (freed positions bring new trades in), never a subtraction
  * boxes are chosen on the first part of the data only (m15: 2023-2024; else Jan-Jun); the rest (m15: 2025-2026) is never looked at while choosing
    and is shown before / after as the honest check
  * score = capped net - 2 x drawdown, each trade clipped at the choosing period's 5th / 95th percentile, so one giant winner cannot make its box
    untouchable and every box without one a target
  * a toggle is taken only if it raises the score over the whole choosing period AND does not lower either half of it by more than 2 %
  * at least 60 % of the choosing period's trades must stay
Greedy: each pass tries every eligible toggle (off, or back on), takes the best one that passes, until none does. Two starts: every box ticked, and
the masks on the chart; the better choosing-period score wins. Turtle TV tester = a hypothesis; MT5 promotes."""
import threading, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import sim, rbox, optimizer

MIN_BOX = 15
FLOOR = 0.60
THREADS = 7


def _masks_all_on(inp):
    out = dict(inp, InpBandsB="1" * 21, InpBandsS="1" * 21, InpBandOff="0", InpHours="1" * 24)
    for k, _, _, lab in rbox.FAM:
        for s in "BS":
            out[f"TvBox_{k}_{s}"] = "1" * len(lab)
    return out


def _mask_len(key):
    if key in ("InpBandsB", "InpBandsS"):
        return 21
    if key == "InpHours":
        return 24
    fam = key.split("_")[1]
    return next(len(lab) for k, _, _, lab in rbox.FAM if k == fam)


def _get_mask(inp, key):
    n = _mask_len(key)
    return (str(inp.get(key) or "") + "1" * n)[:n]


def _toggle(inp, key, b):
    m = _get_mask(inp, key)
    out = dict(inp, **{key: m[:b] + ("0" if m[b] == "1" else "1") + m[b + 1:]})
    if key in ("InpBandsB", "InpBandsS"):
        out["InpBandOff"] = "0"
    return out


def box_name(key, b):
    if key in ("InpBandsB", "InpBandsS"):
        return f"{'BUY' if key.endswith('B') else 'SELL'} price band {b}"
    if key == "InpHours":
        return f"hour {b:02d}:00"
    _, fam, s = key.split("_")
    f = next(x for x in rbox.FAM if x[0] == fam)
    return f"{'BUY' if s == 'B' else 'SELL'} {f[1].split(' (')[0]}: {f[3][b]}"


class BoxOpt:
    def __init__(self, start, ds="m15"):
        o = optimizer.Optimizer(start, ds=ds)
        self.ds, self.labels = ds, o.labels
        self.start = {k: str(v) for k, v in start.items()}
        if o.window:
            a0, a1, b0, b1 = o.window
        else:
            a0, a1, b0, b1 = 0, optimizer.TRAIN_END, optimizer.TRAIN_END, 2 ** 40
        self.win = (a0, a1, b0, b1)
        self.mid = None
        self.running = self.done = False
        self.error, self.t0, self._stop = None, None, False
        self.evals, self.phase, self.steps, self.result, self.cands = 0, "", [], None, 0
        self.best_now = None
        self._lock = threading.Lock()

    # ---------------------------------------------------------------- the tester and the score
    def _run(self, inp):
        with self._lock:
            self.evals += 1
        tr = sim.simulate(inp, ds=self.ds)[0]
        return tr[tr[:, 10] == 0]

    def _part(self, r, a, b):
        return r[(r[:, 1] >= a) & (r[:, 1] < b)]

    def _score(self, r):
        if len(r) == 0:
            return -1e18
        r = r[np.argsort(r[:, 4], kind="stable")]
        p = np.clip(r[:, 6], self.lo, self.hi)
        eq = np.concatenate([[0.0], np.cumsum(p)])
        return float(p.sum() - 2 * (np.maximum.accumulate(eq) - eq).max())

    def _metrics(self, r):
        a0, a1, b0, b1 = self.win
        tr = self._part(r, a0, a1)
        return {"score": self._score(tr), "h1": self._score(self._part(r, a0, self.mid)), "h2": self._score(self._part(r, self.mid, a1)), "n": len(tr)}

    @staticmethod
    def _stats(r):
        if len(r) == 0:
            return {"n": 0, "wr": 0.0, "net": 0, "pf": 0.0, "dd": 0, "worst": 0}
        r = r[np.argsort(r[:, 4], kind="stable")]; p = r[:, 6]
        eq = np.concatenate([[0.0], np.cumsum(p)]); gl = -p[p <= 0].sum()
        return {"n": int(len(p)), "wr": round(100 * float((p > 0).mean()), 1), "net": round(float(p.sum())), "pf": round(float(p[p > 0].sum() / gl), 2) if gl > 0 else None,
                "dd": round(float((np.maximum.accumulate(eq) - eq).max())), "worst": round(float(p.min()))}

    def _report(self, r):
        a0, a1, b0, b1 = self.win
        return {"train": self._stats(self._part(r, a0, a1)), "test": self._stats(self._part(r, b0, b1)), "all": self._stats(r)}

    # ---------------------------------------------------------------- which boxes each trade sat in (the every-box-ticked run)
    def _labels(self, inp, r):
        D = sim.data(self.ds)
        nf, ns = int(float(inp["InpEmaFast"])), int(float(inp["InpEmaSlow"]))
        fam = rbox.label_trades(self.ds, D, r, *sim.emas(nf, ns, self.ds)) if self.ds in ("m15", "m15y", "year", "tv", "year1", "m1x") else [[-1] * rbox.NF for _ in r]
        out = []
        for x, fb in zip(r, fam):
            buy = x[0] > 0; bk = int(round(x[8]))
            ks = [("InpBandsB" if buy else "InpBandsS", bk if buy else bk - 21), ("InpHours", int(x[1] // 3600) % 24)]
            ks += [(f"TvBox_{k}_{'B' if buy else 'S'}", int(b)) for (k, _, _, lab), b in zip(rbox.FAM, fb) if 0 <= b < len(lab)]
            out.append(ks)
        return out

    # ---------------------------------------------------------------- the search
    def _climb(self, ex, cur, eligible, tag):
        r = self._run(cur); m = self._metrics(r); taken = []
        while not self._stop:
            moves = [(k, b) for k, b in eligible]
            self.phase = f"{tag}: pass {len(taken) + 1}, trying {len(moves)} boxes"
            cands = [_toggle(cur, k, b) for k, b in moves]
            res = list(ex.map(lambda c: (lambda rr: (rr, self._metrics(rr)))(self._run(c)), cands))
            best = None
            for (k, b), c, (rr, mm) in zip(moves, cands, res):
                if mm["n"] < FLOOR * self.base_n:
                    continue
                if mm["score"] <= m["score"] + max(1.0, 0.002 * abs(m["score"])):
                    continue
                if mm["h1"] < m["h1"] - 0.02 * abs(m["h1"]) - 1 or mm["h2"] < m["h2"] - 0.02 * abs(m["h2"]) - 1:
                    continue
                if best is None or mm["score"] > best[3]["score"]:
                    best = (k, b, c, mm, rr)
            if best is None:
                break
            k, b, cur, m, r = best
            on = _get_mask(cur, k)[b] == "1"
            taken.append({"key": k, "box": b, "name": box_name(k, b), "to": "ticked" if on else "unticked", "score": round(m["score"])})
            self.steps.append({"start": tag, **taken[-1]})
            if self.best_now is None or m["score"] > self.best_now:
                self.best_now = m["score"]
        return cur, m, r, taken

    def run(self):
        self.running, self.t0 = True, time.time()
        try:
            a0, a1, b0, b1 = self.win
            self.phase = "the run with every box ticked"
            allon = _masks_all_on(self.start)
            r0 = self._run(allon)
            tr0 = self._part(r0, a0, a1)
            if len(tr0) < 30:
                raise RuntimeError(f"only {len(tr0)} trades in {self.labels[0]} with every box ticked - too few to choose boxes from")
            self.mid = int(np.median(tr0[:, 1]))
            self.lo, self.hi = (float(np.percentile(tr0[:, 6], 5)), float(np.percentile(tr0[:, 6], 95)))
            self.base_n = len(tr0)
            lab = self._labels(allon, r0)
            cnt, box_tr = {}, {}
            for x, ks in zip(r0, lab):
                for kb in ks:
                    box_tr.setdefault(kb, []).append(x)
                    if a0 <= x[1] < a1:
                        cnt[kb] = cnt.get(kb, 0) + 1
            eligible = sorted(kb for kb, n in cnt.items() if n >= MIN_BOX)
            self.cands = len(eligible)
            loaded = dict(self.start)                                 # the chart's own masks, full length
            for k in ["InpBandsB", "InpBandsS", "InpHours"] + [f"TvBox_{f[0]}_{s}" for f in rbox.FAM for s in "BS"]:
                loaded[k] = _get_mask(self.start, k)
            starts = [("every box ticked", allon)]
            if any(_get_mask(loaded, k) != _get_mask(allon, k) for k in allon if k.startswith(("InpBands", "InpHours", "TvBox_"))):
                starts.append(("the boxes on the chart", loaded))
            best = None
            with ThreadPoolExecutor(THREADS) as ex:
                for tag, s in starts:
                    if self._stop:
                        break
                    cur, m, r, taken = self._climb(ex, s, eligible, tag)
                    if best is None or m["score"] > best[1]["score"]:
                        best = (cur, m, r, taken, tag)
            cur, m, r, taken, tag = best
            chart = self._run(dict(self.start))
            boxes = []
            for k in ["InpBandsB", "InpBandsS", "InpHours"] + [f"TvBox_{f[0]}_{s}" for f in rbox.FAM for s in "BS"]:
                mk = _get_mask(cur, k)
                for b, ch in enumerate(mk):
                    if ch == "0":
                        xs = np.array(box_tr.get((k, b), []))
                        trn = self._part(xs, a0, a1) if len(xs) else xs
                        tst = self._part(xs, b0, b1) if len(xs) else xs
                        boxes.append({"key": k, "box": b, "name": box_name(k, b), "train": self._stats(trn) if len(trn) else None,
                                      "test": self._stats(tst) if len(tst) else None})
            masks = {k: v for k, v in cur.items() if k.startswith(("InpBands", "InpHours", "TvBox_")) or k == "InpBandOff"}
            self.result = {"masks": masks, "start_used": tag, "unticked": boxes, "steps": taken, "labels": list(self.labels),
                           "before_chart": self._report(chart), "before_allon": self._report(r0), "after": self._report(r),
                           "score": {"after": round(m["score"]), "allon": round(self._metrics(r0)["score"]), "chart": round(self._metrics(chart)["score"])},
                           "score_test": {k: round(self._score(self._part(x, b0, b1))) for k, x in (("after", r), ("allon", r0), ("chart", chart))},
                           "caps": [round(self.lo), round(self.hi)], "eligible": len(eligible), "min_box": MIN_BOX, "floor": FLOOR, "stopped": self._stop}
            self.phase = "done"
        except Exception as e:                                       # noqa: BLE001
            self.error = f"{type(e).__name__}: {e}"
        finally:
            self.running, self.done = False, True

    def stop(self):
        self._stop = True

    def state(self):
        return {"running": self.running, "done": self.done, "error": self.error, "evals": self.evals, "phase": self.phase, "eligible": self.cands,
                "seconds": round(time.time() - self.t0, 1) if self.t0 else 0, "steps": self.steps[-40:], "result": self.result, "ds": self.ds,
                "labels": list(self.labels)}
