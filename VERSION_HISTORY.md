# VERSION HISTORY — the EA ledger

**Purpose (Zee, 2026-08-19):** *"when i'm on my other computer with claude in another
session they can read and say aha i know today we did this."*

**THE RULE: every shipped version gets an entry here, in the same commit that ships
it.** Entry format: version · date · what changed · the receipts · who ordered it.
Newest first. Pre-EA history (Pine/TradingView era) lives in `CHANGELOG.md`;
deep session narratives live in `daily_reports/`; live-config philosophy in
`EA_SYSTEM_STATE.md` (stale below v1.2x — this file supersedes it for versions).

Test receipts notation: "six-period total" = the standard court — six fortnights of
real ticks (LIVE Aug 11-14 · Mar · Apr · May · Jun · Jul 2026) at 0.02 lots, MT5
Strategy Tester, model 4, delay 163. Promotion rule: better in a kind period AND a
hostile one, or it doesn't ship.

---

## Saad_strategy_15min v1.43 (2026-12-20) — the five range-box families that only Turtle TV's tester had

Zee loaded the Turtle TV save `2026-12-20 01-50-51` (tester: 715 trades, WR 36.1%, +$924k, PF 3.07) and asked for an MT5 test. MT5 (view EA v1.40)
returned 351 trades for Jan 1 - Oct 17 2026 where the tester had 218. He guessed why: *"maybe the difference in trade counts is due to all the
checkboxes on the page called : Range boxes ... maybe these are not present in MT5 while testing in MT5?"* He was right. Five of the page's ten
range-box families (premium / discount, expansion, developing H1 candle, fair value gap, EMA dispersion) existed only in `rbox.py`; the MT5 test
dropped their `TvBox_*` inputs without a word. The tester with those five families all ticked gave 352 trades, about 34%: the MT5 run's own figures.
Zee: *"yes Add the five missing families to the MT5 EA.."*

**The change:** ten new inputs `TvBox_prem_B/S` (4 boxes), `TvBox_expn_B/S` (7), `TvBox_h1_B/S` (6), `TvBox_fvg_B/S` (6), `TvBox_disp_B/S` (5).
Their definitions, `RbPrem` / `RbExpn` / `RbH1` / `RbFvg` / `RbDisp`, are line for line those of `monitor/saad_view/rbox.py`, judged on the last
closed M15 candle like the v1.38 families. All boxes are ticked by default, so trading is identical to v1.40. The view EA was rebuilt with
`make_view_ea.py`. Version 1.43 because v1.41 and v1.42 are Saad_C_MaxPos3's news filter, which this file does not have.

**Receipts** (rig `C:\mt5_rig_bb`, XAUUSD_BB M15, Jan 1 - Oct 17 2026, $100,000, 2 lots):
- **Compiled:** 0 errors, 0 warnings (EA and view EA).
- **Tester:** 218 trades, 85 won (39.0%), +$702,093, PF 4.79.
- **MT5 v1.43, no delay:** 217 trades, +$674,061, PF 4.40, largest win +$137,789, largest loss -$9,004, 331 entries skipped by unticked boxes.
- **MT5 v1.43, random delay:** 219 trades, about 83 won (about 38%), +$589,601, PF 3.69, drawdown $75,404 (17%), largest loss -$9,156,
  9 losses in a row.
- **MT5 v1.40 (the boxes ignored), random delay:** 351 trades, about 34%, +$626,264, PF 2.84.

MT5's drawdown ($75k) is much larger than the tester's ($28k) because the profit rests on a few very long rides. The 30 Jan sell alone made
+$137k. In 2023 and 2024 the tester has this save at PF 1.04 and 1.18; MT5 could not check those years on this laptop (no 2023-25 Blueberry ticks).

Not attached to any account. Saad_C_MaxPos3 (the AWS EA) does not have the five families.

---

## Saad_strategy_15min v1.40 (2026-11-03) — the skip log: every skipped entry followed as a virtual trade (off by default)

Zee (2026-11-03): *"pull the logs of history of trades taken on this EA on MT5 and bring the history including any skipped setups (and write if they
would've been beneficial, we wanna know whether we're skipping any genuinely profitable setups)"*.

- `InpSkipLog` (default **false**): whenever `DSkip()` refuses an entry inside `DoEntry` (ADX / ATR band / range box / hour / DTW / VPIN / HMM / ML gate /
  lot size …) the EA opens a **virtual** trade with the entry price, stop and TP that the real order would have had, follows it on live ticks (long exits on
  the bid, short on the ask; best / worst excursion tracked) until the TP, the stop or 72 h, and appends one row to `Common\Files\Saad15_skips_<symbol>_<magic>.csv`
  (`skip_time, side, reason, setup, entry, sl, tp, outcome, exit_time, exit, pnl_usd, hold_min, best_usd, worst_usd, lots`). Setup-level skips without an
  entry price (not broken in time, too close to the close, market closed) are written at once with outcome `setup never triggered`.
- Trading is byte-identical with the input off (no file is touched). Turtle TV's **Deploy** tab turns `InpLogCsv` + `InpSkipLog` on in every deployed EA
  and its **Fetch History** button pulls both CSVs from the server and sums, per skip reason, what the skipped trades would have made.
- Compiled axi4: EA 0 / 0, view EA 0 / 0 (`make_view_ea.py`). Not yet run live; first deployment to the PXBT terminal on the AWS VM 2026-11-03.

## Saad_strategy_15min v1.39 (2026-11-01) — the ML gate: a triple-barrier stacked model as an ONNX entry filter (off by default)

Zee asked for the whole blueprint, shown first on Turtle TV's "Machine Learning" tab: triple-barrier labels (1.5 ATR up / 1.5 ATR down / 24 bars),
purged K-fold with a 24-bar embargo, SHAP feature pruning, LightGBM + CatBoost stacked into a LogisticRegression, ONNX export, and the EA loading the
model with OnnxCreate / OnnxRun at every M15 bar close - entering only when P(upper barrier) > 0.75 (SELL: P(lower) > 0.75). This entry is the MQL5 side;
the Python side (features, labels, CV, training, export, the page) lives in `monitor/saad_view/mlx/`.

- **`mt5/MlxFeatures.mqh` (new):** the 85 per-bar features of `mlx/FEATURE_SPEC.md` from the chart's M15 candles - `iATR(14)` (MT5's ATR is an SMA of the
  true range = the tester's `D["atr"]`), `iADX(14)` main / +DI / -DI (MT5's EMA form = `D["adx"]`), `iMA` EMAs 8-256 and 20 - one code path for the EA and
  the exporter: `MlxFeatures(sym, shift, f[])`, `MlxNames[]`, `MlxIndex(name)`, `MlxLoad` / `MlxCompute` for whole series. The spec's table has 85 columns
  (its text says 86); both sides align BY NAME and `MLX_N` is the width. Where the spec left room, the conventions are the ones `mlx/features.py`
  documents: since_hi20 / since_lo20 ties to the most recent bar, pivots with ties (the most recent, age <= 100), IB = the first 4 bars of hour 10-14 /
  15+ (completed = 4 closed), "previous date" = the last trading day, Asia = today's hours 0-7 so far (0.5 before), ranges floored at 1e-6.
- **`mt5/MlxExport.mq5` (new, trades nothing):** `InpMode` 0 = at start dump the chart's history (time = unix server seconds of the bar's open, the 85
  features, then h1,l1,c1 .. h48,l48,c48 of the next 48 bars; bars 600 .. the last one with 48 closed bars after it; retries each second until the
  indicators answer), 1 = stream every closed bar (features file + a bars file with time,O,H,L,C), 2 = the dump at the end of a tester pass (OnTester /
  OnDeinit - the tester has little history before its start date). Files `mlx_features_<symbol><tag>.csv` / `mlx_bars_<symbol><tag>.csv` in MQL5\Files;
  `InpCommon` = Common Files instead (found today: the tester wipes its agent's MQL5\Files when the next pass starts - the mode-1 file was gone).
  Tester: `Expert=MlxExport Symbol=XAUUSD_BB Period=M15 InpMode=1 InpCommon=true` - 1,923 rows for Sep 2026 in 24 s.
- **EA v1.39:** `InpMlFilter` (false), `InpMlThresh` (0.75), `InpMlDir` ("MLX": MQL5\Files\MLX first, then Common Files\MLX - the tester's agent sees only
  Common Files), `InpMlLog` (false: one row per M15 candle with P(down) / P(none) / P(up) + the base probabilities to Common Files `mlx_probs_<symbol>.csv`).
  `MlInit()` at OnInit: meta.json (kept names -> columns, the scaler, meta_coef 3 x 3n, meta_intercept 3, classes [-1, 0, 1], base_names), `base_<k>.onnx`
  via `OnnxCreateFromBuffer`, `OnnxSetInputShape` [1, n], then a zero-vector probe picks the output form (label + [1,3] - skl2onnx / onnxmltools with
  zipmap off - or label + [3], [1,3], [3]); anything missing or refused = `INIT_FAILED` with the reason printed. `MlBar()` at every new bar: the features
  of the last closed M15 candle -> keep + scale -> OnnxRun each base -> stacked in base order -> softmax(meta_coef * p + meta_intercept), cached per candle.
  The gate sits in `DoEntry` after the range-box and microstructure gates and before the stand-aside ghost: `SKIP: ML: P(up) 0.312 not above 0.75`
  (`g_skipMl`; a candle without a probability is skipped too, `g_mlNoP`; both in the OnDeinit summary). Off, nothing on the trading path runs - v1.38
  byte for byte. The trade comment stays "Saad15 v1.34" (it has not moved since v1.34).
- `Saad_strategy_15min_view.mq5` regenerated by `make_view_ea.py` (v1.39 + the export). `#include "MlxFeatures.mqh"`: the .mqh must sit beside the EA in a
  rig's `MQL5\Experts` (copied to axi4; the other rigs need it before they compile v1.39 or the view EA).
- **Compiled** rig axi4 (MT5 build 6249) 2026-11-01: MlxExport, Saad_strategy_15min, Saad_strategy_15min_view - 0 errors, 0 warnings each.
- **Self-test (rig axi4, XAUUSD_BB M15, Sep 2026, a throw-away HistGradientBoosting + XGBoost -> LogisticRegression on 21 features in Common
  Files\MLX_test):** both ONNX models load (form 2 = label + probabilities [1,3]), the gate is active (36 entries skipped at a 0.40 test threshold, 0
  candles without a probability). Parity EA vs Python (onnxruntime and sklearn on the exporter's own features, all 1,923 candles): max |P difference| 1.3e-6 (the log prints 6 decimals), no candle off by more than 1e-4; the exporter's c0_* / hour / minute / dow re-derived from its bars file agree to 5e-9.
- Python packaging note for the training side: skl2onnx 1.20 + onnx 1.23 fail on tree models ("False has type bool, but expected int":
  TreeEnsembleClassifier's nodes_missing_value_tracks_true) - casting bools to ints in `onnx.helper.make_attribute` fixes it; onnxmltools' XGBoost
  converter wants its own FloatTensorType and an int target_opset.
- Not done here: the real model (the Python side trains it), the MT5 test of the gate on 2023-2026 (LOYO models), the per-feature parity of the exporter
  against `mlx/features.py` (the parity agent). Every Python number is a hypothesis - only MT5's Strategy Tester promotes.

## Saad_strategy_15min v1.38 (2026-10-28) — microstructure gates: DTW, synthetic VPIN, Gaussian HMM (all off by default)

Zee: *"do the following, while these are hard things to implement, maybe takes hours. i still want you to implement this fully and test it in the MT5 strategy tester on whether it can improve our strategy"*

- `InpMicroDtw` / `InpDtwThresh` / `InpDtwK` / `InpDtwFile`: the mid-price path of the 15 minutes before the entry (32 steps, turned the trade's way, scaled 0-1) vs 1,290 training paths (DTW, band 4); skip when at least X of the K nearest lost.
- `InpMicroVpin` / `InpVpinMin` / `InpVpinFlow`: tick test on the last 25,000 ticks, 50 buckets of 500; skip when VPIN >= min AND the last 10 buckets' flow runs against the trade.
- `InpMicroHmm` / `InpHmmThresh` / `InpHmmFile`: Gaussian HMM (diagonal) on M15 candles (log return, log tick-volatility, EMA dispersion / ATR), forward filter only, always on M15 whatever the chart; skip when P(toxic) > threshold.
- `InpMicroLog`: every entry's scores to Common Files `saad_micro_log.csv`. Models trained on 2023-2025 only by `monitor/saad_view/research/micro.py` + `micro_export.py`.
- Parity EA vs Python (300 entries): VPIN 0.998, flow 0.999, HMM 1.000, DTW 0.89.
- `TvBox_kelt_B/S`, `TvBox_va_B/S`, `TvBox_vwap_B/S`, `TvBox_asia_B/S`, `TvBox_ib_B/S`: the Turtle TV range-box families (Keltner, value area, daily VWAP, Asian range, Initial Balance) as entry masks, same definitions as `monitor/saad_view/rbox.py` (parity: same box for 100% of 604 entries). Defaults are all-ticked strings - never empty: an empty input makes MT5's tester reuse the previous run's value (found today: box masks leaked between runs). `axi_rig.run` now never sends an empty value.
- **CLEAN RECEIPTS (MT5, M15 chart, Blueberry ticks 2023 - Oct 17 2026; 2023-25 on the new custom symbol XAUUSD_BB3, `mt5/BbTickLoad.mq5` + `monitor/strategy_lab/bb3_install.py`; `research/mt5_years.py`):** the 93.8% save **+$254,763, 93.89%** (tester +$264,191, 93.8%). Save 15-00-01 WR 96.6 robust **+$229,568, 96.53%** (random delay +$216,540, 95.95%); 15-00-02 WR 96.4 robust from base **+$229,253, 96.32%** (random +$220,231, 95.84%); 13-00-03 +$233,301, 96.02%; 13-00-02 +$222,254, 95.80%; 13-00-01 +$215,742, 94.63%. Gates on M15 do NOT help: VPIN +$245,353 (−$9k), DTW +$239,727, HMM4 +$156,610.
- Older receipts, **M1 chart** (the Dexter's Lab MT5 button paired MT5 with the 1-minute data - a different strategy for these M15-tuned settings): no gate −$4,101 (none) / −$18,331 (random delay). **VPIN 0.081 / 0.05: +$14,978 (none) / +$15,420 (random)**, WR +0.5 / +1.6 pts, DD 28.8% / 30.2%. HMM4 0.75: +$17,049, 523 trades, DD 19.7%. HMM3 0.75: +$9,207. DTW 20%: +$6,121; 15%: −$1,313. One year only - small enough to be luck; the Python screen of the VPIN gate said −$5.8k for 2026.

## Saad_strategy_15min v1.37 (2026-10-28) — ER sizing and session hours (off by default)

- `InpErSize` / `InpErSizeLook` / `InpErLo` / `InpErLotsLo` / `InpErHi` / `InpErLotsHi`: lots by the efficiency ratio of the last 16 closed candles (ER <= 0.12 → 3 lots, >= 0.21 → 0.5; thresholds from 2023-24 trades). From the Dexter's Lab cure hunt.
- `InpHours`: 24 broker hours of the ENTRY, 1 = trade (Turtle TV range-boxes page "Session hours"; the tester has the same filter).
- **Receipts (MT5 2026, same save):** ER sizing +$1,200 (none) / −$12,560 (random) vs −$4,101 / −$18,331 - the tester's gain did not survive, worst loss −$8k. Barbell 20/40 without breakeven (existing inputs) +$33,097 / +$3,867.

## Saad_strategy_15min v1.36 (2026-10-27) — probe entry (off by default)

Zee: *"what if we could take a small 0.01 probe trade ->  if the trade fails we loose little -> if the trade is going in our direction (crosses above the entry from below OR goes in our direction from start) -> we increase the lotsize only then to 2 lots"*

- New inputs `InpProbeMode` (0 off · 1 add when price moves `InpProbeUsd` our way · 2 add after a dip of `InpProbeDipUsd` and a return to `InpProbeUsd`), `InpProbeLots` (0.01), `InpProbeUsd` (0.5), `InpProbeDipUsd` (2). Defaults: off, so the EA trades as v1.35.
- `ProbeTick()` runs each tick before `ManageTick()`. Netting: one more order on the same position. Hedging: the probe is swapped for one position of the full size with the same stop / TP, so every exit still manages one ticket (MT5's trade count includes the swapped probes).
- Turtle TV: engine `sim_full` step 0 of the tick loop (weighted entry), Risk Manager card "01 · Probe entry" (sliders, auto-tune, Apply to the loaded setting, Verify in MT5), `probe.py`, `/api/probe_eval`, `/api/probe_tune`.
- **Receipt (MT5, Jan–Oct 2026, M1, no delay, r20261027_235528)** on save 2026-10-25 05-58-25, mode 1, 0.01 lot, +$0.50: **+$21,471** (PF 1.08) vs −$4,101 without; worst −$5,293 (unchanged); DD $48.9k (31.7%). Tester said +$482 vs −$1,749: same direction, smaller. Not yet tested with random delay.

---

## Saad_strategy_15min v1.35 (2026-10-22) — a refused order is never silent

Ordered by Zee in the session, after the tester-vs-MT5 audit (approval to proceed with the EA update and version bump). The audit found
that the MT5 run r20261022_091133 (2026, M1, 100,000 deposit, 2 lots, all daily limits off) took 19,360 setups but only 1,844 entries. Its journal: from 19 Mar
2026 09:04 the account had no free margin (balance 2,050.10, FreeMargin -200.18 on 20 Mar) and every `market sell 2 XAUUSD_BB` failed "not enough money". The
EA's `if (!ok) return;` after `trade.Buy`/`trade.Sell` dropped those orders without a word, so the setups kept logging while no trade was placed.

**The change:** on a refused order, print `[ORDER REJECTED] symbol side lots | Retcode | Comment | Free margin` (always, not behind the log switch) and return.
Trading is identical to v1.34: no entry rule, stop, target or size changed.

**Why it matters:** a tester run that cannot place orders looks alive in the journal (setups, skips and busy counters keep counting). Without this line the
failure reads as "the rules found nothing". The tester has no margin model and kept trading through the same period, so the two engines disagreed for a reason
no counter showed.

**Compiled** on rig `C:\mt5_rig_axi7` 2026-10-22 09:18, 0 errors, 0 warnings. Not attached to any account. Commit not yet made.

---

## Saad_strategy_15min v1.34 (2026-10-22) — InpXEntryWait: act like the tester in the entry minute

Zee, checking his 1-minute Exit Lab exit: *"i think instead of changing the tester you can change the EA to fix the EA to respond just like the tester"*. New
`InpXEntryWait` (default false = v1.31): in exit modes 1-2 the next-EMA touch also waits out the entry minute, as the Turtle TV Tester does (only the broker
stop / TP act in that minute). MT5, Zee's M1 exit (2026, M1, no delay): off -$97,969, 2,297 trades, WR 42.7% (r20261022_024353); on -$90,593, 2,773 trades,
WR 36.5% (r20261022_025401). The same day the TESTER got a real fix (sim_full.py): a dip entry (InpEntryMode 1) was filled at the minute's best price instead
of at the dip level - entries now match MT5 to a median $0.01 (was $0.42); on M1 this exit's tester result fell from +$1.26M to +$0.53M. The rest of the gap:
tick-by-tick trails / locks a few cents behind the price - MT5 sees every tick, the tester four prices a minute.

---

## Saad_strategy_15min_v133 v1.33 (2026-10-21) — Zee's 94% save as an EA

Zee: *"jaan can u make this the compiled EA please ... i've tried loss cutting its not helping right now.. let's use the setting above"*. v1.31 with the save
2026-10-21 07-53-45 as defaults (stop $25 from the entry, Exit Lab $17 target / EMA-cross exit in profit, day loss $250 / target $2,000), magic 88319.
MT5 receipt (r20261021_072342, Blueberry 2026, no delay, 2 lots): 94.2% WR, 513 trades, +$60,654, PF 1.42, DD $17,979; avg win $426, avg loss -$4,837,
worst -$5,600, break-even WR 91.9% (margin 2.3 pts). Turtle TV 4 years: 1,877 trades, 94.8%, +$255,632. Compiled and copied to the Blueberry terminal.

---

## Saad_strategy_15min_v132_night v1.32 (2026-10-21) — the 90% setting for an overnight Blueberry test

Zee: *"make a compiled EA i can attach that in blueberry MT5 and sleep"*. A copy of v1.31 whose defaults are Zee's Exit Lab save with the stop $15 from the entry
(make_ea_from_settings.py, magic 88318). MT5 receipt (run r20261021_051938, Blueberry 2026, no delay, 2 lots): 90.7% WR, 443 trades, +$50,033, PF 1.41, DD $9,350;
avg win $431 vs avg loss -$3,010, break-even WR 87.5%. A 10-step search for a better 90%+ setting raised the 2023-24 margin 4.7 -> 6.8 pts but the 2025-26 margin
fell 3.7 -> 2.1 (fitting): this save stays the pick. Compiled and copied to the Blueberry terminal's Experts.

---

## Saad_strategy_15min v1.31 (2026-10-21) — three loss cutters

Zee: *"i want you to add a mode which helps reduce loss ... make it the most intelligent loss cutter possible"*. New Exit Lab inputs (exit modes 1-2, all off = v1.30):
`InpXLossCap` - the stop never further than $X from the entry (the tighter of the setup's stop and this; applied before the stand-aside ghost and the sizing);
`InpXLpR` / `InpXLpFrac` - close a share when the trade is InpXLpR R in loss (only where that level comes before the stop; not in the entry minute);
`InpXDecayBars` / `InpXDecayR` - after N candles the stop tightens to entry + InpXDecayR R (out at once if the price is already beyond). Mirrored in
`monitor/saad_view/sim_full.py`; `exitlab_regress.py` ALL IDENTICAL; `losslab_check.py` engine checks pass. The Turtle TV loss cutter (✂️ in the Exit Research Lab) proposes them from the trades.

**MT5 receipts** (Blueberry XAUUSD_BB, Jan 1 - Oct 17 2026, no delay, 2 lots, v1.27 defaults; runs r20261021_071053 ... _071644), MT5 vs tester:
all off +$242,911 / 198 (= v1.30); cap $1000 (never binds) identical; cap $10 +$224,981 / 202 vs +$238,493 / 201 (every stop exactly $10 away; the worst loss
-$5,374 is the Sep 11 12:30 news spike that jumped $26.87 through the stop in one second - the tester fills inside-minute gaps at the stop);
cut 50% at -0.5R +$171,731 / 198 vs +$187,352 / 198; decay 4 candles -> breakeven +$165,873 / 199 vs +$178,937 / 199; decay 8 -> -0.5R +$242,981 / 198 vs +$254,076.
Same trades in both; tester 4-8% high. On v1.27's defaults every cutter lowers the average loss AND the win rate and none beats off - tools, not defaults.

---

## Saad_strategy_15min v1.30 (2026-10-21) — the Exit Lab inside the EA

Zee: *"we don't need to treat Exit lab's exits differently -> they can be saved and applied like normal settings"*. Every Turtle TV Exit Lab building block is now an
EA input (`InpX*`, 27, all off): `XTick` (partials, the lab target, breakeven / lock ladder, $ / ATR / keep-% trails - after the entry minute) and `XBar` (the
fallback with buffer / N closes, close-based exits, EMA / candle / N-candle / swing trails, time, no-progress, ADX, Friday), for exit modes 1-2, the same rules as
`monitor/saad_view/sim_full.py` (the tester reads the same inputs: `sim_full.lab_from_inputs`). Also fixed: `SyncPos` gave a position adopted after a restart in
exit mode 1 the v1.23 exits; it now picks the next EMA beyond the entry like `DoEntry`.

**MT5 receipts** (Blueberry XAUUSD_BB, Jan 1 - Oct 17 2026, no delay, 2 lots; runs r20261021_020326 ... _020802): all off +$242,911 / 198 trades (= v1.29);
fallback 3 closes +$186,409 / 187 (tester +$201,642 / 187); 2R target + BE at 1R +$74,095 / 174 (tester +$89,350 / 177); trail 2 ATR from +1R +$148,439 / 204
(+$152,556 / 204); half at 1R + BE +$144,408, 265 deals = 198 trades + 67 partial closes (+$150,804); out after 16 candles +$194,401 / 202 (+$205,028 / 202).
The tester reads 2-8% high, as before. On v1.27's defaults none of these beats the default exit on 2026 - the Exit Lab's gains were on other settings / 4 years.
Second batch, the rest of the blocks (runs r20261021_021141 ... _021817, MT5 vs tester, trades): opposite-signal exit +$61,980 / 210 vs +$70,836 / 210;
no target + 10-candle trail +$154,424 / 171 vs +$165,533 / 171; swing trail +$250,824 / 201 vs +$262,243 / 201; lock ladder 1R + $5 trail from 1R
+$76,028 / 208 vs +$67,356 / 208 (MT5 higher: the tester reads tick trails pessimistically); no progress 8 + ADX 20 +$203,680 / 201 vs +$214,388 / 201;
2 ATR target + thirds +$71,772 (283 deals incl. partials) vs +$86,275 / 184 trades; fallback 0.25 ATR buffer +$201,666 / 190 vs +$210,974 / 190;
3 candles against + keep 50% from 1R + Friday 21h +$80,517 / 208 vs +$82,245 / 208. Every block: the same trades in MT5 and the tester.

---

## Saad_strategy_15min v1.29 (2026-10-20) — fix: a stand-aside that never ended under the v1.23 exits

Found while building the Turtle TV Exit Lab: in the Turtle TV Tester on Blueberry's 4 years, exit mode 0 with Zee's range boxes + stand-aside
stopped trading on Oct 13 2023 for good (MT5's rig only has 2026 ticks; the EA's share is from its code - the same rule - and the matching 2026 run). Cause (the EA and the tester alike): `GhostTick` ends a v1.23-exit ghost at its stop or at TP1, but a LONG ghost with no
target (`g_gNoTp`: the exit EMA below the entry, no resistance) has no TP1 - in a rally it never hits its stop, never ends, and
`g_gSide != 0` blocks every new setup.

- `GhostBar`: a no-target LONG ghost under the v1.23 exits also ends on a candle close below its exit EMA (`g_gExitE`), as the real trade
  closes ("closed below %d EMA"). Mirrored in `monitor/saad_view/sim_full.py` (ghost close-back).
- Exit modes 1-2 (the default) are untouched. `monitor/saad_view/exitlab_regress.py`: 14 of 15 tester configs identical trade for trade;
  the 15th is exit mode 0 + stand-aside, the case fixed (2026: 169 -> 181 trades).
- **MT5 receipts** (Blueberry XAUUSD_BB M15, Jan 1 - Oct 17 2026, no delay, $100k, 2 lots): defaults +$242,911 · PF 2.67 · 198 trades ·
  DD $28,320 (= v1.27/v1.28 to the dollar, run r20261020_224158); exit mode 0 + stand-aside +$121,836 · PF 1.76 (r20261020_224303)
  vs Turtle TV +$122,999.

---

## Saad_strategy_15min v1.28 (2026-10-20) — v1.27 + "skip if the candle touches both EMAs" (off)

Zee: *"is there a setting called: Skip setup if pinbar/maribuzu/setup candle touches both EMAs .."* then *"yes add it"*.
There was none (InpLongRule 2 / InpShortLine 2 mean EITHER EMA is fine; InpLongExitAbove is longs only).

- New `InpSkipBothEma` (default **false**): in `DetectSetup`, after the EMAs are read, a candle whose range (± `InpTouchPips`) holds both EMAs is skipped.
- Off = v1.27 trade for trade. Turtle TV (`sim_full.py`, `F_BOTH`) mirrors it; it is in the optimizer's Entries survey.
- **MT5 receipts** (Blueberry XAUUSD_BB M15, Jan 1 - Oct 17 2026, random delay, $100k, 2 lots, runs r20261020_211212 / _211322):
  off +$241,077 · PF 2.68 · 198 trades · DD $28,320 — on +$92,348 · PF 1.97 · 138 trades · DD $22,098 (losing streak 9 -> 4).
  Turtle TV predicted 198 / 138 trades exactly (Python +$253k / +$100k). Higher win rate, much less money: **keep it off.**

---

## Saad_strategy_15min_view (2026-10-20) — TOOL: v1.27 + an export, the engine of Turtle TV

Zee: *"i want to build a tradingview's copy web app which can show the entire year's candles and my MT5 EA's code applied to the candles"* ·
*"yes, do your best"* · *"i make a settings change on tradingview -> our tradingview call it "turtle tv" picks up the new settings ... export to
MT5 button ... publishes the result below the chart on turtle tv"* · *"make TV generate a json turtle can read, and turtle export a json the
mt5 EA maker can read"*

- `mt5/Saad_strategy_15min_view.mq5`, magic **88316**. **TOOL, never attach** (Strategy Tester only).
  - Generated from v1.27 VERBATIM by `monitor/saad_view/make_view_ea.py`; re-run it after any change to Saad_strategy_15min.
  - Adds only `InpExport` / `InpExportTag`, which write every closed candle (OHLC, the EA's own EMAs, ADX, ATR) and every decision to
    `Common\Files`: setup, skip + reason, entry, exit + reason, stand-aside ghost start / end with its would-have price.
- **Trading identical:** Blueberry Jan 1 – Oct 17, no delay, **+$242,911, PF 2.67, 198 trades, DD $28,320**.
- Later the same day: `InpExportM1` (off by default) also writes every 1-minute candle with its spread, the Turtle TV Tester's data. The run with it on traded identically (+$242,911, 198 trades). That's v1.27's own run on
  the same data to the dollar. Random delay: +$250,031, PF 2.81, 197 trades. A year takes 45–60 s.
- **Turtle TV** (`monitor/saad_view/`, http://127.0.0.1:8773, start with `start_turtle_tv.bat`, see its README):
  - the whole year's candles with MT5's trades, drawn with TradingView's open-source Lightweight Charts 5.0.9;
  - the results below the chart: overview + equity, months, weekdays, range boxes, list of trades, why no trade;
  - "EA settings → Run in MT5";
  - TradingView link: "take settings" / "follow TradingView" read the Saad indicator through the compare page's reader;
  - "Export to MT5": a `turtle-settings/1` JSON with MT5's result, plus the preset `Saad_strategy_15min_TurtleTV.set` in every MT5
    terminal that has the EA;
  - EA maker: `make_ea_from_settings.py <json> --out <name>` writes an EA whose defaults are those settings.
- **First finding: Zee's chart had drifted from v1.27.** The SELL boxes 35–40% and 80–85% were ticked: `111111110010001011110` vs
  `111111100010001001110`. Full year:
  - **no delay (same fills, so the whole difference is the two boxes):** the chart's settings +$234,389, PF 2.46, 215 trades vs
    v1.27 +$242,911, PF 2.67, 198 trades. That's **−$8.5k and −0.21 PF** for 17 more trades.
  - random delay, one run each: +$234,987, PF 2.47 vs +$250,031, PF 2.81. v1.27 alone ranges +$239k to +$253k between random-delay
    runs, so trust the no-delay pair.

## Saad_strategy_15min_tvbars v1.00 (2026-10-20) — TEST: v1.27 on the TradingView chart's own candles

Zee: *"ok, make the EA read TradingView's own candles, and give me MT5 result for Aug,Sept, Oct"* (after *"we dont want matching to the cent, we want matching winrates"*).

- New file `mt5/Saad_strategy_15min_tvbars.mq5`, magic **88309**, comment `Saad15 tvbars`. **TEST, never attach.** Generated from v1.27 by
  `monitor/strategy_lab/make_tvbars_ea.py`, so it can be rebuilt after any v1.27 change. v1.27's trading rules are untouched.
- `InpBarSource` 1: every decision comes from the chart's 15-min candles in `Common\Files\tv_bars_XAUUSD_M15.csv`.
  - The file is written by `monitor/saad_compare/tv_bars_bridge.py --export`; the bridge code comes from Saad_strategy_1min v1.39.
  - The EA follows the chart's candle clock (Monday 01:01, 01:16 …) and computes EMAs, ATR, range boxes and **ADX** from the chart's candles. ADX uses the indicator's `mtAdx()`, which is MT5's formula.
- The chart's own rules, copied:
  - no setup on a candle that closed while a trade or ghost was still open (`InpNoEntryExitBar`);
  - the stop, the risk check and the target-EMA choice use the chart's entry price (break level + 1 cent);
  - a BUY banks its EMA only while that EMA is still above the entry (`InpLongEmaAbove`);
  - "in loss" at the day close is judged against the chart's entry price.
- `InpTvVerdict`: when the two feeds disagree by cents, the chart's closed candle decides at the next open:
  - the chart broke the level and MT5 didn't → enter late;
  - MT5 broke it and the chart didn't → out;
  - the chart hit the stop or reached the target and MT5 didn't → out.
  - A stand-aside ghost is judged on the chart's candles. A close refused at the daily break is retried every 5 s.
- `InpBlindEntryBar` (diagnostic, off) mimics the chart before `InpTvStepFrom` (2026.10.12 01:01 server, the chart's first candle with 1-minute data inside):
  - no broker stop and no exit until the entry candle has closed;
  - no day-close loss check at all, because the chart's one step per candle never lands in the last 3 minutes.
  - **Never trade with it.**
- **Receipts:** XAUUSD_BB (Blueberry real ticks) M15, Aug 3 – Oct 16, **no delay** (the chart has none), $100k, 2 lots.
  - Made with `monitor/saad_compare/aug_oct_tvbars.py`; results in `why_out/aug_oct_tvbars.json` / `.out` and `aug_oct_tvbars_blind.*`.
  - Compared against the indicator's export: 57 trades, Aug 5 – Oct 16.

| Run | Aug | Sep | Oct 1–16 | Same win/loss as the chart |
|---|---|---|---|---|
| Chart (indicator) | 75% (16 trades) +$74,095 | 83% (29) +$45,726 | 92% (12) +$23,256 | – |
| v1.27 on MT5's own candles (Oct 19) | 48% | 58% | 67% | 45 of 49 shared; 24 MT5-only, 8 chart-only |
| **tvbars, real stops** | **71% (17) +$71,849** | **68% (31) +$31,805** | **83% (12) +$21,497** | **52 of 57; 0 chart-only, 3 MT5-only** |
| tvbars + `InpBlindEntryBar` (diagnostic) | 75% (16) +$73,687 | 76% (29) +$43,118 | 92% (12) +$23,039 | 55 of 57 |

  The real-stop run as a whole: +$125,428, PF 7.03, DD $9,268 (61 trades, including Aug 3–4).
- **Every remaining difference is traced.** TradingView has 1-minute data inside its candles only from Oct 11 22:01 UTC (the indicator's event-table readout; still the same on Oct 20). Before that it judges a whole candle in one step, so it can't be stopped out, or exit, inside the entry candle, and it never reaches the day-close loss check:
  - Sep 11: chart +$3,778, MT5 −$5,374 (stopped inside the entry candle).
  - Sep 25: chart +$4,428, MT5 −$2,070 (stopped inside the entry candle).
  - Oct 5: chart +$1,696, MT5 $0 (target touched 41 s after the entry, a scratch).
  - Sep 4: chart +$5, MT5 −$854. The day-close loss check shut it at 23:55 server; the stop was 4466.95, not hit.
  - Sep 30 / Oct 1 PKT, counted in September (UTC exit Sep 30): chart +$1,072, MT5 −$6. The day-close check at −1 cent against the chart's entry.
  - Knock-ons: MT5 was free earlier, so it took extra trades on Aug 24, Sep 11 and Sep 25.
  - **Oct 12–16: every trade is the same.**
- **Second, permanent difference: swap.** The indicator charges no overnight financing. In the blind run the two leftovers are swap:
  - Sep 4: +$4 on price, −$123 swap.
  - Sep 30 (a Wednesday, triple swap): −$212 on price, −$370 swap. The price part comes from the chart's 23:45 candle reaching the target 44 cents above MT5's best bid, after which the close met the daily break.
  - A small chart win held past the daily break can be an MT5 loss, also after Oct 12 and live.
- Side test, the BUY-target rule alone on v1.27, full year, MT5's own candles, random delay (`monitor/strategy_lab/tvbars_long_rule.py` → `tvbars_long_rule.json`):
  - with the rule: +$248,355 / +$244,757, PF 2.79 / 2.75;
  - control: +$246,295 / +$246,285, PF 2.76;
  - no difference, so **v1.27 stays as it is**.

## Saad_strategy_15min_v128test (2026-10-19) — TEST: two chart rules on v1.27 (ledger row added 2026-10-20)

Zee: *"No new trade on the candle that just closed a trade. … This can be copied exactly. … Choosing the target EMA when one sits right at the entry price"*

- `mt5/Saad_strategy_15min_v128test.mq5`, magic **88308**. TEST, never attach. Adds to v1.27:
  - `InpNoEntryExitBar`: no setup on a candle that closed while a trade or ghost was open;
  - `InpNxMinPips`: the target EMA must be at least N pips beyond the entry.
- Full year, random delay, 2 runs each (`monitor/strategy_lab/v128_test_rules.json`):

| Run | Net | PF |
|---|---|---|
| v1.27 | +$246,885 / +$239,177 | 2.77 / 2.66 |
| no setup on the exit candle | +$208,888 / +$204,096 | 2.70 / 2.64 (March $42k lower) |
| target EMA ≥ 5 pips | +$237,769 / +$238,151 | – |

  Neither change was shipped. The same chart-vs-EA check found **0 setting mismatches** (160 settings).

## Saad_strategy_15min_betest (2026-10-19) — TEST: breakeven / partial / fixed-target options on v1.26 (ledger row added 2026-10-20)

Zee: *"can you test a few MT5 tests to see if a breakeven policy helps us? and if partial exit at TP1 helps us? on v1.26"* · *"could'nt we do it so that if we reach +8 into profit … we close the trade at +8 profit"*

- `mt5/Saad_strategy_15min_betest.mq5`, magic **88307**. TEST, never attach. Results in `monitor/strategy_lab/s15_betest.json` and commits 03916b17 / 71240c50:
  - partials and %-breakeven: about no change;
  - breakeven at +$8: PF 2.71 but −$22k;
  - fixed +$X targets and profit locks: all cut profit hard (closing at +$8 gave +$53k).
  - The EMA target stays.

## Saad_strategy_15min v1.27 (2026-10-19) — v1.26 + nose 0.35

Zee: *"yes.. impement 2. Keep nose 0.35. It could become v1.27 = v1.26 + nose 0.35"*

- One change: `InpNoseMax` 0.20 -> **0.35** (a pin bar's short wick may be up to 35% of its range). Everything else = v1.26. The overnight
  genetic search had not searched this input; Zee found it by hand on the chart.
- Compiled on the test rig and in Zee's Blueberry terminal: 0 errors, 0 warnings.
- **Receipts** (XAUUSD_BB M15, Jan 1 - Oct 16, random delay, $100k, 2 lots; `monitor/strategy_lab/v127_release_test.json`):
  - pure defaults: **+$250,919 / +$253,195, PF 2.80 / 2.85, WR 52.9% / 54.3%, 197 trades, max DD $28,320**; only June red (-$0.5k / -$0.4k).
  - v1.26 same conditions: +$211,965 / +$210,445 / +$211,097, PF 2.51-2.54, DD $35-36k, June -$11k.
  - nose 0.25 = v1.26; 0.30 / 0.35 (x3) / 0.40 / 0.45 = +$247.3k / +$245.7-248.2k / +$243.9k / +$245.4k, PF 2.74-2.79, DD $28.3-28.7k (a plateau).
- Where the gain comes from (MT5 trade lists): ~+$24k one BUY on Mar 31 (4565 -> 4687) that only qualifies as a pin with nose > 0.25; ~+$8-9k
  a better June 25 entry (also the lower drawdown); the rest a few small extra trades. Safe (no month worse), but partly one lucky trade.
- Folder `v1.27/` (README, EA source, indicator code, the chart's v1.27 settings - applied to Zee's chart the same day).

## Saad_strategy_15min v1.26 (2026-10-19) — Zee's TradingView chart setup becomes the EA's defaults

Zee: *"ok i want you to make our chart setup PF 2.53 be the next version of saad_ea_15min.. call it v1.24"* - v1.24 / v1.25 already existed in this ledger, so this is **v1.26**.

- = Saad_strategy_15min_chart_test v1.00 (range boxes + stand-aside ghost + v1.25 exit modes) with magic 88302, the normal trade comment, and the chart's settings as defaults:
  EMA 16/32, break 3 pips, SL mode 1 (ATR x 1.6), max risk $20, chop 0, ADX >= 30, all hours, `InpExitMode` 1 (close all on the touch of the nearer EMA beyond the entry), BUY boxes `111110010100001010111`, SELL boxes `111111100010001001110`, look 7/7, `InpBandOff` 1 (stand aside), 2 lots.
- Compiled on the test rig and in Zee's Blueberry terminal (MQL5\Experts\Saad_strategy_15min.ex5): 0 errors, 0 warnings.
- **Receipt** - pure defaults (only InpLogCsv off), XAUUSD_BB M15, Jan 1 - Oct 16, random delay, $100k:
  **+$213,915, PF 2.54, WR 53.9%, 191 trades, max DD $35,172 (13.8%)**. Months: Jan +4.1k, Feb +15.7k, Mar +52.0k, Apr +28.3k, May +37.3k, **Jun -11.0k**, Jul +4.6k, Aug +63.9k, Sep +7.9k, Oct +11.0k.
  Same setup through the test copy: +$211,757 / +$209,929 (two runs). Plain v1.23, 2 lots: +$238,448, PF 1.30, 932 trades, DD $30.7k.
- Caveats: Zee tuned the chart on Aug-Oct and picked two SELL boxes from the full-year table (hindsight); Jan-Jul were never on the chart.

## Saad_strategy_15min_chart_test v1.00 (2026-10-19) — TEST copy: Zee's TradingView settings in MT5

Zee: *"can you take the current settings from tradingview and test them in MT5 on saad_ea_15min (just test, if implementation needed make a test copy)"*

- New file `mt5/Saad_strategy_15min_chart_test.mq5`, magic **88306**, TEST - never attach. = v1.25 plus what the chart used and the EA lacked:
  - the indicator's range boxes: last N CLOSED candles, 5% buckets, judged at the break level (as `Saad_strategy_1min`);
  - "stand aside while it would have run": the trade runs as a ghost (same stop, same exit, day-close-in-loss), no order, and no new setup until it ends.
  - the close-back exits (modes 1 fallback / 2) skip the entry candle's own close, as the indicator does.
- Chart settings used: EMA 16/32, break 3, ATR stop 1.6x, max risk off, chop off, ADX 30, all hours, TP1 "Next EMA beyond the entry" (InpExitMode 1), BUY boxes `111110011100001010111`, SELL `111100110010000001110`, look 7/7, stand aside, 2 lots.
- **Receipts** (`monitor/strategy_lab/s15_chart_mt5.py` -> `s15_chart_mt5.json`; XAUUSD_BB M15, Jan 1 - Oct 16, random delay, $100k, 2 lots):

| Run | Net | PF | WR | Trades | Max DD |
|---|---|---|---|---|---|
| Zee's chart (exit 1 + boxes + stand aside) | **+$228,316** | **1.92** | 51.4% | 247 | $52,950 (23%) |
| ... boxes skip instead of stand aside | +$186,448 | 1.63 | 49.3% | 285 | $55,308 (52%) |
| ... no boxes | +$148,157 | 1.28 | 46.3% | 493 | $74,884 (28%) |
| ... normal TP1 | +$100,974 | 1.64 | 53.6% | 152 | $29,336 (17%) |
| plain v1.23, 2 lots | +$250,315 | 1.32 | 45.1% | 935 | $31,338 (11%) |
| sanity: test copy all off, no delay, 1 lot | +$127,425.40 (= v1.25) | 1.33 | | 937 | |

- Chart months Jan-Jul (never on the chart, so out of sample for Zee's tuning): +$153.8k (Jan -$40.5k, Jun -$6.0k); Aug-Oct +$75.5k. v1.23: Jan-Jul +$187.4k, Aug-Oct +$63.0k.
- **Verdict:** the first chart setup that holds up in MT5 - PF 1.92 vs 1.32 and 3.5x the profit per trade - but twice v1.23's drawdown and a -$40.5k January. Not promoted; next: why January.
- **January = Jan 30 (gold crash):** two BUYs, $125.63 and $70.62 against them (the 1.6x ATR stop stretched with the candles, max risk was off), -$39,250 of January's -$40,524. Year: 9 losses with moves over $20 = -$80,500.
- **Caps** (`s15_chart_janfix.py` / `janfix2.py`, same runs, random delay, 2 lots):

| Cap | Net | PF | WR | Trades | Max DD | Red months |
|---|---|---|---|---|---|---|
| none (the chart) | +$228,316 | 1.92 | 51.4% | 247 | $52,950 (23%) | Jan -40.5k, Jun |
| **max risk $20** (Zee's own rule, 2026-10-17) | **+$183,124 / +$183,674** (2 runs) | **2.28** | 49.7% | 195 | **$31,826 (14%)** | **Jun -11.1k only** |
| max risk $15 | +$128,250 | 2.32 | 49.3% | 142 | $20,380 | Mar, Jul |
| max risk $25 / $30 | +$192,758 / +$190,848 | 2.08 / 2.03 | | 218 / 229 | $33.5k / $30.8k | Jan, Jun |
| ATR ceiling $10 / $15 / $20 | +$128,636 / +$183,686 / +$197,262 | 2.19 / 2.02 / 2.10 | | 153 / 216 / 228 | $22.3k / $32.8k / $29.1k | 2-3 each |
| max risk $20 + ATR ceiling $20 | +$181,392 | 2.27 | 50.8% | 195 | $32,296 | Jun |

  Max risk $20 = Zee's stated rule, not a data-mined value; it fixes January (+$2.2k), 9 of 10 months green, PF 2.28, drawdown about v1.23's ($31.3k).

## Saad_strategy_15min v1.25 (2026-10-19) — the indicator's chart-only exits as EA exit modes (OFF by default)

Zee: *"ok test it"* - the TP1 METHOD "Next EMA beyond the entry" had lifted every month (Aug-Oct) on the TradingView chart.

- `InpExitMode` (default 0 = the v1.23 exits):
  - 1 = **next EMA beyond the entry**: at the entry, the nearer EMA beyond the entry price (live EMAs); close everything when the bid (BUY) / ask (SELL) touches it. No EMA beyond the entry -> close after a candle closes back across the fast EMA.
  - 2 = **close back across the slow EMA**: no target; close after a candle closes on the wrong side of the slow EMA.
  - Modes 1-2: no partial, no breakeven, no trail, no broker TP; the first stop stays (as on the chart).
- **Receipts** (MT5, XAUUSD_BB M15, Jan 1 - Oct 16):

| Run | Net | PF | WR (trades) | Max DD | Red months |
|---|---|---|---|---|---|
| Mode 0, no delay (= v1.24) | +$127,425.40 | 1.33 | 47.1% | $14,667 | Oct |
| v1.23 settings, v1.23 exits, random delay, 1 lot | **+$121,496** | **1.31** | 45.0% | $15,305 (7%) | Oct -$1.2k |
| v1.23 settings, mode 1, random delay | +$65,670 | 1.14 | 41.8% | $40,536 (23%) | Jan, Feb, May, Jun, Sep |
| v1.23 settings, mode 2, random delay | +$127,774 | 1.34 | 26.4% | $38,430 (15%) | Feb, May, Jun, Sep, Oct |
| Zee's chart settings (EMA 15/30, ADX 30, SL 44, 2 lots), normal TP1 | +$78,124 | 1.14 | 48.4% | $66,480 (58%) | Jan, Feb, Jul, Sep |
| Zee's chart settings, mode 1 | +$158,275 | 1.28 | 44.8% | $59,936 (24%) | Jan, Jun, Jul, Sep, Oct |

- **Verdict:** the exit doubles the chart settings' profit, but the chart settings are weaker than plain v1.23 either way, and the chart's all-green Aug-Oct did not hold in MT5 (Sep -$12k, Oct -$3.4k). The chart's range boxes are not in the 15-min EA (part of the gap). **v1.23 settings + v1.23 exits stay the best MT5 result.** Not copied to any live terminal.

## Saad_strategy_15min v1.24 (2026-10-19) — optimizer inputs from the 1-min EA (all OFF by default, trades identical to v1.23)

Zee: *"i want you to run the optimizer for 15 min to saad_strategy_15min on all settings that u think made the most effect from the previous optimizer we ran on 1 min"*

- The 1-min driver analysis ranked: session hours, entry mode (sweep), ATR band, chop filter, break pips, ADX, Fibonacci TP, cost gate, higher-timeframe EMA, ATR stop, EMAs.
  - v1.23 already has: session hours, entry mode, chop filter, break pips, HTF trend, ATR stop, EMAs.
- v1.24 adds the rest that fit this EA, copied from Saad_strategy_1min v1.39:
  - `InpAtrMinUsd` / `InpAtrMaxUsd`: trade only when ATR(14) of the last closed candle is inside the band.
  - `InpAdxMin` / `InpAdxPeriod`: trade only when ADX is at least X.
  - `OnTester` with `InpOptScore` / `InpOptMinTrades` (score 5 = profit factor, 0 below the trade minimum), so the optimizer cannot crown a 5-trade pass.
- **Not ported:** Fibonacci TP and the cost gate. This EA's TP1 (the other EMA for a BUY, the last swing low for a SELL) is what v1.23 earns on; a TP mode would be a rewrite.
- **Receipt:** v1.23 and v1.24 with defaults, Blueberry XAUUSD_BB M15, Jan 1 – Oct 16, no delay, 1 lot: **+$127,425.40, 1,257 deals, PF 1.33, DD $14,667 on both**.
- Not copied to any live terminal.

## Saad_strategy_1min v1.37 - v1.39 (2026-10-18) — optimizer scores, exit quick pick, spread / slippage defenses (all OFF by default)

Zee: *"work and keep working on the goal until you have a working EA on 1 min timeframe"* · Task 8: *"start coding defenses against broker spread and execution slippage"*

- **v1.37:** `InpHtfIdx` (trend-alignment timeframe as one index, for the optimizer); `InpOptScore` 5 = profit factor, 0 below `InpOptMinTrades`.
- **v1.38:** `InpExitPreset` 0-8 = the indicator's new "EXIT · quick pick" (normal / fixed $1-$5 close-all / Fib 161.8-200 close-all / partial half +$2 trail $2).
- **v1.39 defenses:**
  - `InpCostGateX`: skip when the TP1 runway is under X x the live spread.
  - `InpHardTp`: BUYs send TP1 to the broker when the share is 1.0.
  - `InpAdxPeriod` / `InpAdxMin`: ADX gate.
  - `InpAtrMinUsd` / `InpAtrMaxUsd`: volatility band.
  - `InpEntryMode` 3: bar-open entry after a candle CLOSES beyond the break level. A fix in the same version: it had expired before its check.
- **Indicator:**
  - The EXIT LAB is its own panel (bottom left): sorted best first, with max drawdown, change vs the current exits, BUY / SELL net, and a star on one-click exits.
  - New `xPick` quick pick, mapped to `InpExitPreset` on the compare page.
- **Receipts** (XAUUSD_BB M1, random delay; all defenses, EMA 8/13, ATR 2.5 stop, Fib 200 close-all + hard TP, cost gate 3x, ADX 20, server hours 10-20):
  - PF 0.92, WR 67.5%; the $100k account was gone by March.
  - With bar-open entries, Jan-Mar: PF 0.85.
  - A genetic search over all defenses at once (learn Jan-Jun, forward Jul-Oct) is running: `monitor/strategy_lab/saad_m1_defended_search.py`.

## Saad_strategy_1min v1.36 (2026-10-18) — the chart's cool-down after an exit

Zee: *"can you add the cool down rule to the EA?"*

- `InpCoolN` / `InpCoolDir` / `InpCoolWinOnly` = the indicator's "No new trade for N candles after a trade closes", "...blocks" (Same / Both directions) and "...only after a WINNING exit".
  - Judged on the candles since the exit candle, before the range pause, as the indicator does. A re-entry skips it, as on the chart.
  - The compare page now passes `coolN` / `coolDir` / `coolWin` to the EA. It is no longer a chart-only rule.
- **Receipts** (Zee's 1-min chart of 18 Oct, cool-down 1 candle, same direction; XAUUSD_BB M1, full year, random delay):
  - 1,226 trades blocked.
  - -$1,030,741 (WR 51.2%, PF 0.87) vs -$1,198,073 (WR 53.2%, PF 0.85) without it.
  - Jan +$50.5k and Oct +$16.8k; the other 8 months red.

## Saad_strategy_1min v1.34 - v1.35 (2026-10-18) — one fixed target input; re-entry after a stop-out (off by default)

- **v1.34:** `InpTpFixUsd` (> 0) sets the same fixed $ TP1 for BUY and SELL, one input the optimizer can sweep.
- **v1.35:** `InpReEntry` / `InpReEntryBars`. Zee: *"When the market again crosses our entry price reverting from the stop loss point to our original point -> we initiate our original setup at X again"*.
  - A trade closed by its ORIGINAL stop (not breakeven, trail or cut, and not itself a re-entry) re-arms the same setup (candle high/low, exit EMA).
  - It re-enters when the bid breaks back through the setup's break level within N candles, skipping the range / pause / cool-down filters.
  - It waits while another setup is pending, the same rule as the indicator.
  - The indicator has the same feature as its last two inputs (`reOn`, `reBars`).
- **Receipts** (v1.30 defaults, XAUUSD_BB M15, full year, no delay):

| Run | Net | WR | PF | Re-entries |
|---|---|---|---|---|
| Off | +$110,551 | 82.2% | 1.74 | - |
| 2 h window | +$108,968 | 82.0% | 1.68 | 45 stop-outs armed, 8 taken |
| 6 h window | +$109,806 | 82.2% | 1.67 | 17 taken |

  - Price rarely came back through the entry after a stop. Those re-entries about broke even.
  - These runs used the first trigger (the fill price X); v1.35 now uses the break level, like the chart.

## Saad_strategy_1min v1.33 (2026-10-18) — intraday range learning (off by default)

Zee: *"as the day starts: we take trades -> as soon as we've taken trades on all ranges -> turn off the ranges that lost and turn on the ones that won.. on each 1 minute candle we optimize the range based on TODAY's data"*

- `InpAdaptToday`: every day starts with all boxes ON. After every closed trade the boxes are rebuilt from today's trades only: a box losing today goes OFF; a box winning, or with fewer than `InpAdaptMinTrades` trades today, stays ON.
- **Receipts** (XAUUSD_BB M1, Jan 1 - Oct 16, no delay, Zee's 1-min settings):

| Judge a box after | Net | WR | PF |
|---|---|---|---|
| 1 trade | -$392,403 | 63.4% | 0.84 |
| 2 trades | -$470,198 | 63.2% | 0.83 |
| 3 trades | -$494,634 | 63.5% | 0.85 |
| (fixed, all ON) | -$642,586 | 63.6% | 0.85 |

  - A box losing this morning does no worse this afternoon than one that won.

## Saad_strategy_1min v1.32 (2026-10-18) — self-tuning range boxes, weekly or daily (off by default)

Zee: *"calculate a new range every week and from that range execute the next week ... for each week we remove the failing ranges and keep the winning ranges"* · *"also include a test where we finetune the range everyday"*

- `InpAdaptWeeks` (rebuild every Monday from the last N weeks) / `InpAdaptDays` (rebuild every day from the last N days).
  - Every closed trade is recorded with its range box (BUY / SELL apart) and its net.
  - A box that lost money in the look-back is OFF for the next period.
  - A box with fewer than `InpAdaptMinTrades` (3) trades stays ON, so a switched-off box gets a fresh chance once its trades age out.
- **Receipts** (XAUUSD_BB M1, Jan 1 - Oct 16, no delay, Zee's 1-min chart settings, all boxes as the start):

| Boxes | Net | WR | PF | Trades |
|---|---|---|---|---|
| fixed, all ON | -$642,586 | 63.6% | 0.85 | 24,138 |
| weekly, 1 week | -$467,132 | 63.5% | 0.84 | 16,424 |
| weekly, 2 weeks | -$419,646 | 63.2% | 0.82 | 13,230 |
| weekly, 4 weeks | -$279,941 | 63.7% | 0.84 | 10,195 |
| daily, 1 day | -$533,118 | 63.3% | 0.85 | 19,527 |
| daily, 3 days | -$447,881 | 62.9% | 0.83 | 14,370 |
| daily, 5 days | -$345,252 | 63.7% | 0.85 | 13,244 |

  - Every version loses less only because it takes fewer trades. WR and PF stay the same and no month turns green.
  - Last week's (or yesterday's) good ranges do not predict the next week's (or day's).

## Saad_strategy_1min v1.31 (2026-10-18) — optimizer score 4: trade win rate, always (no trading change)

- `InpOptScore` 4 returns the win rate of whole trades even for a losing setting, so an optimization shows win rate (Result) and money (Profit) side by side.
- **1-min EMA grid** (fast 2-8 x slow 4-12, XAUUSD_BB M1, Jan 1 - Oct 16, no delay, Zee's 1-min chart settings) - all 35 lose:

| Chart settings | WR | Net | PF |
|---|---|---|---|
| ATR stop, Fibonacci TP1 | 67-68% | -$349k to -$574k | 0.85-0.87 |
| Fixed $0.50 TP1, 13-pip stop | 77-78% | -$627k to -$889k | 0.81-0.83 |

  - The EMAs move the win rate by under 1 point. 8/8-8/12 lose least because they take fewer trades.

## Saad_strategy_1min v1.30 (2026-10-18) — no chart-candle file: MT5's own candles instead of refusing to start

- Zee's Blueberry tester run of v1.29 (all defaults, `InpBarSource` 1) stopped at once with "OnInit returns non-zero code 1". `tv_bars_XAUUSD_M15.csv` had been deleted because a VANTAGE export was mixed into it.
- The EA now warns and trades on MT5's own candles. Live, it reads the bridge's file again once that file appears.
- Check: pure defaults, XAUUSD_BB M15, Jan 1 - Oct 16, random delay, $100k:
  - +$109,772, WR 83.5%, PF 1.72, DD $12.2k (7.3%), 334 trades.
  - Apr -$0.4k, Jul +$0.1k, every other month green.

## Saad_strategy_1min v1.29 (2026-10-18) — ATR stop 2.5x + TP1 10 pips early: every month green in MT5 (15 min)

Zee: *"what we want is a set of rules (a set of settings) that is robust enough to survive bad months and good months"* · *"THINK hard on what the fundamentals of the strategy are"*

- **v1.28:** `InpOptScore` 3 = the worst month's net (+5% of the total), for a robust optimizer score.
- **Fundamentals found:** on the same Blueberry ticks, a random entry with the same stop/target geometry wins the same share.
  - 1 min: random 85.5% vs Saad 70.5%, both losing; break-even needs ~91% with a $0.77 target and $6.44 stop.
  - 15 min: random 73.9% / +$0.40 a trade vs Saad 73.8% / **+$190 a trade**.
  - Win rate is the geometry; the Saad 15-min ENTRY carries the edge. 1 min has none.
- **v1.29 defaults:** `InpSlMode` 1, `InpSlAtrMult` 2.5 (the stop scales with volatility instead of a fixed 36 pips), `InpLongTpPips` / `InpShortTpPips` 10 (TP1 just before the EMA / support).
- **Receipts** (XAUUSD_BB M15, Zee's 15-min settings, random delay, $100k):

| Run | Net | WR | PF | Max DD | Months |
|---|---|---|---|---|---|
| Full year | +$106,855 | 81.9% | 1.71 | $12.4k (8%) | 9 of 10 green, Apr -$0.5k |
| Jan-Jun | +$56,565 | 83.6% | 2.07 | | |
| Jul-Oct (not used to choose) | +$51,301 | 80.1% | 1.52 | | |

  - The 2.0x-3.0x stop range all works. Before (fixed 36-pip stop): +$131,025, WR 75.3%, DD $29.3k (21%), June +$0.6k.
- The indicator got the same stop as its last two inputs (`iSlMode`, `iSlAtrM`).
- The bridge now refuses non-BLUEBERRY charts: a VANTAGE export had been merged into the Blueberry candle file.

## Saad_strategy_1min v1.27 (2026-10-17) — the day-close cut judged like the chart on M15

Zee: *"alone spread can't make a diff of 1100 USD ... find it out. some settings might be amiss"*

- **Cause:** "Day close: shut trades still in LOSS N minutes before the close" (`iCloseM` / `InpCloseLossMins` = 1).
  - The indicator judges it at each candle's open time (`inCloseWin`: 4:57-4:59 PM New York). On 15-min candles the last one opens at 4:45 PM, so on the chart the rule never fires.
  - The EA judged it on every tick and shut both trades at 4:57 PM:
    - Oct 5 20:02 SELL: MT5 -$810, chart +$326.
    - Oct 7 20:51 SELL: MT5 -$596, chart +$516.
- **Fix:** in chart-candle mode on M5+, the EA judges the window at the chart candle's open, the way the chart does. M1 unchanged.
- **Receipts** (BLUEBERRY 15 min, Aug 4 - Oct 16, MT5 on the chart's candles, no delay):
  - Same trade 190 of 192, same win/loss 187 of 190.
  - October: MT5 42 trades, WR 92.9%, +$34,275. Chart: 43 trades, WR 93.0%, +$35,507.
- Note for Zee: on a 15-min chart this setting does nothing; it only acts on 1-min candles.

## Saad_strategy_1min v1.26 (2026-10-17) — the 15-min mirror: chart candles on any timeframe + Zee's 15-min settings as defaults

Zee: *"Run the live EA on the chart's own 15-min candles, using the bridge that made the 1-min version match 333 of 333 trades"*

- **Defaults** = Zee's 15-min chart settings of 17 Oct (`monitor/strategy_lab/saad_snapshot_2026-10-17_zee_boxes.json`):
  - EMA 14/70, TP1 Fibonacci 161.8, SL 36, max risk $20, 95% at TP1, min TP1 10 pips, cut after 5 candles, pause 1, lookbacks 16/9, his range boxes.
  - **Attach to XAUUSD M15.** `InpBarSource` 1 = trade on the chart's candles.
- **`InpTvFile` "auto"**: `tv_bars_XAUUSD.csv` on M1, `tv_bars_XAUUSD_M15.csv` on M15. `tv_bars_bridge.py` writes the file for the chart's own timeframe; `start_tv_bars_bridge.bat` is unchanged to run.
- **Chart clock (M5 and up):** TradingView starts each week's 15-min candles at the session open (Monday 01:01, 01:16 ...) while MT5's run 01:00, 01:15. The EA saw every Monday chart candle ~14 minutes late. Its "current candle" now opens when the chart's candle closes; if the bridge goes silent live, MT5's clock takes over. M1 unchanged.
- **Receipts:** BLUEBERRY:XAUUSD 15 min, Aug 4 - Oct 16, MT5 on XAUUSD_BB with the chart's candles, no delay.
  - Chart: 192 trades, WR 78.1%, +$52,298. MT5: 198 trades, WR 76.3%, +$43,574.
  - Same trade 189 of 192, before the chart clock 166 of 192. Same win/loss on 184 of 189.
  - Most of the 5 that differ entered in the hour before the 5 pm New York close, where the real spread widens and the chart assumes $0.17.
  - 4 of the 9 MT5-only trades are Aug 3-4, before the chart's first trade.
- Same settings on MT5's own candles, random delay: Jan-Jun +$85,041 (WR 74.0%), Jul-Oct +$28,738 (WR 73.3%).

## Saad_strategy_1min v1.25 (2026-10-17) — optimizer score 2: win rate of whole trades (no trading change)

Zee: *"what we're trying to get is winrate. so that we're dead sure we're making something, even if small amount"*

- `InpOptScore` 2: OnTester returns the win rate of whole positions (TP1 partial + rest = one trade, from the deal history by position id); a losing year scores below every profitable one.
- Driver: `monitor/strategy_lab/saad_tune_all.py` (one chart setting at a time -> MT5 complete optimization -> pick -> set on the TradingView indicator). Logs: `saad_tune_log.md` (profit/drawdown pass), `saad_tune_tpwr_log.md` (Fixed $ TP/SL, win rate).
- **Receipts, M15 XAUUSD_BB, Zee's chart settings, max risk 0 (his call):** whole-year win-rate pass reached 83.2% / +$47,287 with no delay (TP1 Fixed $1.50 both sides, close 100% at TP1, SL 36 -> 60 pips).
- **The check, random delay, $100k:**

| SL | Jan-Jun | Jul-Oct |
|---|---|---|
| 60 | +$55,185, WR 79.3%, DD 47% | **-$32,695**, WR ~80%, DD 51% |
| 36 | +$29,819, WR 76.4%, DD 50% | **-$25,345**, WR ~78%, DD 47% |

  - Average loss is about 4x the average win (SL 60 Jul-Oct: -$2,555 vs +$588). Break-even needs ~81% and the real result is ~80%.
  - NOT PROMOTED.

## Saad_strategy_1min v1.24 (2026-10-17) — MT5 optimizer support (no trading change)

Zee: *"we can use the MT5's own strategy optimizer to find the best settings"* · *"the first thing i need you to optimize for is the settings for Entry position in the range"* · *"optimize specifically for the highest win rate"*

- **`OnTester()`** for OptimizationCriterion 6 (Custom max). `InpOptScore` 0 = net / max equity drawdown, 1 = win rate. A losing setting scores its loss (below every winner); fewer than `InpOptMinTrades` closed trades scores lowest.
- **`InpBoxInputs` + 42 bools `InpB00..InpB20` / `InpS00..InpS20`**: the range tick-boxes as inputs MT5 can optimise (it cannot search the `InpBandsB/S` strings). Check: Oct 11-17 identical both ways (+$26,120.40, 73.69%, 517).
- **`InpCsvName`**: the per-trade CSV under that name, also in fast tests and with `InpLogCsv` off; it now ends with `range_pct` (where the entry sat in the range).
- Runner: `monitor/strategy_lab/saad_optimize.py` (genetic, real ticks, optimise Jan-Jun, forward Jul-Oct, deposit $10M so no pass is cut short).
- **Receipts (XAUUSD_BB, Zee's chart settings, MT5 candles):**
  - "1 minute OHLC" is useless for this EA: -$2.14M / WR 51% where real ticks give -$437k / WR 71%.
  - All 42 boxes ticked, Jan 1 - Oct 17, delay 0: 29,189 trades, WR 78.3%, avg win $311 vs avg loss $1,273, net -$787k. Break-even needs 80.4%.
  - Every box has WR 75-83%. Only 6 of 42 boxes made money in both halves, fewer than chance would give.
  - Those 6 boxes alone in MT5, random delay: Jan-Jun +$16,895 (PF 1.02), Jul-Oct **-$52,918** (PF 0.88). The range filter does not carry to unseen months.

## Saad_strategy_1min v1.23 (2026-10-17) — no chart candles for a date: MT5's own candles

Zee: *"something is wrong with the 10 month run you do on the webpage. see photo. the graph for 10 months keeps going upwards! while the 10 months net says −$584,047.49"*

- **Cause:** his own 10-month test in the Blueberry terminal ran with the default `InpBarSource=1` (the chart's candles). The chart's file only starts on 11 Oct, so for Jan 1 - Oct 10 the EA had no candles and took **no trades**. The graph's dates jump from 2026.02.25 straight to 2026.10.12. Its +$33,404 was really 12-16 Oct only.
- **The page's 10-month view was right.** It runs `InpBarSource=0` (MT5's own candles). Check on XAUUSD_BB:
  - 11-17 Oct chart candles: +$37,031.
  - 11-17 Oct MT5 candles: +$26,120.
  - 1-10 Oct MT5 candles: -$28,496.
  - So the view's October (+$2,880) adds up.
- **Fix:** where no chart candles exist for a date (before the chart's first 1-min candles + warm-up, or after the file ends in the tester), the EA uses MT5's own candles (`g_useTv`). A long test now trades every month. Check: Oct 11-17 +$37,190 (unchanged); Oct 1-17 +$8,694.
- Also learned: never run manual tests on rigs axi2-axi7 while the 10-month auto-run is on. They collided ("authorization failed") and returned an empty report. Use the compare page's own copy (`rig1`).

## Saad_strategy_1min v1.11 - v1.20 (2026-10-17) — every chart trade in MT5

Zee: *"set to pause 3 and sync each trade with each other on the webpage"* · *"we want all trades to match, no questions.."*

Traced one mismatch at a time with the new tools. The indicator's debug event table (`skEx`: every setup and skip with its reason) and `monitor/saad_compare/diff_window.py` (the chart's events next to the EA's log for a time window) showed where the two first disagree each time. The causes, in the order found:

| ver | the chart does | MT5 did | fix |
|---|---|---|---|
| 1.11 | nothing inside the entry minute | took TP1 9 s after the entry | `InpWaitEntryBar` |
| 1.12 | a stop moved during a minute counts from the next minute | broker stop live at once (hit 7 s later) | `InpSlNextBar`: queue, apply at the next open (already passed = close) |
| 1.13 | judges TP1 distance / no-TP1 / support / risk at break level + 0.01 + spread | at the real fill (a Fib TP1 $0.15 away became $0.02 -> no TP1) | `enJ` / `bidJ` |
| 1.14 | its candle decides | MT5 ticks decided | `InpTvVerdict`: the chart broke and MT5 did not -> enter at the next open; MT5 broke and the chart did not -> out at the next open; the chart's candle hit the stop and MT5 did not -> out |
| 1.15 | no setup on a candle that closed with a trade open | took one | busy rule |
| 1.16 | buys at 6:00 PM New York | the broker refused ("market closed" until 6:01) | retry, `InpClosedRetryMins`; the chart now skips 4:59-6:01 PM New York (`bcOn`), and the page sets no retry |
| 1.17 | decides with its fixed spread 0.17 | live spread | `InpChartSpread`. Also: a fixed TP1 one cent below the real fill never fired (13 Oct #83 rode 6 h to -$1,146) |
| 1.18 | the level touched exactly = no break | a cent above = a range skip -> pause | the pause is undone when the chart's candle did not break |
| 1.19 | CTC + TP1 judged on the whole TP1 minute | tick by tick, CTC missed | the stop after TP1 is set at the next open from the chart's TP1 candle |
| 1.20 | stop decisions vs its own entry price | vs the fill | `EnJ()` for CTC, lock, TP1 floor, cut rules, day close. Fix: the entry line wiped the chart-break and chart-entry fields, so the v1.14 cancel had never run |

- **Result** (Zee's Blueberry terminal, real ticks, delay 0, his settings):
  - Oct 11-15: **264 of 264 chart trades are the same trade in MT5**, from 174 of 207 (stand aside) and 240 of 264 (first pause 3 run).
  - The 3 MT5-only trades are MT5 ticks crossing a level the chart's candle never crossed. The EA cannot know the chart's candle before its minute closes, so it enters and leaves at the next open (-$458).
  - 16 Oct: 67 of 69.
- **v1.21:** TP1 reached on the chart's candle but not by MT5's bid -> TP1 at the next open (16 Oct #265 / #305: the chart +$456 / +$56, MT5 had been stopped -$1,088 / -$1,138). 16 Oct now 69 of 69.
- **Per day, Oct 11-16, chart vs MT5** (Zee: *"run MT5 tests on October on the EA so we know the EA is giving same profit rates per day"*):

| day | chart trades | chart WR | chart net | MT5 trades | MT5 WR | MT5 net |
|---|---|---|---|---|---|---|
| 11 Oct | 4 | 100% | +$1,137 | 4 | 100% | +$856 |
| 12 Oct | 63 | 92% | +$8,057 | 63 | 92% | +$7,890 |
| 13 Oct | 59 | 76% | -$2,244 | 59 | 73% | -$3,042 |
| 14 Oct | 69 | 86% | +$14,662 | 70 | 83% | +$13,221 |
| 15 Oct | 69 | 83% | +$10,030 | 71 | 80% | +$8,815 |
| 16 Oct | 69 | 83% | +$8,501 | 71 | 82% | +$6,151 |
| **total** | **333** | **84%** | **+$40,143** | **338** | **82%** | **+$33,890** |

The ~$19-a-trade gap is real spread and fills, plus the 3-5 MT5-only one-minute trades.

- **v1.22 + the page's "almost same (feed diff)" tag** (Zee: *"if its a feed difference we can't circumvent -> you can say "almost same (feed diff)" on the comparison table on the webpage"*).
  - The page now runs the EA with its log on and reads each trade's exit reason (`server.ea_reasons`).
  - An MT5-only trade is tagged "almost same (feed diff)", with the reason on hover, when either:
    - the EA closed it because the chart's candle never broke the level, or
    - MT5's real broker stop closed the previous trade on MT5's price while the chart's candle had not reached it, so MT5 was free earlier.
  - v1.22 fixes the last logic one: a trade the chart's candle stopped out was treated as still open at that candle's close (16 Oct 20:21).
  - Page, Blueberry, Oct 11-16: **333 same trade on both, 4 almost same (feed diff), 0 chart only, 0 MT5 only.**
- Blueberry's spread, measured over 638 orders: mean $0.169, median $0.17 - the chart's setting is right.
- Page: a live "Settings Valid for MT5 -> True / False" line. Every setting that changes a trade must reach the EA; the chart-only ones switched on are listed.
- Chart: "Pause N candles" (v1.10) and the broker-closed window. EA tools: `diff_window.py`, `why_compare.py`.

## Saad_strategy_1min v1.09 + v1.10 (2026-10-17) — skip when the target is too close; pause after a range skip

Zee: *"but you can make your settings in a way that turns off the settings required to come to the point shown in the table : Fibonnacci 161.8 .. 94% and 95% .. try hard"* · *"i think the stand aside is just a form of a cooldown. which we can execute in mt5 too.. maybe we can convert this setting into a cooldown period?"*

- **v1.09 `InpTpNoFixSkip`** (chart: "target not far enough beyond the entry: use the normal TP1 / skip the trade"). Fibonacci 161.8 with everything else off (close all at TP1, CTC, lock, cut, day-close cut) reached 83% (396 trades, +$14.6k), against the EXIT LAB row's 94-95% (146 trades, +$14.7k). Same net. The gap is the trade set: the EXIT LAB keeps the original entries; the engine takes 2.7x as many, weaker trades once exits are quick.
- **v1.10 `InpBandPauseBars`** (chart: "When a range is unticked: Pause N candles"). After a trade skipped in an unticked range, no new trade for N candles. MT5 can do this; it cannot stand aside, because it never knows when a trade it did not open would have closed.
- **Measured on Zee's chart (Oct 11-16, his ranges):**

| mode | trades | WR | net |
|---|---|---|---|
| stand aside | 265 | 88% | +$45,075 |
| skip, take the next | 389 | 83% | +$29,700 |
| pause 3 | 333 | 84% | +$39,011 |
| pause 5 | 296 | 83% | +$31,003 |
| pause 8 | 260 | 83% | +$28,064 |
| pause 10 | 252 | 85% | +$24,796 |
| pause 15 | 205 | 81% | +$13,097 |
| pause 20 | 177 | 85% | +$17,787 |
| pause 30 | 124 | 85% | +$13,592 |

- No fixed pause reproduces stand-aside. Its waiting time is the skipped trade's own life, which no constant matches. Chart-only sketch on the tuning days; judge on the 10-month view.
- The sync check that started this: with stand-aside, 174 of 207 chart trades matched in MT5; with "skip", 280 of 307. The rest is still being traced (13 Oct 02:13: MT5 sold with a Fibonacci TP1 $0.29 away; the chart did not take that SELL).

## Saad_strategy_1min v1.08 (2026-10-17) — a TP1 share of 1 closes everything

Zee: *"the fibonnaci extension in the Table EXIT LAB: shows 94% and 95% .. but if i select is as an option in the settings it shows in the bottom right panel the same winrate of around 75%.. can u check if the fibonnaci setting has been implemented correctly?"*

- **Fibonacci TP1 was correct.** Measured on his chart (October), switching one rule at a time:
  - Normal TP1: 74%, +$45,621, 189 trades.
  - Fib 161.8: 75%, +$16,152, **320** trades.
  - Fib 161.8 + CTC off: 83%.
  - Then the lock and the 6-candle cut off: 83%, net lower.
- **Why the EXIT LAB said 94%:** it re-runs the SAME entries with only the target and the first stop. The real engine:
  - takes many more, weaker trades once exits are quicker (one trade at a time);
  - moves the stop to the entry at 60% (CTC) before many targets;
  - falls back to the normal TP1 when no 161.8% level exists. The EXIT LAB row counted only 104 of 141 BUYs.
- **Bug found and fixed:** "close this share at TP1" = 1 closed NOTHING. Its 0.01-lot remainder check failed, so the whole position trailed: 56% in that step. The same gap was in the EA's `PartialAtTp1`.
  - Now share 1 closes the trade at TP1: "TP1 - all closed".
  - Fib + close all: 74%, +$13,824, 455 trades. With CTC off: 82%.

## Saad_strategy_1min v1.07 (2026-10-16) — TP1 METHOD: normal / fixed $ / Fibonacci / partial

Zee: *"161.8 fibonnacci option in the Exit Lab table.. can u add it as a configurable setting in the settings of the indicator?"* · *"yes add Fixed Target TP for both sells and buys as a setting"* · *"partial half at +2 and trails at 2, add it as a configurable option as well in the settings"*

- **Indicator:** one "TP1 METHOD" choice in ④ TAKE PROFIT, with each option's numbers labelled:
  - Normal: BUY = touch of the other EMA, SELL = last swing low (the default; unchanged).
  - Fixed $ target: BUY entry + $X, SELL entry - $X.
  - Fibonacci extension of the setup candle: BUY low + X% of its range, SELL high - X% (161.8).
  - Partial: close a share (0.5) at the fixed $ target, then trail the rest $X ($2). It uses its own share and trail instead of ⑤ AFTER TP1's.
  - For the fixed / Fibonacci methods, ⑤ AFTER TP1 applies at TP1 (Zee's 0.95 share, then the trails).
  - A BUY with a fixed-price TP1 waits for that price instead of the EMA touch; CTC is measured to it.
  - A target that is not the minimum TP1 distance beyond the entry falls back to the normal TP1.
- **EA:** `InpTpMode` 0-3 + `InpTpFixUsdB/S`, `InpTpFibPct`, `InpTpPartPct`, `InpTpPartTrailUsd`. A fixed-price LONG TP1 uses the resistance-TP1 path, with no ride before the target. `PartPct()`, `TrailL()`, `TrailS()` pick the partial method's share and trail. The compare page maps the chart's choice.
- Default = normal, so results are unchanged until the method is switched. Judge a method on the 10-month view, not the 6-day EXIT LAB sketch.

## Saad_strategy_1min v1.06 (2026-10-16) — higher-timeframe trend table + filter

Zee: *"below the top left panel Entry position in the range. add another panel which shows the effect of :: If we were to enable alignment with higher time frame. for example: Require 5 min trend alignment | winrate / net for the month ... Require 4 hour trend alignment"*

- **Indicator:**
  - New rows under the range table: "With the higher-timeframe trend". For 5m / 15m / 30m / 1h / 4h they show this month's trades, win rate, net and the change against now, if only the trades WITH that trend at their setup were kept. The rest are removed, as with unticking a range.
  - The rule is the EA's `InpHtfMin` rule. On the last CLOSED candle of that timeframe, a BUY needs its close above its EMA (`InpHtfEma`, 50) and the EMA rising. A SELL needs the close below and the EMA falling. `request.security` with lookahead off = the candle the EA reads at the next 1-min open.
  - New setting "Require trend alignment with" (Off / 5 min ... 4 hour) skips setups against that trend. The EA does the same with `InpHtfMin`, and the compare page maps it.
- **EA:** `InpHtfMin` also accepts 5 (PERIOD_M5). The HTF EMA is MT5's own candles, even with `InpBarSource=1`.
- **First reading (BLUEBERRY 1-min, October, 321 trades, 64%, +$31,901):** every trend filter cut the net to +$4-9k. 5m raised the win rate to 67% but halved the trades. Hypothesis only; the 10-month view decides.
- **Also:** every indicator setting is `display = display.none`, so the chart's title line shows only "Saad15" instead of ~130 values (Zee: *"the indicator name on top left shows all setting values which makes it a long string covering the screen"*).

## Saad_strategy_1min v1.05 (2026-10-16) — TOP / BOTTOM range tick-boxes

Zee: *"can you replace those settings with the following: give ranges given in the diagnostics table. show an enable/disable checkbox. if a range is checked off -> disable that range only in the diagnostics table. don't replace the whole diagnostics table with new winrates (rather if a range is disabled ONLY remove trades from that range and count the diagnostics).. currently the table shifts all ranges if one range is disabled"* and *"also make the ranges more granular in both the diagnostics table and settings 0-5% ... 95%-100%"*

- **Indicator (`pine/saad_15min.pine`):**
  - The four "skip above / below X%" numbers became 21 tick-boxes a side: 0-5% ... 95-100%, over 100%. BUY counts up from the range's low; SELL counts down from its high.
  - The diagnostics table has the same 21 rows. An unticked row stays, greyed: "OFF · n", plus what those trades would have done.
  - New "When a range is unticked" mode, default **Stand aside while it would have run**. The trade is not taken, and no other trade starts until it would have closed. It is invisible and counted nowhere except its own grey row, so every other row keeps exactly the same trades.
  - Check on the chart: BUY 65-70% unticked changed only that row. October went +$31,900.82 → +$38,143.39 (= +$6,242.57, its 8 trades); 321 → 313 trades.
  - The other mode, "Skip it and take the next setup", is the old behaviour.
- **EA:** `InpBandsB` / `InpBandsS`, 21 digits each, using the same buckets as the indicator (`rpBucket`). The compare page maps the tick-boxes to them.
  - Tester check: Axi TK Sep 1-3 with BUY 65-70% off skipped 7 setups at 66-69%.
  - **Stand aside is chart-only.** The EA skips the trade and may take the next setup. With a range unticked in that mode, MT5 can differ after it, and the page says so.
- Chart values were kept: inputs restored by name after the update. 87 old values are identical; 42 new boxes are ticked.

## Saad_strategy_1min v1.04 (2026-10-16) — the chart's own candles: 83 of 83 trades

Zee: *"the only way we can succeed is to sync both mt5 with tradingview. so find a way. i can't miss out on entries i've spent entire day tuning on tradingview"*

v1.03 left 9 chart trades unmatched, all from 1-27 cents of difference between Blueberry's TradingView feed and its MT5 feed on the setup candle. No rule can fix a different candle, so the EA now reads the chart's candles.

- **`monitor/saad_compare/tv_bars_bridge.py`** copies the chart's closed 1-min candles (BLUEBERRY:XAUUSD, via the TradingView CDP bridge) to `Common\Files	v_bars_XAUUSD.csv` in broker server time (UTC+3 in US summer time, else UTC+2). `--export` = all the chart's history (for the tester; the compare page does it before every run), `--live` = append each candle ~2 s after it closes (`start_tv_bars_bridge.bat`; keep it open while the EA trades).
- **`InpBarSource` 1 (default):** shape, EMAs (own EMA on the chart's closes), ATR (SMA of true range = the indicator's), entry band, swing support/resistance, chop, lock, trail, cut rules - all on the chart's candles. Orders, stops and fills stay on MT5. The forming candle stays MT5's. Live: waits up to `InpTvWaitSec` (20 s) for the candle; no new chart candle = no step (as on the chart) and a warning if the bridge is down. `InpBarSource=0` = v1.03.
- **Three engine differences found once the candles were equal:** the $ trail after TP1 moved per tick, the chart per candle and not from the TP1 candle (`InpUsdTrailMode` 1; #37 exited 2 minutes early, so #38 started on another candle); the chart never opens a trade in the minute it closed one (`InpNoEntryExitBar`); #32's band was 50.000000000008% (tolerance 1e-6). Also the EXIT report took the first closing deal (the TP1 partial) instead of the last.
- **Receipts (Zee's Blueberry MT5, real ticks, delay 0, Oct 11-17 vs the chart):** **83 of 83 trades identical** in side and entry minute, 79 exit in the same minute. Per day chart / MT5: Oct 12 +$8,146 / +$7,768 · Oct 13 +$3,725 / +$3,363 · Oct 14 +$14,488 / +$13,696 · Oct 15 +$8,229 / +$7,392; wins 69 / 68. MT5 report +$32,219, PF 4.36. The ~$28 a trade gap is the real spread and slippage the chart does not charge (largest: #75 -$1,170 vs -$1,376, a slipped stop).
- **Not a promotion:** these settings lost on Axi TK Sep 15 - Oct 15 (v1.03 entry). The mirror now shows the chart's trades faithfully; it does not make them profitable outside the tuning week. Demo first. Long-period courts must pass `InpBarSource=0` (the chart only holds ~5 days of 1-min candles).
- Tester INI fix: string inputs are written `k=v` (the `v||v||0||v||N` range form became the string itself) - `axi_rig.ini_input`.

## Saad_strategy_1min v1.03 (2026-10-16) — REFUSED, do not attach

Zee: *"i want you to find out the reason why the trades are not matching. check each trade. find out the reason. fix the mt5 ea to match the tradingview reality presented on webpage"*

Every trade of Oct 12-15 checked: chart BLUEBERRY:XAUUSD 1 min (exit reasons from the export table) vs the EA in Zee's own Blueberry MT5 (verbose log: every setup, skip and exit with its reason), plus a minute-by-minute diff of both feeds' candles.

- **Cause 1, code - the lock.** The chart sets STOP NEAR PEAK (lock at $2 -> +$5.5) once per closed candle and only when the whole candle stayed above entry + $5.5; the EA moved it tick by tick and the next small dip took it (#4, #6, #63, #76: EA "trailing stop" early). Fix `InpLockMode` 1 (default) - same rule as the chart; 0 = old tick lock. Those four now exit the same minute for the same money.
- **Cause 2, code - the entry band.** The chart judges "25-50% of the last 7 candles" at the break level + 0.01; the EA used the live bid when it fired, a few cents further, so 50% read 51-52% and the trade was skipped (#16 #22 #32 #40 #56 #61 #62 #73 #75 #78). Fix `InpBandAtLevel` true (default).
- **Cause 3, data - not fixable in the EA.** Same broker, two feeds: of 5,513 common minutes, ~6% differ by more than 5 cents on O/H/L/C. Every remaining mismatch traced to the setup candle: #2 (open 4205.18 chart vs 4205.05 MT5: a pin bar LONG on the chart, a shooting star SHORT in MT5), #8, #30, #36, #69, #80, #82; #43 (high 4 cents, close 8 cents: the 0.2 x ATR level landed 3 cents above MT5's close, so the stop correctly did not move); MT5-only 04:30, 06:31, 15:26, 02:27, 19:53 the same way; #38 cascades from #36. Blueberry tester has no Oct 16 ticks yet.
- **Result:** 74 of 83 chart trades identical (was 63); matched pairs chart +$30,520 vs MT5 +$26,065 (#36 alone $2,276). MT5 Blueberry Oct 11-17: +$29,575, 87 trades, 84%, PF 3.48.
- **Still REFUSED:** Axi XAUUSD_TK Sep 15 - Oct 15, real ticks, random delay, Zee's Blueberry settings: v1.03 **-$53,632** (465 tr, 57%, PF 0.76; Sep -$30,122, Oct -$23,510) vs v1.02 behaviour -$49,751 (PF 0.76). Matching the chart does not make the settings profitable outside the week they were tuned on.
- Also `InpDumpBars` (debug, off): writes each closed candle + EMAs to Common\Files\saad1m_bars.csv for feed checks.

## Saad_strategy_1min v1.01 (2026-10-16) — REFUSED, do not attach

Zee: *"compare each trade taken on tradingview chart to what's shown by strategy tester in MT5 and fix the bug where the alignment fails"*

- **Fix:** when the ATR trail's new level is already beyond the price at the next open, the broker refuses that stop and v1.00 rode on to the old stop; the chart exits at the open. v1.01 closes at market there.
- **Trade by trade, Oct 12-15** (chart = VANTAGE 1 min, UTC; Axi server = UTC+3):
  Axi XAUUSD.pro (real ticks): **16 of 21 trades identical** to the chart (same minute, side, entry within cents), +$12,558, 88%, PF 5.3 vs the chart's +$15,447, 78%, PF 4.8. Trade #22 (BUY 01:30 UTC): Axi +$576, chart +$596.
  PXBT XAUUSDp: 13 of 24 identical. #22 there: the 01:32 candle closed 4146.79 and the 0.2 x ATR level was 4146.82 - 3 cents above the close, so the stop correctly did not move (same rule in the EA and the indicator) and the trade lost -$1,274. The 1-min settings flip on cents of feed.
  #1 (SELL 00:26): MT5 locks +$5.5 tick by tick (+$1,096); the chart checks once per 1-min candle and misses it (-$1,216).
- **Not a bug: a tuning week.** Axi XAUUSD.pro by week, real ticks, random delay: Sep 14 -$10,126 · Sep 21 +$2,370 · Sep 28 -$7,355 · **Oct 5-9 -$6,212** · Oct 12-15 +$9,918 (the week the settings were tuned on). Sep 14 - Oct 15 total -$11,404, PF 0.88. Axi TK Jul 1 - Oct 8 -$64,692 (PF 0.83).

## Saad_strategy_1min v1.00 (2026-10-16) — REFUSED, do not attach

Zee: *"can you take these settings from tradingview and saad_strategy_15 code and create a new EA from this called saad_strategy_1min. then test these settings on 1 min timeframe in mt5"*

- **What:** `mt5/Saad_strategy_1min.mq5`, magic 88305 - the Saad_strategy_15min v1.23 engine unchanged (it reads the chart's own candles), defaults = Zee's TradingView settings of 16 Oct on VANTAGE:XAUUSD 1 min (EMA 3/4, wick 0.40, hammer ratio 2, min range 0.40 ATR, break 5 pips, SL 43 pips, max risk $10.5, swing pivot 8 / look 90, close-loss 1 min, long trail $0.5, short trail $2.5, CTC 60%, trail ATR 0.2, chop ER 0.02, partial 95%, 2 lots, lock at $2 -> $5.5), plus three chart-only rules he had on: `InpTrailGapUsd` 0.1 (ATR stop at least $X from the close), `InpCutRunN` 6 (6 candles in a row against a losing trade -> out), `InpRangeLook/Min/Max` 7 / 25 / 35 (enter only between 25% and 35% of the last 7 candles' range).
- **The chart said:** Oct 11-15 (1-min history), 27 trades, 78%, +$15,447, PF 4.8.
- **MT5 said** (real ticks 100%, random delay, 2 lots):

| rig | period | positions | WR | net | PF | DD |
|---|---|---|---|---|---|---|
| PXBT XAUUSDp | Oct 1 - 14 | 77 | 55% | **-$8,888** | 0.76 | $19,228 |
| Axi XAUUSD_TK (+$4/lot) | Jul 1 - Oct 8 | 686 | 54% | **-$79,975** | 0.79 | $80,042 (77%) |

  Axi by month: Jul -$15,098 · Aug -$34,166 · Sep -$18,475 · Oct (to the 8th) -$12,236; 48 of 71 days red.
- **Why the chart and MT5 disagree:** the settings were tuned by hand on ~4 days of 1-minute chart history (fitting noise), and on a 1-minute chart the indicator's minute-by-minute engine has only one step per candle, so it cannot see the order of the high and the low inside a candle - the "bar-and-minute sketch" the panel warns about is at its weakest exactly here.

## FractalBreakout v1.00 (2026-10-15) — TEST, not promoted, do not attach

Zee: *"there is william fractals indicator .. on tradingview i've applied it with setting Periods 25... it draws these arrows on the 5 min timeframe. i want to backtest a strategy based on this"* — entry chosen: breakout of the fractal level; exit: *"trailing stop loss.. and tp is when trailing sl is hit"*.

- **What:** `mt5/FractalBreakout.mq5`, magic 88410, M5. Own 25-bar fractal detector on closed bars (MT5's `iFractals` is fixed at 2). A level is armed only when CONFIRMED, 25 bars after the pivot (2h05m on M5); TradingView paints the arrow back on the pivot bar, so the chart looks better than anything tradeable. BuyStop at the newest up-fractal high, SellStop at the newest down-fractal low, one position at a time, each level used once. Exit is a trailing stop only: `InpTrailMode` 0 = fixed $ distance (also the initial stop), 1 = newest opposite confirmed fractal (initial stop capped at $30). `InpEntryMode` 1 = no-rules control (alternate buy/sell every 24 bars when flat) with the identical exit.
- **Detector parity:** on 952 OANDA M5 bars (Oct 9–14) the EA's logic matches TradingView's built-in `STD;Whilliams_Fractals` (Periods 25) 12/12 up and 10/10 down, no extras. TV stores each signal 25 bars after the pivot.
- **Receipts** (MT5 Strategy Tester, XAUUSD_TK on the Axi rigs, real ticks 100%, no discards, random delay, $4/lot commission added, 0.10 lot, 2026-01-06 → 2026-10-08):

| exit | FRACTAL net · WR · trades · DD · $/trade | CONTROL net · WR · trades |
|---|---|---|
| trail $2 | +$2,431 · 40.7% · 696 · $659 · +3.49 | −$3,501 · 33.4% · 2,156 |
| trail $3 | +$2,670 · 40.4% · 694 · $814 · +3.85 | −$7,316 · 32.9% · 2,137 |
| trail $5 | +$2,472 · 39.3% · 694 · $1,848 · +3.56 | −$4,730 · 34.2% · 2,003 |
| trail $8 | +$602 · 37.2% · 694 · $3,511 · +0.87 | −$5,653 · 33.1% · 1,770 |
| trail $12 | +$7,001 · 38.5% · 684 · $2,242 · +10.24 | +$5,340 · 37.7% · 1,437 |
| fractal trail | +$11,162 · 30.6% · 284 · $4,912 · +39.30 | +$2,053 · 26.3% · 445 |

- **Reading:** the fractal entry beats the control at every exit, with a higher WR at every trail. But it is regime-dependent: at $2/$3 almost all the money came Jan–Mar (trail $2: Apr–Oct ≈ −$276), and the wide trails ride gold's trend (the control alone makes +$5,340 at $12). Not promoted. Runner: `monitor/strategy_lab/run_fractal.py`.

## TurtleUHV v1.00 · ZeeBreakout v1.00 (2026-10-09) — NOT PROMOTED, do not attach

| EA | magic | what | receipts |
|---|---|---|---|
| TurtleUHV v1.00 | 88601 | native MT5 port of the TradingView indicator (`turtle.pine`, Instant at Breakout, camel humps): `InpVolSource` 0 = broker volume, 1 = `Common\Files\oanda_vol.csv` | parity: 0 state differences over 3,407 candles, 56/56 signals vs TradingView. Blueberry real ticks, random delay, 0.1 lot, TP 1.50 / SL 3.50 / 5 min — broker volume Jul–Sep **−$2.70/trade** (1,526 trades, DD $4,174); OANDA volume 17–22 Aug −$1.92/trade, 24–26 Aug −$3.72, 28 Sep–8 Oct +$0.08. **Loses.** |
| ZeeBreakout v1.00 | 88501 | live bridge EA: trades the indicator's armed setup written by `pine/tv_armed_bridge.py`, with Blueberry Prime funded-account guards | its in-sample +$1.48/trade came from SignalReplay mode 0, which was later shown to be selection-biased; the honest native port above loses. **Do not attach.** Its source/ex5 sit in the live Blueberry Experts folder (copied 2026-10-08). |

Full story and the selection-bias correction: `winning_indicator.md`. The indicator version
these were built from is commit 25ecfc0 (branch `optimise-for-expectancy`) and
`pine/.tv_lab_last_pushed.pine` — not the `turtle.pine` on this branch.

## Test EAs — RandomTouch v1.00 · SignalReplay v1.00 (2026-10-09, not for live trading)

| EA | magic | what | receipts |
|---|---|---|---|
| RandomTouch v1.00 | 77101 | random-entry baseline: random/always-buy/always-sell/follow/fade-colour entries, server TP/SL from the fill, time exit | Prime XBT XAUUSDp real ticks, 28 Sep – 8 Oct: 0 of 828 exit combinations profitable, all ≈ −$1.70/trade (= the $0.17 spread). Exit speed: $1 banked 80.6% at 0 ms, 52% at random delay |
| SignalReplay v1.00 | 77201 | replays the TradingView indicator's own signals (exported by `test_tv_indicator_on_mt5.py`) on broker ticks: waits for the broker's cross of the same UHV candle, server TP/SL, time exit | 193 signals / 178 traded: TP $1 no stop **+$0.96/trade** vs random −$1.74; TP $5 no stop +$0.78 vs −$1.79 — in-sample, out-of-sample pending. Full story: `winning_indicator.md` |

Both run only on the portable test copy `C:\mt5_rig_pxbt` (`mt5/run_rig.ps1`).

---

## ZeeUHV (main EA, magic 88094, XAUUSD M1)

| ver | date | change | receipts / reason |
|---|---|---|---|
| v1.54-55 | 2026-08-20 | CONVICTION GEOMETRY family (defaults off): `InpDiaTpFrac` (TP scales with diamonds: D0 aims 0.35pt → D5 the full point), `InpDiaScaleSL` (the ratio repair: SL shrinks with TP so every tier fights the same 5:1 wall), `InpDiaInvLots` (Zee's inverse-lots cure: 8× at D0 fading to 1× at D5) | triple exams running: diamond-TP alone, then his literal inverse-lots design, the repaired geometry, and repaired+inverse — the wall arithmetic (0.35tp/5sl needs 93.5% at ANY lot size) predicts only the repaired forms can pass |
| v1.58 | 2026-08-20 | **THE VOLUME SOURCE** (`InpVolSource`, default 0=broker): 1 = read OANDA/TradingView volume from `Common\Files\oanda_vol.csv` (server-time keyed, per-minute fallback to broker). Works in the TESTER too (FILE_COMMON) so it is court-testable | **MEASURED: the two feeds crown a DIFFERENT loudest candle in 46.4% of rolling 8-bar windows** — and Zee's eye, his 146 labels and Feb-11 all read OANDA. The volume-source mismatch hypothesis finally has a number. `monitor/oanda_volume_bridge.py` pulls via tvDatafeed websocket (no CDP — also HEALS oanda_m1.csv, dead since the Aug-14 MSIX break) and archives every minute for future courts. tvdatafeed reach = ~5,110 M1 bars (4 days), so head-to-head starts on Aug 17-20 and grows |
| v1.61 | 2026-08-23 | **THE TEACHER'S EXITS on our entry** (`InpStructStop`, `InpStructBufPts/Min/Max`, `InpTargetR`, `InpBreakEvenR` — all default off): stop under the UHV's own low/high, target a multiple of the risk taken, stop to entry at 1R | ZeeScalp's court proved every rule Ahmad Umair teaches EARNS its place (no-momentum −$1,000 · no-breakeven −$629 · 3R worse than 2R · NY-only the biggest single gain) yet his simple entry reaches only ~28% and dies just under the 33% a 2R design needs. Ours reaches 65-78%. This is the untried pairing: our laws, his economics. Court + virgin running |
| ZeeScalp v1.00 verdict | 2026-08-23 | his method whole: court −462.83 / virgin −588.55 (best arm NY-only: −308.92 / −138.57) | REFUSED as a standalone — but it PRICED each of his rules, and it confirmed the momentum breakout (Zee's 23:53 forensic, Law 13) is worth ~$1,000 **inside his geometry** after failing inside ours. Momentum and a structural 2R stop are a PAIR |
| v1.60 | 2026-08-22 | **LAW 13 — THE MOMENTUM BREAKOUT** (`InpBrkBodyMult`, `InpBrkClosePos`, both default off): the breakout candle must have a body large against the last 20 candles AND close near its own extreme | Zee's forensic of the 23:53 loser: "breakout should be a momentum candle" — a doji-ish nudge crossed the trigger and qualified, because the EA only ever demanded the break be QUIET and FIRST, never DECISIVE. Aimed straight at the standing win-rate goal. Court + virgin trial running |
| v1.58-59 | 2026-08-21 | `InpOandaVolume` (Zainab) · `InpOandaBars` · FileOpen retries · `[DIA]` voice | see the OANDA section |
| v1.57 | 2026-08-20 | `InpStickyGreenOnly` (sticky trend only in green pulse) | **the 18:41 file CLOSES: five cures, five refusals** — pivot-1 −1,068 · sticky 5/10/20 −1,097/−1,338/−1,268 · green-only sticky −535 (better but still taxed by Apr −339/Jul −318). The gate's confirmation lag is load-bearing: its visible single-trade cost funds an invisible four-figure salary |
| v1.56 | 2026-08-20 | STICKY TREND (`InpTrendSticky`, default off) — the 18:41 wound: a confirmed trend persists through paperwork-pending "mixed" until CONTRADICTED | gate-lag trial running (pivot-1 + sticky 5/10/20) |
| v1.54-55 verdicts | 2026-08-20 | conviction-geometry family REFUSED: literal inverse-lots days +129 / court −371 / **virgin −1,832** (the $28-vs-$400 wall realized); repair B court −339 (April's trend-tax); C −560/−1,630. Conviction stays in SIZING, never geometry | the family's five variants all fail the same way |
| v1.53 | 2026-08-20 | PULSE-SWITCHED TARGET (`InpRedTargetPts`, default off): red pulse → TP 0.75 (the chop harvester — near-misses at 0.7-0.9 pts convert to wins), green/diamond → TP 1.0 (feast pays full) | **REFUSED by the triple exam** (court −112 ✗ · virgin +103 ✓ · days −15 ✗): the pulse is the wrong chop-key for a target switch — red pulse also means early-feast recovery, where 0.75 taxes full-dollar winners. TP 0.75 stays benched awaiting a TAPE-based chop detector. Dead input with receipts |
| **v1.52** | 2026-08-20 | **THE HOUR DIMMER (live)** — broker hours 02/03/09/10 quarter-sized (`InpDimHourA-D=2,3,9,10`) | The only candidate positive on ALL THREE datasets: court +127 (total +576.18, April green) · 8 VIRGIN fortnights +260 · live days +165. Sourced from Zee's window theory (Feb-11: 85% of his trades in the NY-morning session; live fills: 38-for-38 there; the bleed hours cost −$1,950 live). TP 0.75 benched with honor (virgin +605 but court +13 / days −12 — first candidate of the next cycle); combined dimmer+TP75 contradicts itself across datasets (court −128 / virgin +709) = noise, refused |
| v1.51 | 2026-08-20 | THE HOUR DIMMER (`InpDimHourA-D`, `InpDimFrac`), default off — Zee's window theory: NY morning = the golden session (Feb-11: 85% of his trades; live: 38-for-38 at PKT 17-19h); the bleed lives in broker 02-03 & 09-10 (−$1,950 live) | court in session |
| v1.50 | 2026-08-20 | LAW 5 switch: `InpWickDia` (wick-breakout diamond toggleable), default true = unchanged | **DECIDED: wick STAYS** — off is worse in ALL SIX periods (−291.28). The 6.7× mask receipt described the old machine; under v1.49 wick baskets are net contributors. Law 5 closed |
| **v1.49** | 2026-08-19 | **THE DIAMOND SEASON MACHINE (live)** — `InpDiamondMode=true`, `InpGreenFastRed=true`, `InpFastRedLook=8`. Green season (pulse-20 green AND last-8-tickets green) trades the locked streak geometry: SL 20 / TP 1 / hold 60, full stack, 10c bypassed. Red season: scout machine (SL 5 / hold 3, quarter size, full guard) | **+449.26** six-period (champion was +276.22). Fast-fear dial a perfect hill: 3/5/8/12 = +377/+416/+449/+283. Worst single loss −19.36 (the −42 crash class extinct). Born from Zee's crash theory: "the diamond only had one defect — the crash." ON PROBATION: first out-of-sample day (Aug 18 replay) lost −217 vs pulse's −38; live-forward must confirm before any lot raise |
| v1.48 | 2026-08-19 | `InpFastRedLook` dial added (quick-to-fear window) | dial receipts above |
| v1.47 | 2026-08-19 | Crash-control organs, default off: `InpLossCoolMin` (stand down after a losing ticket), `InpDayHaltLoss` (day-halt) | both FAILED on the raw diamond (−975/−982); kept as dead inputs with receipts |
| v1.46 | 2026-08-19 | `InpDiamondMode` + `InpGreenStopPts/HoldMin/Keep10c` (fused machine, default off) | fused pure +247.08, guarded +24.74 |
| **v1.45** | 2026-08-19 | **THE SELF-AWARE SWITCH (live)** — `InpRegimeLook=20`: pulse = net of own last 20 closed tickets; red → quarter-size scouts, green → full stack. Never stops (a stopped machine can't feel the season change) | **+276.22** six-period — the FIRST net-positive M1 config in project history. Dial a hill: p10 +265 / p20 +276 / p40 +226 (absolute). Mar −247→−87 · May −384→−91 · Apr flips green |
| v1.44 | 2026-08-19 | `InpScratchRedOnly` (scratch only in red pulse), default off | synthesis +155.10 — positive but $121 under the switch alone; retouch closed |
| v1.43 | 2026-08-19 | FEB-11 EXIT LAB, default off: `InpScratchArm/Ofs/Hold` (retouch scratch), `InpRevExit` (first opposing candle) | 11 arms, ALL fail vs baseline. Losses DO collapse $40→$2-3 (his loss column achieved) but this strategy's winners dip first — scratching the dip scratches the payers. 9th failure of mechanizing the hand |
| v1.42 | 2026-08-19 | `InpRegimeLook/RegimeFrac` (the pulse), default off | court receipts under v1.45 |
| v1.41 | 2026-08-18 | LAW 12 (peak-bounded origin), default off, 2 variants | v1 −14.52 · v2 +171.44 (passes letter; taxes the streak). Aug-18 day replay: 53%→80%, −38→+76. PENDING: measure on top of the pulse |
| v1.40 | 2026-08-18 | Exhaustion TAGS (measure-only): bit 64 DEFENDED-LEVEL, bit 128 LATE-HUMP; mask space →256 | neither separates (2,200 tickets; per-period contradictions). Riding live for evidence |
| v1.39 | 2026-08-18 | LAW 11 (origin integrity: retracement may not contain new leg extremes), default off | REFUSED both courts: −303.86 six-period AND kills 8 golden-streak fires. The V-turn skeleton is shared by winners and losers |
| v1.38 | 2026-08-18 | Mix-and-match organs, default off: `InpHtfMode/HtfSizeFrac` (M3-consult as sizing), `InpBoundaryExit`, `InpEntryBoundary` | marriage campaign: consult dial = minefield (look2 +300 beside look3 −119); transplant refuted 3×; nothing shipped |
| v1.37 | 2026-08-18 | HTF gate learns M3/M5 (`InpHtfMinutes=3` now valid) | consult veto look4 +103 but dial unstable — not shipped |
| v1.36 | 2026-08-18 | PROBE module (`InpProbeSec/MinPts/Lots`), default off — Zee's scout-then-burst | a MAY-shaped tool (+346..+451 there, fails elsewhere); filed under regime |
| v1.35 | 2026-08-18 | Hourly census `[HCEN]` (tester-only) | answered "why is NY session skipped": trend gate reads 60-67% of NY minutes as ranging |
| **v1.34** | 2026-08-18 | **RANK 6 (live)** — `InpUhvRank=6`: every retracement auditions up to 6 volume-ranked UHV candidates; quality laws unchanged | +121.86 six-period; dial saturates (6≈10); census: 1,439/4,137 bars died because only the loudest candidate was ever examined |
| v1.33 | 2026-08-18 | `InpLocalPeak` switch (body+neighbour vetoes toggleable), default on | Zee's funnel ("a UHV in EVERY retracement") priced: −2,430. The vetoes are guardians |
| v1.32 | 2026-08-18 | Rank-N walk (`FindUhvBroken`), default 1 = byte-identical (census-verified) | reproduction exact |
| v1.31 | 2026-08-18 | Pipeline census `[CEN]` (tester-only counters) | the funnel: 50.9% ranging · 34.8% UHV-vetoed · origins near-universal |
| **v1.30** | 2026-08-18 | **HOLD 5→3 MIN (live)**, both EAs | +288.68 six-period; clock bracketed both sides (h2 fails, h8/12/20 fail) |
| **v1.29** | 2026-08-17 | **LAW 10c (live)** — `InpLoudSizeFrac=0.25`: breakout louder than 0.85×UHV → basket opens ¼ tickets, never zero | +538 six-period, zero trades cut (Zee declined the 10b gate: −48% trades) |
| v1.27-28 | 2026-08-17 | Law 10a margin (dead input, failed every depth); Law 10b gate (passed +786 but cut 48% of trades — declined by Zee) | receipts in report §3 |
| **v1.26** | 2026-08-17 | **LAW 9 (live)** — `InpImpulseOrigin=true`: origin's reference must be an IMPULSE bar (label #e014). Zee's forensic find on the 11:08 loser | +437.38 six-period (Mar +202, Jun flips +309) |
| v1.24-25 | 2026-08-17 | LAW 8 tag (mask bit 32, "independent retracement") — failed promotion, rides as tag | kind-only shape |
| ≤v1.23 | 2026-08-10..16 | Diamond era: stop 20→5 (v1.23), laws 6/7 as diamonds, stack ×2, OnTester mask receipts. See `05_AUGUST_DIAMONDS_FINDINGS.md` and branch `05_August_successful_diamonds` (the locked streak code) | the 14-basket +$614 streak (Aug 11-13) ran SL20/TP1 |

## Sibling EAs

| EA | magic | state | story |
|---|---|---|---|
| ZeeUHV_Loud_Breakout v1.2 | 88104 | LIVE | counter-experiment: fires when breakout ≥0.80×UHV (the band 10c shrinks). Has Law 9 + hold 3; NO rank-6/pulse yet (port = separate receipted step) |
| ZeeUHV_M3 "Shop B" **v1.10** | 88134 | LIVE on M3 chart | **2026-08-20: THE PULSE PORTED** (Zee's order, after −258.70 overnight = 2.7× her worst tested fortnight, second out-of-book day in week one). Pulse-20 default ON: red → quarter-size, green → full. Birth story: first-ever positive six-period config (+23.32, worst period −19). MUST run on the M3 chart |
| ZeeFade v1.00 | 88164 | **REFUSED — full dial complete: 2.5×/3.5×/5× = −2,849/−920/−77.** Monotone toward zero, never crossing: even once-a-day monsters converge to zero-sum minus costs. Theory closed | Zee's capitulation-fade theory: a GIANT candle (body ≥ 3× avg-60, ≥1.5 pts) marks exhaustion — fade it (giant red → BUY the panic, giant green → SELL the chase). House exit geometry for comparability. His Feb-11 memory: the 16:49+ buying cluster followed the morning's steep drop. Related: Law 7 reads climax bars as trend-fuel; this EA reads them as reversal |
| ZeeUHV_Diamond **v1.10** | 88154 | BUILT (Aug 20) — awaiting Zee's attach decision | THE UNTOUCHED ancestor: byte-faithful to commit 718b68a (the streak-era machine) except nameplate/magic/tags. No pulse, no laws 9+; court record of this config: −1,640/six fortnights, positive 4 of 6, crash cluster ≈ −$1,700/day possible at 0.10. **2026-08-21: LIVE and it proved the record** — 12W/6L and still −877.70, one 03:55 basket −1,003 at ~−167/ticket. Same day gained `InpOandaVolume` (default 0): 4-day audited test says broker +433.90 vs OANDA **+1,358.10**, better 3 of 4, and the −522.30 crash day came back **+59.40** on his eye. Awaiting Zee's word |
| BasedOnLaws **v1.35** | 88184 | BUILT (Aug 23-24) — NOT attached; validated forward only | **His page, and every version since v1.11 written by his own eye on Friday Aug 21.** v1.11 all three of his marked setups to the minute · v1.15 the whole setup judged on HIS chart (OANDA candles, not the broker's — the feeds differ up to 0.85) · v1.18 body, not wick, in the structure · **v1.19 a breakout is an EVENT, not a state** (first body-close only; killed a stale-break chase worth −83.10) · v1.20 `InpOandaStrict` — a missing OANDA minute is refused, never silently filled from the broker · v1.21 the tester snapshots his chart ONCE per run · v1.22 **"no big wick" measured against HIS LEVEL** (`InpBreakHold`) not the candle's shape · v1.23 every fire stamps how much of its break it held · **v1.24 defaults from the receipts: hold ≥ 45%, my body-vs-average test retired to 0**. Seven days of his chart (Aug 5-6, 18-21; the only days OANDA history reaches), 0.10 lots, frozen ground: **6W/10L · 37.5% · +448.10**, against +224.10 / 26.3% for the shape-test version and +163.60 with no wick test at all. v1.26-27 LAWS.md line 33 finally implemented — a confirmed uptrend LATCHES and stands until its last low breaks, guard moving only when a genuine hump top is taken (my code had re-proved the trend from scratch every minute and demanded the last two lows AND highs both rise, which called 80% of the week a range on days Zee reads as clean uptrends) — 24 trades 33.3% +296.60, better structure but not better money. **v1.28-29 HIS IDEA WINS: the trend is the EMA-5 SLOPE, the camel-hump code is bypassed entirely** ("what if you remove this gate.. use the slope of EMA 5 instead as your trend line") — dial 1/3/5/10 = +403/+323/+597/**+624**, and at 10 it beats my structure on EVERY axis at once: 30 trades vs 24, **40.0% vs 33.3%**, +624.00 vs +296.60. ATTACH-READY at 0.01 (InpTrendMode=1, InpEmaSlopeBars=10). **v1.30 (2026-08-24, after the FIRST LIVE TRADE lost -8.86): never judge a candle the bridge has not finished writing.** At 18:31:00.386 the EA read the 18:30 breakout as `close 4676.37, vol 788` and fired; the finished candle was `close 4675.84, vol 2109`. His law says the breakout must be QUIETER than the UHV (997) — 788 PASSES, 2109 REFUSES. The trade was forbidden by its own law and was taken only because the volume was still accumulating. Now a bar is judged only once the OANDA table holds a LATER minute (the bridge's own proof it moved past it); `InpFreshMaxSec=40` then skips the bar rather than trading blind. The bridge cycle also went 60s -> 15s -> 5s (and a shadowed variable that had been crashing the candle collector every cycle was fixed), so the lag is now ~0. **v1.31-32 — "A MOMENTUM CANDLE", QUANTIFIED.** After the second live loss Zee supplied the VSA definition and ruled out its volume clause himself ("we dont require Above-Average Volume, on the contrary our method uses the three only" — his page wants the breakout QUIETER than the UHV). Court, 7 days, his chart: **body ratio |C-O|/(H-L) >= 0.70 deleted SEVEN losing trades and ZERO winners** — 12W/18L +624.00 -> **12W/11L 52.2% +876.20**. The expansion clause (1.2xATR / 1.5xSMA) was REFUSED: it cuts 23 trades to 17 and kills three winners (+756.80). Close-at-extreme is byte-identical once the body ratio is enforced (kept, his clause, free). And my hold-45 test was NOT redundant as I predicted — without it +805.80/48.0%, with it +876.20/52.2%. Both live trades that lost (-8.86, -10.13) had breakout body ratios of 0.47 and 0.19 and would have been refused. **v1.33-34 — HIS OWN TREND LAW COMES BACK AND WINS.** He asked for a full audit ("can u check if we're following every single thing written in the laws.md?") and it found three real divergences; the biggest was that the live trend gate was my EMA-5 slope, not his line 7. Rebuilt as `CamelTrend` — humps DRAWN from pivots (a high with InpPivot lower highs each side, the rule his eye uses) rather than inferred from a retracement state machine, with his line 45 inside it ("whenever a high is broken, the deepest point is the confirmed higher low"). Seven days: **camel pivot-2 latched 18 tr · 11W/7L · 61.1%% · +1044.30** vs EMA-10 23 tr/52.2%%/+876.20 and the old inferred structure 31.6%%/+298.10. **The latch is worth 15 WR points** (no-latch: 46.2%%, +353.50). Pivot dial is a true hill: 1=+468 · **2=+1044** · 3=+630 · 5=+342. `InpTrendLook` is NOT load-bearing here — 60/90/120 are byte-identical. Expansion clause dialled at 0.6/0.8/1.0/1.25 xSMA and 1.0xATR: every setting within ~$145 of no-floor with single-trade differences = noise, so it stays OFF with receipts (the micro-candle trap the sources warn about lives in dead sessions; we trade New York only). **v1.35 — ALL HOURS (his call).** Session court on the camel trend, 7 days: NY-only 18 tr/61.1%%/+1044.30 ($58/trade) · ALL HOURS 39 tr/43.6%%/+1335.90 ($34/trade) · pre-NY-only 18 tr/33.3%%/+388.20 ($22/trade) · 15-24 21 tr/57.1%%/+1143.60. **Outside New York the edge is ~break-even, not a bleed** — his session law was protecting QUALITY (2.7x per trade), not money. He chose the total: "let's go all hours, since the goal is to make maximum money and all setups are losing anyways under this EA". **This DIVERGES from LAWS.md line 47 by his decision** — the only open item on the audit list. Also fixed: volume and candles came from TWO separate pulls and disagreed for the same minute (1396 vs 1505) — the volume now comes from the SAME ROW as the candle. **SLOPE DIAL COMPLETE (8 settings): 1=+403 · 3=+323 · 5=+597 · **10=+624** · 15=+368 · 20=+328 · 30=+382 · 45=+449.** The crest is 10 and the default STAYS (no reattach needed), but the honest headline is not the number — it is that **EVERY setting beats my camel-hump structure (+296.60)**, by $31 to $327. The instrument is proven; the dial itself is bumpy on ~30 trades and 10-vs-5 is within noise. v1.25 his clause c ("share body with the UHV's high") checked LITERALLY instead of inferred from first-crossing — byte-identical on Friday and on all seven days, so first-crossing was already carrying it. Threshold caveat on record: 40% and 45% are identical, 55% and 60% are identical, and ONE trade separates the two plateaus; 45% was chosen ON this sample, so forward days are the only jury |
| BasedOnLaws v1.00 | 88184 | superseded (Aug 23) | **LAWS.md mechanized whole, and nothing else.** Every provision of Zee's page as a HARD GATE: camel-hump trend · buy-side only ("gold is mostly bullish") · retracement starts when the LAST GREEN CANDLE'S LOW breaks · UHV = loudest RED of that pullback on OANDA volume · breakout CLOSES above its high, quieter than it, momentum body, **no big wick** · EMA-5 as his "extra confirmation" (optional) · **stop 5-7 pips under the retracement's lowest point** · **1:2 target, breakeven at 1:1** · **stop buying once the last low breaks** (the law nothing else implements) · NY session only · M5+M15 must agree. NOTHING from ZeeUHV's own history: no rank-6, no diamonds, no pulse, no dimmer, no Law 9/10c/12 |
| ZeeScalp v1.00 | 88174 | BUILT (Aug 23) — court in session | **Ahmad Umair's base video, mechanized end to end** (base_video/, transcript yt_2mKEfO85D04). NY session · trend-only · retracement counts once the last with-trend candle's LOW breaks · loudest-volume candle of that retracement · entry on a LOW-VOLUME **and MOMENTUM** break of its high · **stop below that candle's low (structural)** · **target 2R** · **breakeven at 1R (his mandatory rule)**. The one exit shape our court never measured: his geometry breaks even at ~33%, ours (fixed 5.0 stop for 1.0 target) at ~83% |
| ZeeUHV_Bull v1.00 | 88144 | **REFUSED by the court — never attach** | Zee's long-bias theory: "gold tends to keep going up" — buys only, NO trend gate (every red pullback after a green = an uptrend retracement), full guard otherwise (Law 9, rank 6, 10c, clock, pulse). Court verdict: loses ALL SIX periods (as-born −1,316; +diamond −1,678) — "gold tends up" is true yearly, false at M1 pullback scale; the gate's silence = losses dodged (~$1,600/twelve weeks), not harvest missed |
| ZeeSimple v1.20 | 88111 | RETIRED (Aug 18) | attempt 7 at Feb-11 tempo; every-retracement ≈ random entry paying spread rent. Live-forward confirmed the tester (−$37/138 closes). Ladder rungs live in its inputs |
| ZeeUHV_R1 v1.00 | 88121 | RETIRED (Aug 18) | rung 1 frozen (real retracement only, 66/day = Feb-11's tempo); kind-tape-only |
| TurtleTradeLogger v1.04 | — | LIVE | self-healing: `BackfillMissedDeals()` at init (the fills file had silently lost 96 positions/−$590 during disconnects) |

## The campaign arc (six-period totals, same court)

```
2026-08-16  shipped config        −1,615
2026-08-17  + Law 9               −1,178
2026-08-17  + Law 10c               −639
2026-08-18  + hold 3                −351
2026-08-18  + rank 6                −229
2026-08-19  + the pulse (v1.45)     +276   ← first positive M1 config ever
2026-08-19  + Diamond Season        +449   ← live now, on probation
```

## Standing cautions (read before trusting any number)

1. Python backtests NEVER promote — MT5 tester or live fills only (CLAUDE.md prime rule).
2. Identical numbers across tester arms = VOID run (`testing/test_tips.md` Part 13).
3. A freshly published day can be cached half-baked in the rig (Part 12).
4. v1.49 carries an overfit caveat (heavy same-day iteration on the six court periods)
   — live-forward receipts required before lots rise; revert path = v1.45 defaults.

## BasedOnLaws v1.43 — 2026-08-28 — HIS PAGE RESTORED, on receipts

Zee: *"let's please test the variants of the LAWS EA. because that's the one written per
our rules. and if some rule is bent by us, test the variants etc."*

Two clauses I had shipped LOOSER than LAWS.md now carry his own values. Court: MT5
Strategy Tester, 100% real ticks, 5–27 Aug, 0.01 lots, his OANDA chart in strict mode.

| clause | I shipped | HIS TEXT | net at mine | net at his |
|---|---|---|---|---|
| a. momentum body | 0.50 | **0.70** | +83.39 (PF 1.19) | **+98.82 (PF 1.25)** |
| b. breakout quieter than the UHV | 1.5x | **1.0** | +83.39 | **+102.16 (PF 1.30)** |

Clause b is monotone on his tape — 1.0 (+102.16) > 1.2 (+77.71) > 1.5 (+83.39) > off
(+66.84). A hill, not a spike, which is the shape three other findings this week failed
to produce.

**Combined, with the two guards I invented kept in place: +158.35 all hours (119 trades,
PF 1.54) or +134.97 New York only (39 trades, 46% WR, PF 2.32, $3.46/trade against the
shipped machine's $0.49).**

ALSO MEASURED, and left ON with receipts rather than as silent defaults:
* `InpBreakHold 0.45` — my invention, not on his page. Removing it costs **−18.29**.
* `InpMaxRiskPts 10.0` — my invention, picked with no evidence. Removing it turns the
  machine NEGATIVE (−40.70, PF 0.93) and nearly doubles the worst trade (−10.18 →
  −19.94). It is load-bearing.

NOT CHANGED, and his to decide: **line 47, New York only.** He chose all-hours on 25 Aug
from v1.30 receipts (+1,335 vs +1,044 over 7 days). With these clauses corrected the
ranking REVERSES — NY-only now wins on quality and nearly matches on money. The evidence
moved; the choice is his.

LIMITS, stated plainly: eight days of OANDA archive is the entire testable world for this
EA, twenty configurations were tried on that one tape, and the live record is four
trades. The DIRECTION is sturdy (his values won on every clause separately and together);
the MAGNITUDES are not. Full report: daily_reports/_LATEST/LAWS_VARIANTS_REPORT.md

Propagated to BasedOnLawsA/B/C so the arms do not drift from the main EA.

## ZeeUHV_Diamond v1.12 — THE SWEEP REQUIRED (2026-09-01)

**magic 88154 · 0.10 lots · stacked x2 · `InpReqLaws = 4`**

Zee, 31 Aug: *"there were some laws of conviction before the OANDA volume was used, can
you test them all now on the OANDA volume? ... be careful while testing to simulate exact
real environments such as random delays etc"*

All eight Laws of Conviction were built and tuned while the EA judged UHVs on **Blueberry
volume** — the feed proved on 30 Aug to invert the sign of a day. The Diamond carried only
three of them, and only as SIZE: they added tickets to trades it took anyway and never
refused one. `InpReqLaws` makes any subset a GATE; the other five were ported from
ZeeUHV.mq5 verbatim in behaviour.

Environment: **his OANDA chart, RANDOM delay** (fixed 163 ms produces ladder spread 0.13
against live's 0.57; random produces 0.99), 0.10 lots stacked — as it trades.

| law required | trades | WR | net | PF |
|---|---|---|---|---|
| none — as it traded | 511 | 91% | +2,184.40 | 1.45 |
| **4 — THE SWEEP** | **488** | **93%** | **+4,332.80** | **2.81** |
| 16 wick + quieter | 433 | 93% | +3,043.90 | 1.95 |
| 8 EMA-5 close | 508 | 91% | +1,800.10 | 1.37 |
| 2 selling climax | 124 | 95% | +427.30 | 1.39 |
| 64 defended level | 440 | 89% | +577.50 | 1.12 |
| 1 UHV is loud *(vol)* | 199 | 93% | +99.50 | 1.05 |
| 32 ref-8 break | 241 | 89% | −654.80 | 0.82 |

**OUT OF SAMPLE — the test that killed three other candidates this week:**

| window | none | sweep |
|---|---|---|
| 05-07 Aug | −1,223 / PF 0.56 | −1,261 / PF 0.56 |
| 17-19 Aug | +692 / PF 1.74 | **+1,297 / PF 5.22** |
| 20-29 Aug *(in-sample)* | +2,184 / PF 1.45 | **+4,333 / PF 2.81** |
| **three windows** | **+1,653** | **+4,369** |

It raises PROFIT FACTOR rather than trade count — 488 against 511, refusing 23 setups
and nearly doubling the money. The 2R target, the volume floor and deliberate spacing all
reversed sign out of sample; this did not.

**What did NOT ship, and why it matters:** law 1 ("the UHV is loud") collapses on his
chart — +99.50 against +2,184.40. Its threshold is a multiple of neighbouring volume,
tuned when those numbers were Blueberry's, which run about a fifth the scale of OANDA's.
It has been worthless since the feed changed.

**Limits.** Three windows. And no law rescues bad tape — 05-07 Aug loses under every one
of the eight.

## ZeeUHV_Diamond v1.14 — his line 42, obeyed at last (2026-09-01)

**magic 88154 · `InpStructStop = 0.50` (five pips) · hold 20m · sweep required**

Zee: *"can you test setting the SL at the last low (retracement's low) 5-7 pips beneath
it maybe"* — then, on the result, *"ok ship the structural stop"*.

LAWS.md line 42 has said this from the beginning. The Diamond never did it: a flat $20
from wherever the first ticket filled, which is why one bad basket cost 8 x 20 x 0.10 x
100 = $1,600 no matter what the chart was doing.

| window | flat $20 | 5 pips structural |
|---|---|---|
| 20-29 Aug *(in-sample)* | +4,337 · PF 2.73 · **DD 18.9%** | +2,579 · PF 1.96 · **DD 9.1%** |
| 17-19 Aug | +3 · PF 1.00 · DD 15.8% | +202 · PF 1.20 · **DD 7.7%** |
| 05-07 Aug | −1,243 · PF 0.59 · DD 37.8% | **−342** · PF 0.84 · **DD 22.2%** |
| **three windows** | **+3,097** | **+2,439** |

**It makes less money — −$658 — and shipped anyway.** It halves the drawdown in every
window (37.8→22.2, 15.8→7.7, 18.9→9.1) and cuts the worst window by 73%. Nothing else
tested this fortnight has touched the bad days at all: the sweep, the hold cap, the 2R
target, the volume floor and deliberate spacing all improved good tape and left the
catastrophes exactly where they were. This account has been to $53.99 once.

Five pips beat his six; both sit inside noise of each other and both inside his stated
5–7.

**A CORRECTION THIS COURT FORCED.** On 28 Aug the D07 variant "tested" this law, went
0-for-4, and I reported *"your structural stop never helps this machine"*. D07 computed
the buffer as `InpLawStructStop * 10 * _Point` — 0.60 became 0.06 in price, six TENTHS
of a pip. It stopped out on almost any tick. That court measured my arithmetic, not his
law. BasedOnLaws has had the units right since it was written (`sl = deep - 0.60`, and
0.60 in price IS six pips) — and BasedOnLaws is the one EA with no catastrophic day.

**The Diamond now, cumulatively:** v1.11 on this window made +2,184 at PF 1.45. v1.14
makes +2,579 at PF 1.96 with half the drawdown — and every change came from a law on
his page that the machine had been ignoring.

## ZeeUHV_Diamond v1.15 — his eye or no trade (2026-09-06)

**magic 88154 · `InpOandaVolume = 1` · `InpOandaStrict = true` · `InpVolFreshSec = 90`**

Zee: *"we donot wish to use broker volume, we want to completely transition to OANDA
volume taken from tradingview. any broker volume trades waste our time"*

**WHAT PROMPTED IT.** He opened Friday's review page, looked at the 04:28 SELL that lost
$123.10, and the chart did not match the trade. The EA logged `UHV 02:23 (vol 87, low
4472.48)` — Blueberry's numbers to the decimal. His own chart shows **150** that minute,
and makes **02:22 (152)** the louder bar. A different candle, a different trigger, a
trade that does not exist on his chart.

**THE SWITCH ALONE WAS NEVER ENOUGH.** `InpOandaVolume` has existed since v1.10 and
defaulted to 0, but flipping it would not have fixed this: `BarVolume()` fell back to
the broker **per bar, silently**, whenever the table lacked a minute. A single decision
could read his chart for the UHV and Blueberry's for the neighbours. Three changes:

* `InpOandaStrict` — a missing OANDA minute returns −1, and `VolWindowWhole()` refuses
  the whole setup. Checked across all `InpTrendLook + InpRetraceBack + 8` bars, because
  checking only the UHV leaves the loudness test, the quieter-than-UHV test and the
  20-bar average reading broker numbers one level down.
* `InpVolFreshSec` — a stalled bridge stands down instead of reverting. The bridge died
  for **61.8 hours** over 5–6 Sep and nothing noticed; without this the EA would have
  run on broker volume the whole time and called the results his.
* Both gates run BEFORE any law, so a feed fault can never be misread as the laws
  refusing a setup.

Levels, stops and fills stay Blueberry's. We trade his broker, we judge his chart.

### The court — same EA, same window, only the feed changes (real ticks, 163 ms)

| window | broker | OANDA + strict | OANDA loose | trades b / s / l |
|---|---|---|---|---|
| 31 Aug – 4 Sep | −555.40 | **−229.40** | −229.40 | 108 / 106 / 106 |
| 17–22 Aug | −1,165.80 | **+377.80** | +483.50 | 256 / 266 / 274 |
| 5–8 Aug *(see caveat)* | −1,245.40 | +869.40 | −270.00 | 198 / 98 / 208 |

**THE CAVEAT, AND IT IS LOAD-BEARING.** The 5–8 Aug row is **not an apples-to-apples
comparison and must not be quoted as one.** `oanda_vol.csv` begins 05 Aug 15:11 and ends
07 Aug 04:26 — 2,108 minutes of a ~4,320-minute window. Strict therefore traded *a
different and smaller slice of time* than broker did; its +869.40 and PF 5.07 are
measured on under half the window and are contaminated by a time-of-day selection
effect. The honest reading of that row is "strict refused the half it could not see",
not "strict earns $1,139".

**The two clean windows carry the finding.** 17–22 Aug has 97% coverage (266 trades
against 274) and still turns **−1,165.80 into +377.80**. 31 Aug – 4 Sep returns
*identical* numbers strict and loose — no holes at all — and still gains **$326**. Both
windows move the same way, and both improve profit factor (0.62→1.20, 0.66→0.82) and
drawdown (3.69→1.38, 3.05→2.21) alongside the money.

This corroborates the four-day live measurement recorded at v1.58: broker +433.90 vs
OANDA +1,358.10, better on 3 of 4.

**REQUIRES A REATTACH.** `InpOandaVolume` already exists on the attached chart with a
stored value of 0; a changed default only applies on a fresh attach. F7 + drag before
the Monday open or it keeps trading on broker volume.

**NEW OPERATIONAL RISK, STATED PLAINLY.** With no fallback, the OANDA bridge is a single
point of failure. It runs ~40 s behind routinely and was dead for 61.8 hours this
weekend. BasedOnLaws, already strict, skipped 6.0% of its bars for this reason and 100%
of Friday's last two hours. A dead bridge is now a dead EA — which is what he asked for,
and it means the bridge's own alerting (GreenAPI, currently 401) is no longer optional.

**RIG TRAP FOUND (worth its own line).** The headless rig silently auto-updated to build
6182 mid-court; every later launch tried to install it, hit a sharing violation and
exited in 2 s with **no report** — which looks exactly like "strict refused everything".
Two windows had to be re-run. Kill the `liveupdate` stubs by PATH (never the Blueberry
terminal) and clear the payload before trusting a court that returns no report.

## LAW 45 as a gate on the Diamond — TESTED, NOT SHIPPED (2026-09-07)

**`InpStopOnLastLow`, default false. Built, measured, left dark.**

Zee: *"the EA keeps performing until there occurs the end of a trend. at the end of the
trend the EA expects the price to go upwards still whereas the price takes a turn
downwards. that last trade is in much loss ... that last losing trade eats up all the
profit"*

His diagnosis is exactly right, and his own LAWS.md line 45 already states the cure:
*"we stop buying, when the last low is broken .. we keep trading until the last low is
safe (unbroken below). Whenever a high is broken, the deepest point (the lowest point)
is the confirmed higher low."* The Diamond has never implemented it. Ported MQL->MQL
from BasedOnLaws' `CamelTrend()`, which has carried the law since 2026-08-23.

**WHY `TrendNow()` CANNOT DO THIS JOB.** It declares an uptrend dead only after TWO new
pivot lows print with the newer below the older, and a pivot needs `InpPivot` bars each
side to confirm. At a top the structure breaks and `TrendNow()` keeps returning +1
through the confirmation lag. That lag is the window the losing trade is taken in.

### THE FINDING THAT COST THE MOST: line 45 is a STATE, not a test

The first implementation asked *"is the close below the last low right now"* at the
moment of the breakout. **0 refusals in 2,763 bars** — 106 trades with the gate off,
106 with it on, identical to the cent. The test was evaluated at the one instant it
cannot fail: a breakout is a candle thrusting UP through a level, while the guard is a
pivot low confirmed at least `InpPivot` bars earlier.

His sentence is a latch. *"We STOP buying, WHEN the last low is broken .. we KEEP
trading UNTIL the last low is safe."* Buying stops at the break and stays stopped until
a high is broken and a new higher low is confirmed under it. At a trend's end the low
breaks, price bounces, and the breakout fires on the bounce — the trade Zee describes,
and the one a snapshot waves through. Rebuilt as `LastLowUpdate()`, run once per closed
bar: break by BODY (his line 13: *"the low must be broken by body not wick"*), resume
only on a body close above the last hump top. Guard only ever rises. Short side mirrored.

### The court — real ticks, 163 ms, OANDA volume, v1.15 strict

| window | off | ON | delta | tickets off/ON | refused | DD off → ON |
|---|---|---|---|---|---|---|
| 31 Aug – 5 Sep | −229.40 | **−12.50** | **+216.90** | 106 / 98 | 8 | 2.21 → 2.14 |
| 17–22 Aug | +377.80 | +215.80 | **−162.00** | 266 / 228 | 38 | 1.38 → **1.70** |
| 5–8 Aug | +869.40 | +869.40 | 0.00 | 98 / 98 | 0 | 0.78 → 0.78 |
| **three windows** | **+1,017.80** | **+1,072.70** | **+54.90** | 470 / 424 | 46 | — |

**VERDICT: NOT SHIPPED.** One window helped, one hurt, one was untouched. The
three-window gain of $54.90 is the residue of +216.90 and −162.00 cancelling — noise,
not signal, on 470 tickets.

The in-sample window is genuinely striking: it refused ONE basket of 8 tickets and that
basket carried −$216.90, turning the week from −229.40 to −12.50. That is exactly the
shape Zee described. But out of sample the same latch refused 38 tickets and gave back
$162, and made drawdown WORSE (1.38 → 1.70). It is not selectively removing the
trend-end trade; it removes good trades at the same rate.

**This is the 2R target's failure repeating** — excellent in-sample, sign-reversed out.
Kept as a dead input with receipts, default false, so the next session does not rebuild
it from his page and read the first window as a result.

**WHAT IS STILL TRUE AND UNADDRESSED.** Law 45 targets the trade that ends the run. It
does nothing about the geometry that makes that trade fatal: last week's live R:R ran
0.05R to 0.63R, median 0.18R, where one full loss erases five and a half wins. Even
with the latch on, the best window is PF 0.99 — break-even, not profitable.

### Rig traps found on the way (all produced a clean exit code and a report file)

1. **Bool sweep syntax.** MT5 needs numeric `0||1||1`; `false||0||true` is rejected with
   *"no optimized parameter selected"*, ends in ~55 s, writes a header-only report.
2. **`sync_experts()` overwrites the rig build.** It copies every `.ex5` from the LIVE
   terminal, including the EA under test. Compile into the rig AFTER the sync or the
   court silently tests yesterday's binary.
3. **Do not verify a build by searching the `.ex5` for an input name.** MQL5 stores them
   encoded — `InpTargetPts` does not appear either. Check the compiled SOURCE, and check
   the optimisation report's COLUMNS afterwards.

A run that tests nothing and a run that finds nothing are indistinguishable except by
the clock: 55 s where 600 s is expected.

## ZeeUHV_Diamond v1.16 — the hump budget (2026-09-09)

**magic 88154 · `InpMaxHumps = 3` · SHIPPED AGAINST THE BACKTEST, ON HIS INSTRUCTION**

Zee, with a drawing of an uptrend labelled *trend begins* / *trend ends*: *"When a trend
starts on 1 minute scale it makes 2..3..X definite camel humps.. after a certain number
of humps the trend expires ... if we stop after the price has made a new trend and the X
number of humps are done, we might be able to avoid the ONE LAST TRADE that is taken at
the end of the trend."*

**WHY THIS MECHANISM IS DIFFERENT FROM EVERY EARLIER ATTEMPT.** `TrendNow` needs two
fresh pivots; law 45 needs the low already broken. Both answer *after* the reversal has
begun — late by construction, which is when the losing trade is taken. Counting FORWARD
from a trend's birth needs no confirmation: the fourth hump is the fourth hump whether
or not the top has printed.

### The measurement that set the number

Instrumented over **113 trends**, 31 Aug – 5 Sep, real ticks:

| humps before the trend flips | trends | cumulative |
|---|---|---|
| 1 | 15 | 13% |
| 2 | 34 | 43% |
| **3** | **25** | **65%** |
| 4 | 11 | 75% |
| 5–9 | 26 | 98% |
| 11, 17 | 2 | 100% |

**median 3 · mean 3.5 · max 17.** His model — *"hump 3 trade, hump 4 hmm maybe it
shifts"* — is what the tape does. He had the number right.

### Why 8 was withdrawn

The sweep's best arm was budget 8: +2,427.30 across three windows, positive in 3/3,
against OFF's +2,287.40 in 2/3. A diff of the deal lists named the single basket it
refused — the 01 Sep 03:28 buy at 4460.34, which is the live −$323.40 trade taken 19
minutes after the 4454.43 buy had just won +$75.30, six dollars higher, at the top of
the same push. Real mechanism, real trade.

**But the trade-by-hump histogram killed it.** Of 28 fires: hump 0 → 14 trades, hump 1
→ 5, hump 2 → 4, hump 3 → 2, humps 5/6/8 → one each. **Budget 8 refuses ONE trade in
28.** Its whole three-window edge rests on a single basket — a placebo that happened to
catch a loser. Zee spotted this before the ledger did: *"i hope u're sure.. because
otherwise this number could be so high that it might result in a loss."*

### What 3 costs, stated plainly

| budget | three windows | windows won | refuses |
|---|---|---|---|
| OFF | **+2,287.40** | 2/3 | — |
| **3 (SHIPPED)** | **+768.10** | 1/3 | ~4-5 of 28 |
| 8 (withdrawn) | +2,427.30 | 3/3 | 1 of 28 |

**This ships knowingly below the backtest.** He read the numbers and chose the rule that
actually implements his law over the one that scores better by doing nothing: *"let's set
it at 3 and activate it on the diamond. this could result in us avoiding trades taken at
the end of a trend where trend starts to shift."* Forward days are the jury.

### The open question this leaves

**68% of fires happen at hump 0 or 1** — right after a direction flip, at the START of a
trend. So the Diamond is not systematically trading late into exhausted trends. But the
counter resets on the ENGINE's direction flip, and `TrendNow` flips when it finally
catches up rather than when a new trend truly begins — so a "hump 0" trade can still sit
at the top of a larger move. If so the theory is right and the instrument is coarse, and
humps counted against the M15 structure (the only other arm to go 3/3 this week) is the
untested version.

Also shipped in this version, all default OFF and each with receipts in the session log:
`InpTrendMode` (0 stale-pivot · 1 CamelTrend · 2 EMA slope), `InpTrendTF` (read the trend
on M5/M15), `InpLastLowMode` (law 45 snapshot or latch), `InpSlMode` (stop at the
defended low), `InpTargetR` / `InpBreakEvenR` (the teacher's 1:2 with breakeven at 1:1 —
REFUSED, 27% win rate against the 33% a 2R design needs), `InpNyOnly` (NY session).

## ZeeUHV_Diamond v1.17 — hump budget 3 -> 2 (2026-09-09)

Zee, hours after v1.16 shipped: *"let's make it 2 instead of 3. what difference would
that make?"*

| budget | aug17 | aug24 | aug31 | three windows | trades | windows won | refuses |
|---|---|---|---|---|---|---|---|
| OFF | +378 | +2,139 | −229 | **+2,287.40** | 762 | 2/3 | — |
| **2 (SHIPPED)** | **+277** | +1,060 | **−507** | **+830.30** | **324** | **2/3** | 9 of 28 |
| 3 (v1.16) | −526 | +1,509 | −215 | +768.10 | 462 | 1/3 | 5 of 28 |

**2 beats 3 on total and on window consistency** — it rescues aug17 (−526 → +277) — but
it is WORSE on aug31 (−506.90 against −215.10), the window that holds the end-of-trend
losses this rule exists to prevent. It blocks hump-2 trades that were paying there.

It is also one tier stricter than his own stated model. He described *"hump 1 trade,
hump 2 trade, hump 3 trade, hump 4 hmm maybe it shifts"*; budget 3 permits humps 0-1-2,
budget 2 permits 0-1. Shipped on his instruction with both tables in front of him.

**Trade count is the thing to watch live:** 324 against the unrestricted 762 over three
windows — roughly a third of setups declined. If the forward days show the trade count
collapsing without the end-of-trend loser disappearing, the budget is cutting the wrong
trades and 3 (or off) is the fallback.

---

## ZeeUHV_Diamond v1.27 — SHIPPED: HIS CAMEL HUMP, READ STRICTLY (2026-09-29)

**magic 88154 · `InpPivot 3` · `InpRetraceFix true` · `InpMaxHumps 3` · `InpReqLaws 0` ·
`InpLots 0.02` · GEOMETRY UNTOUCHED — full report `DIAMOND_WINRATE_2026-09-29.md`**

| | in-sample 08.06→09.16 | full 08.06→09.28 | **UNSEEN 09.17→09.28** |
|---|---|---|---|
| **v1.27** | **97.0% · +$1,881 · 244 tr** | **100.0% · +$2,558.70 · 252 tk / 64 setups** | **100.0% · +$249.10 · 24 tk / 6 setups** |
| v1.18 (what he trades today) | 74.1% · −$1,114 · 274 tr | — | **63.6% · −$534.10 · 22 setups** |

On the unseen days v1.27 beats the shipped machine by **36 points of win rate and $783**.
Full-window run is Zee's own terminal, `XAUUSD.pi`, 20,738,359 real ticks, 100% real ticks,
163 ms delay. Balance drawdown **$0.00**, equity drawdown **$251.60 (0.12%)** — positions did go
underwater and still reached target, which is what distinguishes this from a broken simulation.

**WHAT CHANGED, AND WHO FOUND IT**

* **`InpPivot` 2 → 3 — HIS RULE, and the whole effect.** Three lower highs either side of a
  camel hump instead of two. **+20 points of win rate on its own** (74% → 94%, no other change),
  and **the only change that survived out-of-sample**: pivot 2 scored 63.6% and 66.7% and lost
  money on 09.17-28; pivot 3 scored 100% and made +$249.10.
* **`InpMaxHumps` 2 → 3 — the funnel.** v1.26 instrumented all 14 gates. `TryFire()` runs once
  per bar — 39,834 times — and **`InpMaxHumps=2` refused 37,369 of them, 93.8% of the chart**,
  before any setup rule was consulted. The UHV and breakout tests were never reached. 3 is also
  the model Zee described himself (*"hump 1 trade, hump 2 trade, hump 3 trade, hump 4 hmm"*).
  **NOT 0:** humps=0 looked best in-sample (94%, +$2,490, 374 trades, and 94% in BOTH walk-forward
  halves) and **LOST out-of-sample — 79.3%, −$138.70.** It was the recommended config for an hour;
  the unseen days killed it. v1.17 predicted this on 2026-09-09: *"if the trade count collapses
  without the end-of-trend loser disappearing, the budget is cutting the wrong trades."*
* **`InpReqLaws` 4 → 0 — the sweep costs money and buys nothing.** −$420 and −34 trades for zero
  win rate. **It is not from LAWS.md**; it was added in v1.12, measured at pivot 2 with the broken
  detector. Out-of-sample it made no difference at all.
* **`InpRetraceFix` false → true.** `RetracementOrigin()` returned the MOST RECENT body to break
  the last green's low instead of the FIRST, so the UHV window was the tail of the pullback.
  Measured on the EA's own `[LAWX]` log: **`origin == UHV` in 100 of 155 fires (65%)** — "the
  largest red volume" was a comparison of ONE candle. Adds +2 points and +$532 on top of pivot 3.
  **Shipped only as a component:** alone it scored 89% in-sample and **66.7% out-of-sample**.
* **`InpLots` 0.10 → 0.02 — his call, on margin arithmetic.** `XAUUSD.pi` carries a **10% margin
  rate** (Initial 0.1000000, ~$41,522.90/lot) which **overrides the account's 1:500**. One 0.10
  ticket costs **$4,152**; baskets run 2–6 tickets, so a six-ticket basket at 0.10 would need
  **$24,913**. At $5,000 the tester opened ONE ticket and **skipped half the setups outright**
  (6 taken instead of 12) — measured, not theorised, in reports `_a`/`_b`.

**NO GEOMETRY WAS CHANGED.** `InpStructStop` 0.50 (his five pips), `InpTargetPts` 1.0 (his
dollar), `InpMaxHoldMin` 20. Nothing was bought with a wider stop — the entire gain is detection
and gating.

**WHAT WAS REFUTED TODAY** (all measured, all default OFF): the four-indicator jury
(`InpJuryMode`, v1.20); the "breakout must succeed immediately" bail (`InpBailSec`, v1.21 —
97%→63%, −$1,860, worse than doing nothing); `InpFailCandles` 3 (97%→70%); his momentum-candle
clause at 0.70 (`InpBreakBodyMin` — 282→198 trades, +$1,890→+$691, and it cuts the BIG winners);
OANDA colour (`InpOandaColour`, −$21); camel humps on his prices (`InpOandaPrice`, untested —
v1.24's guard compared `PERIOD_CURRENT` against `PERIOD_M1` and never ran; fixed in v1.25).
**Exit interference is now refuted FOUR independent ways** — the Watcher, the volume fade,
FailCandles and the bail.

**THE LIMIT, STATED PLAINLY.** 46 of the 64 setups sit inside the window this was tuned on; the
genuinely unseen evidence is **six setups**. A 100% win rate is an extraordinary claim and six
setups is ordinary evidence. `oanda_vol.csv` begins 2026-08-05 and `InpOandaStrict` refuses every
minute before it, so **2026.08.05 → 09.28 is the entire testable world** — there is no more
history to validate against, only forward time. Frequency is also far below his own: **2.9 setups
per active day (22 of 38 weekdays) against the 50+ he takes by hand**, and fully opened up the EA
finds ~19.5/day but wins only 76% of them and loses $13,178. **His selection among the same setups
is still much better than the machine's, and closing that gap is worth more than any dial.**

**ZEE MUST REATTACH.** The Journal must read `[DIA] ZeeUHV v1.27 - pivot 3 - retraceFix ON -
humpBudget 3 - sweep off ...`. Every field in that line is read back from the live inputs, so it
cannot claim a configuration the binary is not running.

## ZeeUHV_Diamond v1.19-1.23 — THE DETECTION AUDIT (2026-09-29)

**magic 88154 · NOTHING SHIPPED AS A DEFAULT — every new input is OFF · full report:
`DIAMOND_WINRATE_2026-09-29.md`**

Zee: *"try to increase the Winrate of the EA to maximum possible"*, then *"i need the 94% or
more config. even if its 99%"*, then — after the numbers — *"i want you to loop until u've
fixed the retracement logic, the camel humps, the ultra high volume candle, the breakout being
a low volume momentum candle"*.

**THE CORRECTION THAT MATTERS MOST: the Diamond's 90% is a nine-day number.** The
`DIAMOND_GEOMETRY_2026-09-17.md` row (90% / +$488 / 82 trades) reproduces exactly and is a
slice. On the full window it is a different machine:

| window | trades | WR | net |
|---|---|---|---|
| 09.08 → 09.17 *(that doc)* | 82 | **90.2%** | +$488 |
| **08.06 → 09.16 (39,834 bars)** | **274** | **74.1%** | **−$1,113.80** |
| **his real fills, Aug 20 → Sep 21** | **735** | **78.4%** | **−$1,703.40** |

The tester and the live account agree. **No configuration tested on the full window is
profitable**; the best is −$232.

**THE WIN RATE IS PURCHASABLE AND WORTH NOTHING.** flat $200 stop / 600-min clock gives
**97.0%** (227W/7L, 234 trades) and **−$2,140** — because six of the seven losses are ONE
basket, 2026.09.01 15:21, each −$780.60, exited on the clock after ten hours. That basket is
the entire loss and the entire $4,682 drawdown. A coin at that geometry wins ~99%; at the
shipped geometry a coin wins 81.3% where the EA wins 74.1%, so **the entry is 7.2 points worse
than random** — NullEntry's August verdict, re-confirmed on real ticks at the current version.
Lot size cannot help: it multiplies +$2,545 and −$4,683 identically.

**HIS FEB 11 IS A DIFFERENT ANIMAL, and it is the only real edge in the record.** His own
broker report (5118408, 69 positions, 0.10 lots): 94.2%, avg win 1.54 of gold, **avg loss 0.16**,
no stop on any row, all four losses held exactly 25 min and closed ≈ break-even, median winner
1.0 minute. A coin at *his* geometry wins **9.4%**. He beat it by 84.8 points, and it lived in
the exit.

**THE THREE DETECTION DEFECTS — his diagnosis, confirmed by measurement:**

1. **`InpRetraceFix` — the UHV was never chosen.** `RetracementOrigin()` returned the most
   recent breaking body, not the first, so the UHV window was the pullback's tail. From the
   EA's own `[LAWX]` log, **155 fires: `origin == UHV` in 100 of them (65%)**, ≤2 candidates in
   75%, median gap 0 minutes. LAWS.md wants the loudest red *among all of them*.
2. **`InpOandaColour` — colour came from Blueberry, volume from OANDA.** His words:
   *"on OANDA volume, the colors are the correct ones we look for"*. 15.0% of 43,434 OANDA bars
   have a body under 0.20 of gold against a documented 0.85 feed difference, so their colour
   depended on which feed was asked. Now read from `oanda_bars.csv`, with misses counted.
3. **`InpBreakBodyMin` — the breakout had no momentum test at all.** LAWS.md clause (a) wants
   body/range ≥ 0.70 on the breakout; `BreakoutIsBar1()` tested colour, crossing and volume
   only, while `InpUhvBodyMin=0.5` applied a body floor to the **UHV**, which his page never
   asks for. The test existed on the wrong candle at the wrong threshold.

Clauses (b) quieter-than-UHV and (c) shares-body-with-the-high are **correct as written**. The
camel humps are faithful to his page but **draw their pivots from broker highs and lows** — the
obvious next fix, deliberately left out so these three can be attributed.

**`v1.19` is a pure speed fix** — the tester no longer re-reads all 43,434 rows of
`oanda_vol.csv` once per simulated bar. Baseline re-ran at **82 / 90.24% / +$488, identical**,
which is the only thing that makes it safe. `v1.20` added his four-indicator jury
(`InpJuryMode`), `v1.21` the bail (`InpBailSec`/`InpBailAt`).

**THE EXIT IS NOW CLOSED AS A DIRECTION — four refutations.** the Watcher (93%→64%), the volume
fade (39 of 45 lost), **`InpFailCandles` 3 (97%→70%, −$2,140→−$232)** and **`InpBailSec` 300/−2.00
(97%→63%, −$1,860, worse than doing nothing)**. Anything that closes a trade between the stop
and the target costs more than it saves.

**Rig note that changes how every past number should be read:** the rig's demo login
`12654799` is dead (Zee confirmed by hand). A single backtest tolerates it and proceeds after
the agent's environment-sync **times out** — `Environment synchronized in 0:09:09.813. Test
passed in 0:00:01.068`. **So a "13-minute run" in this ledger is 9 minutes of timeout and one
second of testing**, window length is nearly free, and **optimisation does not work at all**
(it waits on the sync forever). Reviving any valid login turns the loop from 6 configs/hour
into ~40.

## bread_winner v1.03 — the New York 8:00 AM momentum minute as a filler (2026-10-14)

**Who:** Zee: *"can you check if we can use thesee times 8:00–8:30 AM New York. for the bread_winner EA .. maybe the
momentum can help us because it relies on momentum"*, then *"yes ok let's go with the burst minute"*.

**What:** a new trigger, `InpTrig` 128 (default now 165 = 37 + 128). Between **8:00 and 8:45 AM New York** (covers the
8:00 and 8:30 candles all year; server time − 7 h), a closed 1-minute candle with a **body ≥ 60%** of its range and a
**range ≥ 1.5× ATR(14) of M1** takes the day's shot **in its own direction**. It only fires when nothing else has fired
that Pakistan day, so it fills empty days. Same geometry: 0.12 lots, TP $1, SL $8, re-anchored to the fill. Trade
comment "Bread v1.03 NYBURST". Built by `build_bread_final.py` + `bread_ny_patch.py` (the same edits as the research
copy `mt5/bread_nymom.mq5`; the generator check confirmed identical output).

**Receipts** (MT5, Axi XAUUSD_TK real ticks, 6 Jan – 8 Oct, scored by Pakistan day):

| | Bread days (≥ $10) | Red | No shot | Net |
|---|---|---|---|---|
| Full year, 200 ms | **181 / 196 (92.3%)** (v1.02: 172) | 13 (9) | 1 (14) | +$1,407 (+$1,712) |
| Jan–Jun, 200 ms | 116 / 125 (109) | 7 (4) | 1 | +$900 (+$1,141) |
| Jul–Oct, 200 ms | 65 / 71 (63) | 6 (5) | 0 | +$521 (+$584) |
| Full year, random delay | **173 / 196 (88.3%)** (164) | 15 (11) | 1 (15) | +$1,295 (+$1,472) |
| Jul–Oct, random delay | 64 / 71 (61) | 7 (5) | 0 (3) | +$400 (+$556) |

The burst shots themselves: 41 a year, 37 won, +$95. Net falls because on some days the burst takes the shot that a
later, better Diamond / VSISA shot would have taken. On their own the momentum shots LOSE (burst alone −$297, the M15
candle alone −$1,130; PULSE minute only 28 shots). Zee chose more bread days over money.

**Caution:** 8:30 AM New York is US news time. The M15-candle variant lost −$450.60 on Fri 4 Sep 8:30 (jobs report,
a jump through the $8 stop). The burst version did not trade that day, but a news gap can hit it.

Compiled in the Axi terminal and the three rigs: 0 errors (1 old warning in bread_vsisa2.mqh).

## bread_winner v1.02 — VSISA_Pullbacks as a late fallback (2026-10-14)

**What changed:**
- `InpUsePb = true`, `InpTrig = 37` (Diamond + VSISA + Pullbacks), `InpPbFrom = 22`.
- If no shot has fired by PKT 22:00, a VSISA_Pullbacks setup may take the day's shot.
- Everything else is v1.01 ($8 stop, 0.12 lots, re-anchored to the fill).

**Why:** on its own Pullbacks is random-level here. As a late fallback it filled 8 empty days with no extra red
day. 21:00–23:00 is a plateau (171 / 172 / 169 bread days), and it held in both halves:
- Jan–Jun: 109 / 125
- Jul–Oct: 63 / 71

**Receipts** (own defaults, scored by Pakistan weekday):

| Run | Bread days (≥ $10) | Red | No shot | Net | Per day | Worst day | DD |
|---|---|---|---|---|---|---|---|
| Full year, 200 ms | **172 / 196 (87.8%)** | 9 | 14 | +$1,712 | $8.74 | −$134 | $338 |
| Full year, random delay | 164 / 196 (83.7%) | 11 | — | +$1,472 | — | — | — |
| Jul–Oct, random delay | 61 / 71 (85.9%) | 5 | — | +$556 | — | — | — |

Compiled in the Axi terminal: 0 errors (checked before this entry). Not attached.

## bread_winner v1.01 — $8 stop, 0.12 lots (2026-10-14)

**What changed:**
- `InpShotSl` 6 → **8** and `InpShotLots` / Diamond lots 0.11 → **0.12**.
- A win is about $11.52, which stays ≥ $10 even when the target fill slips.
- Same scouts, same one-shot-per-PKT-day policy.

**Why** (report §36):
- In the one-shot policy the wider stop raised win rate, bread days **and** profit, in both halves:

  | Stop | Bread days | Red | Net |
  |---|---|---|---|
  | $6 | 157 | 16 | +$1,163 |
  | $8 | 163 | 9 | +$1,481 |
  | $9 | 164 | 8 | +$1,505 |

- $8–10 is a plateau; $8 is its most conservative point.
- This touches Zee's "never buy win rate with wider stops" rule. It's shipped because expectancy rises with the
  win rate here; it isn't bought from it.

**Receipts** (own defaults, scored by Pakistan weekday):

| Run | Bread days (≥ $10) | Red | Net | Per day | Worst day | DD |
|---|---|---|---|---|---|---|
| Full year, 200 ms | **164 / 196 (83.7%)** | 9 | +$1,615 | $8.24 | −$134 | $338 |
| Full year, random delay | 156 / 196 (79.6%) | 11 | +$1,464 | — | — | — |
| Jul–Oct, random delay | 59 / 71 (83.1%) | 6 | — | — | — | — |

Compiled in the Axi terminal (0 errors) with all five `bread_*.mqh` files, including `bread_vsisa2.mqh` (a second VSISA scout, off). The first Axi compile of v1.01 failed because that file was missing from the terminal folder; fixed in the next commit, and the full year re-confirmed: 164 bread days, +$1,615.27. Not attached.

## bread_winner v1.00 — one perfect shot a day for $10 (2026-10-14)

**Who:** Zee: *"The EA takes 1 trade -> 1 perfect shot -> then it ends the day -> at the end of the day i withdraw
the money made by that EA ($10)"*, *"the only evaluation criteria the EA needs to pass: earn $10 per day
consistently everyday"*, *"you're allowed to take 0.01, 0.1 or even 1 lot"*.

**What:**
- `mt5/bread_winner.mq5` v1.00 (`build_bread_final.py` ← `build_bread_shot.py` + `build_bws_pb.py`) holds
  scout engines:
  - **Diamond** (M1, magic 88392)
  - **VSISA** (M5, never trades itself, magic 88391)
  - **Saad, VSISA_Pullbacks:** off
- **The shot:** at most one per Pakistan day. It's the first VSISA setup (looser settings) or the first Diamond
  setup after PKT 17:00. 0.11 lots, TP $1, SL $6, re-anchored to the fill, magic 88393.
- **Files that must sit next to it:** `bread_saad.mqh`, `bread_vsisa.mqh`, `bread_dia.mqh`, `bread_pb.mqh` and
  the four `Vsisa*.mqh` files.
- **Where it's compiled:** the Axi terminal. Not attached.
- **Knowledge base:** `KNOWLEDGE_BASE.md` (new).

**Receipts** (XAUUSD_TK + $4/lot, $10,000, own defaults, scored by PKT weekday):

| Run | Bread days (≥ $10) | Red | Net | Per day | Worst day | DD |
|---|---|---|---|---|---|---|
| Full year, 200 ms | 157 / 196 (80.1%) | 16 | +$1,163 | — | — | — |
| **Full year, random delay** | **151 / 196 (77.0%)** | 15 | +$1,219 | $6.22 | −$69 | $377 |
| Jul–Oct, random delay | 57 / 71 (80.3%) | 6 | +$521 | — | — | — |

**How it was chosen** (report §36):
- A census of every setup, a 1,400-policy search replayed from MT5 outcomes, and real one-shot confirmations.
- Rejected: ML at both levels (fails out-of-sample), time stops, session/rollover/spread/Friday blocks, and
  structural or wider/tighter stops.

**Caution:**
- **Not yet "every day":** about 1 in 12 weekdays loses about $66, and about 1 in 9 has no setup.
- **Demo first.**

## Trinity_1min v1.00 — three cores, one M1 EA, 0.01 lots, $10+/day (2026-10-14)

**Who:** Zee: *"develop an EA. that works successfully on 1 min scale and with 0.01 lots . no excuses. try in a
loop until you reach this goal ... give me the new 1 min EA that works with 0.01 lots to make daily profit of
$10+"* and *"filter out all bad trades by using trend / volume confirmations from saad and vsisa .. so that the
UHV diamond winrate increases to a very high winrate like 94%"*.

**What:**
- `mt5/Trinity_1min.mq5` v1.00 (attach on XAUUSD M1) holds exact copies of three EAs, each engine's
  timeframe an input:
  - **Saad v1.18:** `TriSaad.mqh`, `S_InpTF` = M15, magic 88370
  - **VSISA v1.30:** `TriVsisa.mqh`, `V_InpTF` = M5, magic 88371
  - **ZeeUHV_Diamond v1.27:** `TriDia.mqh`, `D_InpTF` = M1, Axi volume, magic 88372
- **Lots:** 0.01 everywhere.
- **Diamond filter:** Diamond fires only when the 15-minute efficiency ratio is ≥ 0.45 (`InpDiaMinER`).
- **Generated by** `build_trinity.py` + `patch_trinity_filter.py`.
- **Where it's compiled:** the Axi terminal. Not attached.

**Receipts** (XAUUSD_TK + $4/lot, $500, own defaults):
- **Full year:** +$2,879.64 = $15.40/trading day, DD $97.54. Random delay: +$2,847.59 = $15.23/day.
- **Jul–Oct:** $15.56/day (random delay $15.99).
- **Every month green**; 8 of 10 average $10+ (March $5.47, June $9.61).
- **Diamond:** 94.1% WR for the full year, 100% in Jul–Oct (87.3% / 100% with random delay).

**What failed** (report §35): Saad and VSISA on true 1-minute candles.
- Original settings blew the account.
- 150 Optuna trials reached +$4.11/day on Jan–Jun, but only −$0.08 to +$1.39/day on unseen Jul–Oct.

**Cautions:**
- $10+ is the daily **average**; 4 in 10 days are red.
- About 72% of the profit is Saad's.
- Don't run it beside Saad / VSISA / the hybrids on the same account.

## saad_vsisa_diamond_hybrid v1.00 — the "$288k" setting with the UHV Diamond engine (2026-10-14)

**Who:** Zee: *"this EA with $288,367, compile it and run ML algos on it to tune it to higher profit"*.

**What:**
- `mt5/saad_vsisa_diamond_hybrid.mq5` v1.00 is generated by `monitor/strategy_lab/build_svd.py` from
  `svh_diamond.mq5`. It runs three engines on one **M5** chart:
  - **Saad:** v1.18 rules on M15, magic **88360**
  - **VSISA:** v1.30 on M5, magic **88361**
  - **UHV Diamond:** v1.27 on M1, Axi volume, magic **88362**
- **Defaults:**
  - Saad at 2× lots when VSISA saw a same-direction setup within 240 min (`InpHybSaadGate 3`, `InpHybWinMin 240`)
  - Diamond only during a same-direction Saad/VSISA trade (`InpHybDiaGate 2`)
- **Trade comments:** `SVDia v1.00 SAAD/VSISA/DIA`.
- **Files that must sit next to it:** `svd_saad.mqh`, `svd_diamond.mqh` and the four `Vsisa*.mqh` files.
- **Where it's compiled:** the Axi terminal. Not attached.

**Receipts** (XAUUSD_TK + $4/lot, $25k, 200 ms):
- **Own defaults reproduce the research run:** +$263,366.54, DD $13,572.12 (15.02%).
- **Jul–Oct:** +$86,405 (net ÷ DD 6.64).

**Optuna** (report §33): 120 MT5 trials on Jan–Jun over 14 settings found nothing that beats v1.00 at the same
drawdown. Every higher-profit trial trades bigger. For example, trial 94 made +$699,790 for the full year, but
with a $48,434 drawdown (net ÷ DD 14.4 vs 19.4).

**Caution:** the drawdown is about 2× saad_vsisa_hybrid v1.00's in % terms. Demo first.

## saad_vsisa_hybrid v1.00 — Saad 15-min + VSISA 5-min in one EA (2026-10-14)

**Who:** Zee: *"develop a new hybrid EA which uses the 15 minute saad EA to open a probe trade..."*, then *"what
if the pyramidding inner trade is saad's EA and the outer one is the 5 minute VSISA?"*, *"try loosening the
vsisa version a bit"*, and finally *"ok pick the best variant and call this EA it saad_vsisa_hybrid and compile
this EA"*.

**What:**
- `mt5/saad_vsisa_hybrid.mq5` v1.00 runs two engines on one **M5** chart:
  - **Saad part:** Saad v1.18 rules on its own M15 candles, magic **88350**
  - **VSISA part:** VSISA v1.30 with ML layers on, magic **88351**
- **Both trade on their own.** A Saad trade opens at 2× lots (`InpHybConfMult`) when VSISA opened a
  same-direction trade within the last 60 minutes (`InpHybSaadGate 2`, `InpHybSaadAct 1`, `InpHybWinMin 60`).
- **Trade comments:** `SVHyb v1.00 SAAD [x2] BUY/SELL` and `SVHyb v1.00 VSISA n_i`.
- **Files that must sit next to it:** `saad_vsisa_hybrid_saad.mqh` plus the four `Vsisa*.mqh` model files.
- **How it's generated:** `build_hybrid.py` → `patch_hybrid_stats.py` → `patch_hybrid_blend.py` →
  `build_saad_vsisa_hybrid.py`.
- **Why this variant:** about 50 variants were tested (report §29–31). Gating either engine on the other only
  removed trades. This 60-minute lot boost is the only blend that beat running the two EAs side by side, in
  both periods and with random delay.

**Receipts** (XAUUSD_TK real ticks + $4/lot; Saad 1 lot, VSISA 0.28 lots; $25k):
- **Own defaults, 200 ms:** Jul–Oct +$86,560.10 (net ÷ DD 7.82); full year +$238,730.58 (19.90). Identical to
  the research build.
- **Random delay:**
  - Jul–Oct +$88,194, net ÷ DD 7.26 (side by side: +$77,149, 6.43)
  - Full year +$241,320, net ÷ DD 21.45 (side by side: +$224,258, 19.57)

**Cautions:**
- **Small sample:** only about 28 Saad trades a year get boosted, at 61% WR.
- **Selection:** the 60-minute window was the best of about 7 splits tried, at about 1.4 standard errors.
- **Bigger as a share of the account:** the full-year drawdown is a larger % of the account (17.9% vs 7.0%).
- **Don't double up:** do not attach it on an account that also runs Saad 15-min or VSISA; it already trades
  both.
- **Where it's compiled:** the Axi terminal (`saad_vsisa_hybrid.ex5`). Not attached.

## VSISA v1.30 — live status panel (2026-10-14)

**Who:** Zee: *"when i attach it to the chart. it shows what its doing in real time. is it waiting for setup?
which stage of setup is it in. which candle is it monitoring.. we can't leave the user with a blank chart when
we load the EA until our first trade.. and even after the first trade.."*

**What:** a panel at the top left (`InpDashboard = true`), refreshed every second (`OnTimer`) and at each candle
close. It shows:
- the version, symbol and lots, and which ML layers are on
- **STATE:** waiting for a setup / managing trades / outside trading hours / cooling down / max open trades /
  daily loss stop, plus a countdown to the next candle check
- trend direction and market regime ("HIGH VOL: entries paused" when skipped)
- **the last candle checked**, with a BUY and a SELL verdict: SETUP FOUND, or the stage where it failed. Taken
  from VSISA's own rejection counters: setup bars not one way / no loud setup bar / volume not rising / no
  spread anomaly / no fake break / no reaction / body too small / reaction not quiet / against the trend /
  test failed / target too near / not capped / close not at the extreme / no setup run
- whether a found setup became a trade, was vetoed by the ML filter (with the score), or was refused
- the last meta-label score; open trades with entry, SL, TP, floating $, R reached and the exhaustion reading
- today's funnel (candles checked → setups → ML vetoes → trades) and the top 3 rejection reasons
- **on the chart:** a box around the candle just checked, with a short tag above it

**Display only:** Jul 1 – Oct 8 is identical to v1.29 (+$10,018.82). It's hidden in non-visual tester runs.
Compiled into the Axi terminal.

## VSISA v1.29 — three machine-learning layers on top of v1.28 (2026-10-14)

**Who:** Zee: *"optimize the VSISA EA that runs on 5 minutes timeframe to maximize profits"* and *"apply all the
machine learning methods described in report.md to the VSISA EA on 5 min timeframe to get the best ever result"*.

**What:**
- `mt5/VSISA.mq5` v1.29 = v1.28 + the hooks from `VSISA_ml.mq5` with three layers ON. The models are trained on
  Jan–Jun only by `meta_labeling_system/src/vsisa_train.py` and compiled in as `VsisaMetaModel.mqh`
  (XGBoost classifier, threshold 0.40), `VsisaRegimeModel.mqh` (3-cluster GMM, skip mask 4) and
  `VsisaExhaustModel.mqh` (threshold 0.75).
- `VsisaDrlPolicy.mqh` ships too, but the PPO sizing is OFF: with the filters on it didn't beat a constant lot.
- Banner: `[VSISA] v1.29 (ML: meta 1 thr 0.40, regime skip 4, exhaustion 1 thr 0.75)`. Magic 88201 unchanged.

**Receipts** (XAUUSD_TK real ticks + $4/lot, 0.28 lots, $25k, 200 ms):
- **Jul 1 – Oct 8 (unseen):** v1.29 **+$10,018.82**, PF 3.37, DD $981, worst day −$276, vs v1.28 +$7,378.64,
  PF 1.77, DD $1,987. Random delay: +$10,221.
- **Full year:** +$22,078 (Jan–Jun is in-sample for the models).
- **Optuna** (about 150 trials) found nothing better than v1.28's own settings; all runners-up lost on Jul–Oct.

**Caution:** the 0.75 exhaustion threshold and the final combination were chosen after seeing Jul–Oct results.
Every layer can be switched off with its `Inp*Mode = 0`. Compiled into the Axi terminal with its four .mqh
files. Full results: report.md §28.

## Saad_raw v1.00 — the core Saad strategy with every filter removed (2026-10-14)

**Who:** Zee: *"create an EA version called saad_raw wherein you remove all bells n whistles like filters etc. and just
keep the core raw strategy of SAAD with trailing SL / TP"*.

**What:** `mt5/Saad_raw.mq5`, a fresh ~230-line EA (magic 88303, comment "SaadRaw v1.00"). Setup = pin bar
(wick 0.45 / body 0.60 / nose 0.20) or marubozu (body 0.53) touching the 9 EMA, candle colour = side; entry = the next
candle breaks the high / low by 2 pips; SL 35 pips beyond the candle; TP1 = touch of the 50 EMA (long) or the last
support (short); at TP1 a $2 trail; a long whose 50 EMA is below the entry trails 2x ATR. One trade at a time.
Removed: chop filter, size minimum, $15 risk cap, CTC, partial close, day-close rule, gap cancel, touch tolerance,
hammers / stars, the inverse 50-EMA longs.

**MT5 receipt** (Axi XAUUSD_TK real ticks, 6 Jan – 8 Oct, M15, 1 lot, $25k): **+$76,834**, PF 1.07, max DD
**$76,520**, worst day −$14,062 — vs v1.23 +$211,032 / PF 1.63 / DD $13,119 / −$3,806. Jan–Jun +$50,275, Jul–Oct
+$27,303 (both halves from the build before the stop-retry backoff; trading logic identical). **Research only — do
not attach live**: the filters are what make the strategy tradeable.

## Saad_strategy_15min v1.23 — 1-pip EMA touch tolerance (2026-10-14)

**Who:** Zee asked whether a candle that comes NEAR the EMA should count (the 10:00 server pin bar on 14 Oct missed
the 9 EMA by $0.93): *"can u test what would happen if we included it coz of nearness to the line ?"*, then *"yes test
thoroughly"*, then *"yes ship Saad_strategy_15min v1.23 with InpTouchPips = 1"*.

**What:** `InpTouchPips` 0 → 1. A candle whose range comes within 1 pip ($0.10) of the EMA counts as on it (both
sides, both EMAs). Nothing else changed. The TradingView mirror `pine/saad_15min.pine` got the same default and is on
the chart as "Saad 15min v1.23".

**Receipts** (MT5, Axi XAUUSD_TK real ticks, 6 Jan – 8 Oct, M15, 1 lot, $25k):

| Tolerance | Full year | Jan–Jun | Jul–Oct | PF | Max DD |
|---|---|---|---|---|---|
| 0 (v1.22) | +$202,222 | +$134,541 | +$67,681 | 1.60 | $13,422 |
| **1 (v1.23)** | **+$211,032** | +$138,308 | +$72,724 | **1.63** | **$13,119** |
| 2 | +$209,138 | +$138,872 | +$70,457 | 1.62 | $13,386 |
| 3 | +$208,613 | +$134,382 | +$74,423 | 1.60 | $13,743 |
| 4 | +$202,289 | +$134,437 | +$68,042 | 1.57 | $14,625 |
| 5 / 10 / 15 | +$191,921 / +$183,882 / +$195,014 | | | ≤ 1.53 | ≥ $16,780 |

Random delay, full year: 1 pip **+$210,737** vs 0 pips +$203,260; 3 pips +$208,924. A smooth curve (best at 1, fading
to flat at 4, worse from 5) and better in both halves at 1–2 pips. The shipped file reproduced +$211,032 exactly.
Wide tolerances (the $0.93 miss = 10 pips) LOSE money: −$18.3k.

Compiled in Axi and PXBT: 0 errors. The trading machine runs v1.17: copy the .mq5, F7, re-drag (close any open trade first).

## Saad_strategy_15min v1.22 — the EMA 9 and EMA 50 drawn on the chart (2026-10-14)

**Who:** Zee: *"have you added the EMA lines 9 and 50 .. to the saad strategy EA.. when i attach in on chart it
doesnot show the two lines"*. Until now the lines were only drawn by TradeLifecycle v1.03.

**What** (display only):
- When the EA is attached, it adds the embedded `SaadEMAs` indicator to the chart. The indicator is built into the
  .ex5 as a `#resource`, so nothing else needs installing.
- EMA 9 is thick blue and EMA 50 is thick red. Both use the chart's own timeframe and the EA's `InpEmaFast` and
  `InpEmaSlow`, so they are exactly the lines it trades on.
- `InpShowEmas = true` switches it on. If the lines are already on the chart, they aren't added twice. They are
  removed when the EA is removed, but kept on a timeframe change or an inputs change.
- Skipped in the fast (non-visual) tester, so the trades can't change. They stay identical to v1.21
  (+$202,221.80, 1,169 deals).

Compiled in Axi and PXBT with 0 errors and 0 warnings. The trading machine needs the new .mq5: F7, then re-drag.
Close any open Saad trade first.

## Saad_strategy_15min v1.21 — exit / setup text black, TP1 labels blue (2026-10-14)

**Who:** Zee: *"EXIT #3 Closed $-4.10 should be in black color"*, *"CTC / SL hit text is blue color"*, *"SETUP LONG:
MARUBOZU on 9 EMA this text can be black in color"*, *"TP1: touch of the 50 EMA should be blue in color"*.

**What** (display only, every colour an input):

| Text | Colour |
|---|---|
| "EXIT #n …" label (was green/red by profit) | black (`InpExitTextColor`) |
| "SETUP LONG/SHORT: …" label text | black (`InpSetupTextColor`) |
| "SL price" label and CTC / stop-move notes | black (`InpSlTextColor`, since v1.20) |
| the three TP1 labels | blue (`InpTpTextColor`) |
| setup box, break line, entry arrow, "BUY #n @ price" / "SELL …" label, TP-reached notes | side colour (long dark green, short red, since v1.19) |
| stop lines | red |
| target lines | lime |

The blue CTC / SL text Zee saw is the older v1.17 / v1.18 on his chart; in v1.20+ it's black.

**Check:** the full year is identical: +$202,221.80, 1,169 deals.

**Where it's compiled:** the Axi and PXBT terminals on Claude's PC.

## Saad_strategy_15min v1.20 — stop-loss text in black (2026-10-14)

**Who:** Zee: *"set the Stop Loss text to black on the saad 15 min"*.

**What:**
- The "SL price" label at entry and the stop-move notes (breakeven / trail) are now drawn in `InpSlTextColor`
  (default **black**). They were red / orange.
- The stop **lines** stay red.
- Black is invisible on MT5's default black chart background; change the input there.

**Check:** the full year is identical to v1.18 / v1.19: +$202,221.80, 1,169 deals.

**Where it's compiled:** the Axi and PXBT terminals on Claude's PC.

## Saad_strategy_15min v1.19 — chart colours by side (2026-10-14)

**Who:** Zee: *"set the color of text on chart that says BUY #4 @ 4162.51 .. its currently blue in color. let's make
it green. so what we can do is anything about the LONG trades should be dark green in color. and anything related
to SHORTS should be red in color"*.

**What changed** (display only):
- **LONG elements are dark green** (`InpLongColor`, default `clrGreen`) and **SHORT elements red**
  (`InpShortColor`, default `clrRed`). This covers:
  - the setup box, its break line and its "SETUP LONG/SHORT …" label (were gold)
  - the entry arrow and the "BUY #n @ price" / "SELL #n @ price" label (were blue / orange-red)
  - the TP-reached and next-target notes (were aqua)
- **Kept on purpose:**
  - stop-loss lines red for both sides, and target lines lime, so a stop and a target never look alike
  - the exit label's profit/loss colour
- The comment prefix is now `Saad15 v1.19`.

**Check:** the full year on XAUUSD_TK is identical to v1.18: +$202,221.80, 1,169 deals.

**Where it's compiled:** the Axi and PXBT terminals on Claude's PC (Saad wasn't attached in either). The 2-lot
trading machine still runs v1.17; copy `Saad_strategy_15min.mq5` there to get the colours.

## TradeLifecycle v1.03 — the Saad EMAs on the chart (2026-10-14)

**Who:** Zee: *"the trade lifecycle EA, in this one can you add the two EMAs we use on it. the 50 EMA (thick line
red) and 9 EMA (thick line blue)"*.

**What:**
- `mt5/TradeLifecycle.mq5` v1.03 draws **EMA 50 in red and EMA 9 in blue**, width 3. Inputs: `InpShowEmas`,
  `InpEmaTF` (default M15, the candles Saad trades on), `InpEmaFast`, `InpEmaSlow`.
- **On a lower timeframe**, each bar shows the M15 value of the M15 candle it belongs to.
- **The indicator** is `mt5/SaadEMAs.mq5`, embedded in the EA as a resource (`#resource`), so it installs as one
  file.
- **Housekeeping:** it's added once (not duplicated after a symbol switch) and removed with the EA's drawings
  when the EA is removed.

**Check:** a tester helper (`EmaCheck.mq5`) compared the embedded indicator on an M5 chart with `iMA` on M15:
1,902 bars, 0 mismatches.

**Where it's compiled:** the Axi and PXBT terminals, 0 errors. Re-attach TradeLifecycle (or press F7 → OK) to
load v1.03.

## TradeLifecycle v1.02 — expected TP1 and the 75% breakeven level (2026-10-14)

Zee: *"also show the TP.. what is the expected TP. what is its 75% etc"*.

The Saad EAs never send a take-profit to the broker, so for their trades (magic 88302 / 88330 / 88320) the
analyzer recomputes the EA's own TP1 with the EA's rules:
- **SELL:** the last support (a swing low with 3 candles on each side, within 100 candles, at least 5 pips
  below the entry; 30 pips for the 5-min EA)
- **BUY:** the setup candle (the one before the entry) on the 9 EMA → target the 50 EMA, on the 50 → the 9 EMA.
  The target EMA is drawn bar by bar as a moving line. If it's below the entry (or under the minimum), the
  analyzer shows "no TP1, 2×ATR trail".

**Drawn:** the TP1 line, the **75% line** (where the stop jumps to breakeven), and labels for both. **In the
panel:** the expected TP1, the 75% level, and "at TP1: close half, trail $2" ($4 for the 5-min EA).

**Not yet verified:** a tester check against the TP1 values the EAs logged for five real Axi trades (12–13 Oct)
was started but produced no output before Zee asked to finalize. The `InpVerify` mode is in the code for that
check.

## TradeLifecycle v1.01 — labels that never overlap (2026-10-14)

Zee, with a screenshot of v1.00 (labels piled on the newest candles, the panel's text cut off): *"on the
candles i want clear labels. means they are not overlapping, not overlapping the candles, not labels with each
other."*

**What changed:**
- **Labels are queued, then placed in screen pixels:**
  - each one is measured with `TextGetSize`
  - it starts above the highest wick (or below the lowest wick) of the candles under it, on its preferred
    side, and moves further out until it doesn't touch another label or the panel
  - if neither side fits, it tries the left of its point
  - a dotted leader line joins it to its exact point
- **Re-laid out** on every scroll, zoom or resize (`CHARTEVENT_CHART_CHANGE`).
- **Chart shift on (30%),** so an open trade's labels have room right of the last candle.
- **The panel is sized from the measured text,** so no line is cut off.

No change to what is recorded or analysed.

## TradeLifecycle v1.00 — a trade-lifecycle diagram on the chart (2026-10-13)

**Who:** Zee: *"build a trade analyzer EA … if there's a current position open or the last closed trade … it
explains everything by writing on the chart and drawing labels like trail / tp updates / sl updates … a
lifecycle diagram EA"*.

**What it is:** `mt5/TradeLifecycle.mq5`. **It never trades.**
- **Which trade:** the newest open position, otherwise the last closed one within `InpLookbackDays`. Can be
  limited by `InpMagic` / `InpChartSymbolOnly`, or set to one `InpTicket`.
- **What it draws:**
  - entry and add-on arrows
  - the average entry line, and the SL and TP paths as steps
  - labelled stop moves: breakeven / trail / tightened / **WIDENED** / removed, and TP changes
  - partial closes and the exit, with $ and who/why (EA, desktop, phone, web, stop loss, take profit,
    stop-out, from the deal/order reason)
  - the best and worst price (1-minute candles)
  - Saad EA extras (setup, breakeven time, TP1 time) from their CSV
  - a summary panel with the timeline, net, duration and R
- **The limit it works around:** MT5 stores no history of SL/TP modifications. So the EA records every SL/TP
  change of every open position on the account once a second (plus on each trade event) to
  `Common\Files\TradeLifecycle\<login>.csv`. Trades from before it was attached show only the first stop
  (from the opening order) and the final stop (from the exit deal).

**Receipt:** the Strategy Tester self-test (`InpSelfTest=true`, XAUUSD_TK) scripted a BUY:
breakeven, a 0.5-lot partial, a trail, then a stop exit. The analyzer reproduced every step, with net +$283.50
(0.57 R). Compiled into the Axi and PXBT terminals.

## Saad_strategy_5min v1.01 — a profitable M5 variant: sell only (2026-10-13)

**Who:** Zee: *"find a profitable variant of this EA on 5 minute timeframe using whatever tools you have.
call this EA name_5min"*.

**How it was found** (`monitor/strategy_lab/optuna_5min.py`, study `saad5_janjun`):
- Optuna, about 150 trials over 3 rigs. Every trial was a real MT5 test (XAUUSD_TK real ticks + $4/lot, 1 lot,
  $25k, 200 ms).
- Tuned on Jan 6 – Jun 30 only; fitness = net − 0.5 × drawdown.
- The top 10 were then run on unseen Jul 1 – Oct 8: 7 of 10 profitable there.
- Trial 126 was chosen. It's the best on Jul–Oct, so the pick is flattered by having looked at those months.

**New defaults** (all switches already in the EA):
- `InpBuys=false` (**sell only**)
- `InpMinRangeAtr` 0.55 → 1.10, `InpSlPips` 20 → 15, `InpMaxRiskUsd` 9 → 8
- `InpChopEr` 0.11 → 0.06, `InpChopErLook` 48 → 40
- `InpWickMin` 0.45 → 0.35, `InpMaruBody` 0.53 → 0.58, `InpHamRatio` 2.5 → 2.0
- `InpBreakPips` 2 → 1, $ trails 2 → 4, `InpMinTpPips` 5 → 30, `InpSessFrom` 0 → 8
- comments `Saad5 v1.01 BUY/SELL`

**Receipts** (EA defaults, reproduced to the cent):
- Jan–Jun **+$13,651.25** · Jul–Oct **+$16,505.25** · PF 1.26 · DD $6.0k / $9.9k
- full period with random delay: **+$32,992**, DD $9.4k, 5 of 10 months negative
- runner-up (trial 140): +$23,568, both halves positive

**Cautions:**
- The same settings with **buys allowed make only +$4,457**: the longs lose. Gold fell about 20% over the
  test year, so the edge may be regime-bound.
- The profit is about 1/6 of the 15-min EA's.
- Compiled into the Axi terminal. **Demo first.**

## Saad_strategy_15min v1.18 · pyramiding_max_3 v1.01 — trade comments name the EA (2026-10-13)

**Who:** Zee: *"in the pyramiding EA and the latest EA to say in comments the name of EA so we know
exactly where the trade is coming from.."*

**What changed:**
- **v1.18** writes `Saad15 v1.18 BUY` / `Saad15 v1.18 SELL` as each order's comment (was `saad_long` /
  `saad_short`), through `#define EA_COMMENT`.
- **pyramiding_max_3 v1.01** is built on v1.18 and writes `Saad15-PYR3 v1.01 BUY/SELL`, with add-ons
  `Saad15-PYR3 v1.01 ADD`. It recognises its add-ons by " ADD" in the comment (was the bare `saad_pyr`).

**No trading change.** MT5 receipts, unchanged to the cent (Jan 6 – Oct 8, real ticks, 1 lot, 200 ms):
- v1.18: +$202,221.80
- pyramiding v1.01: +$479,814.52

**Compiled:**
- pyramiding v1.01 into the Axi terminal
- v1.18 **not yet**: v1.17 was attached with an open trade, and recompiling would reload it mid-trade

## Saad_strategy_15min_pyramiding_max_3 v1.00 — v1.17 + scale-in pyramiding (2026-10-13)

**Who:** Zee: *"ATR 0.25×, 5 tiers, ×0.75 add-ons .. +$479,815 this is the result we want to put into:
make it another EA named as *_pyramiding_max_3"*.
**File:** `mt5/Saad_strategy_15min_pyramiding_max_3.mq5`, built by `monitor/strategy_lab/build_pyr_max3.py`.
Magic **88330**, so it can run beside the plain EA (88302). Compiled into the Axi terminal.

**What:** Saad_strategy_15min v1.17, unchanged, plus the pyramid engine copied verbatim from the test EA
`Saad_pyramid`:
- when the trade is **0.25 × ATR(14)** beyond the last entry, add **0.75 ×** the last position's lots
- up to **5 positions**, about 3.05 lots at `InpLots = 1`
- add-ons carry the base trade's stop and close with it; **no breakeven lock**

**Receipts** (XAUUSD_TK real ticks + $4/lot, 1 lot, $25k, Jan 6 – Oct 8):

| Run | Net | PF | Max DD | Worst day | Losing months |
|---|---|---|---|---|---|
| EA defaults, 200 ms | **+$479,814.52** (identical to the test EA) | 1.58 | $41.8k | −$12,338 | 0 |
| EA defaults, random delay | +$468,074.90 | 1.56 | $42.8k | −$13,035 | 0 |

The 200 ms run splits **Jan–Jun +$320,169 / Jul–Oct +$159,646**.

**Caution (report.md §23):** this is bigger size, not a better entry.
- Plain v1.17 at about 3 lots would make about +$607k for the same drawdown.
- Profit per $ of drawdown is 11.5 here vs 15.1 for plain v1.17.
- The worst day is −$12k to −$13k on a $25k account.
- Demo first.

## Saad_strategy_5min v1.00 — 5-minute variant: NOT profitable, demo only (2026-10-13)

Commit `1ad36d0`. Magic 88320. v1.17 rescaled for M5 (risk cap $9, stop 20 pips, choppy window 48).
30 variants on real ticks, tuned Jan–Jun:
- best Jan–Jun +$16,243
- the same settings on Jul–Oct: **−$27,816**

Spread + commission eat M5 moves. Report §11.

## Saad_strategy_15min v1.17 — default lot 1 (2026-10-13)

Commit `e9cfea7`. Zee: default `InpLots` 0.10 → **1.00**. No logic change.
Receipt: +$202,221.80 at 1 lot (Jan 6 – Oct 8, real ticks, 200 ms), PF 1.60, 0 losing months.

## Saad_strategy_15min v1.16 — Zee's rule: 50% at TP1 + breakeven (2026-10-12)

Commit `f14c8b5`. `InpPartialPct` 0 → **0.5**, `InpTp1Be` → **true**. When TP1 is hit, half the trade
closes and the rest's stop is never worse than the entry.
- Ship receipt: **+$202,221.80** at 1 lot, vs v1.14's +$206,705.
- Worst day −$3,806 vs −$3,966; biggest loss unchanged (−$2,570).
- MT5 win rate (per deal) 61% vs 48%.
- Random delay: +$201,922 / +$207,971. Report §8.

## Saad_strategy_15min v1.15 — HTF trend filter switch, OFF (2026-10-12)

Commit `e8dec27`. Adds `InpHtfMin` (H1/H4 trend filter), **off by default**. Tested: costs most of the
profit (H1 +$64k, H4 +$83k vs +$202k). Report §2/§12.

## Saad_strategy_15min v1.14 — min candle 0.55, marubozu 0.53, choppy 0.11 (2026-10-12)

Commit `56e5dcb`. Tuned on Jan–Jun, confirmed on unseen Jul–Oct:
- Jul–Oct **+$68.6k** vs v1.13's +$48.2k
- full period **+$206.7k**, PF 1.62, DD 5.5%, 0 losing months
- random delay +$205k (commit `7f84039`)

Report §0/§3.

## EA_20USD … EA_200USD v1.13 — small-account tiers; M5 "frequent" variant rejected (2026-10-12)

Zee asked for EAs for $20/$40/$80/$100/$200 accounts at high leverage, and for a variant with at
least one trade an hour. Each tier file is `Saad_strategy_15min` v1.13 at a **fixed 0.01 lot**
(Axi's minimum), magic 88310–88314, with its survival numbers in the header. Compiled into the
Axi terminal.

**Survival court:** XAUUSD_TK real ticks, 200 ms delay; one-month runs started at each month
Jan–Sep (9 starts per tier).

The first pass silently ran at 1:400, because axi_rig ignored `--leverage` (since fixed).
Re-run at a confirmed **1:1000**:

| tier | months losing more than half | worst month end | median month end |
|---|---|---|---|
| $20 | 6/9 | −$2.41 | $3.82 |
| $40 | 5/9 | −$2.63 | $0.93 |
| $80 | 2/9 | −$5.44 | $263 |
| $100 | 2/9 | −$3.70 | $283 |
| **$200** | **0/9 (1 losing month)** | **$136** | **$383** |

PXBT XAUUSDp also has a 0.01 minimum lot (contract 100, spread ~17 pts), so the maths is the
same there.

**Why the small tiers fail:** one stop at 0.01 lot costs $8–15. Leverage only changes margin.
Tighter stops, which would make small accounts viable, all lost money on real ticks.

**M5 frequent variant: rejected.** 24 variants on real ticks gave 6–26 trades a day, which meets
the frequency, but the best was +$29k on a $100k deposit at 1 lot over 9 months (PF 1.04), and
most lost. Spread plus $4/lot commission eat the smaller M5 moves.

**v1.13 with random delay (finalist check):** +$167,178 / +$164,925 at 1 lot; +$17,203 at 0.10
lot (max DD 2.0%, worst day −$440).

## Saad_strategy_15min v1.12–v1.13 — real-tick court, the v1.11 fix, SL 35 + hammer 2.5 + wick 0.45 (2026-10-12)

**THE DATA.** Around Oct 10–11, Axi revised its gold history. Since then the tester discards real
ticks for 135,070 of 271,894 Jan–Oct minutes on XAUUSD.pro ("tick prices not matched … every tick
generation used") and invents ticks from the candles. Per month: Jan–Jul 48–68%, Aug 28%,
Sep–Oct 12–13%. Zee's terminal has the same problem since Oct 11; his Oct 9–10 runs show ~92
minutes, which is clean. Re-downloading ticks and candles in the rig did not fix it.

The fix is `mt5/AxiTickClone.mq5`, which builds the custom symbol **XAUUSD_TK** from Axi's 60.4M
real ticks, with Axi's sessions and contract specs. The tester builds candles from those same
ticks, so 0 minutes are discarded. The harness adds $4/lot commission on _TK. Every number below
is on XAUUSD_TK. Synthetic minutes had inflated the strategy: the v1.09 control went from +$187.8k
to **+$151.9k** at 1 lot.

**v1.12:**
- FIX: v1.11 reset `p.resTp1` straight after setting it, which cost ~$39k. Fixed, the rule
  itself still loses −$70k on real ticks, so `InpLongResTp1` defaults OFF.
- A trading call is retried only after a 3 s back-off, or 60 s when the market is closed.
- Quiet CTrade logs in non-visual tests. Agent logs had reached 381–866 MB, and the terminal
  tester log 3.2 GB.
- Variant switches: entry mode (dip / sweep), stop mode (ATR / $), partial close at TP1,
  risk-% sizing with a min-lot guard and margin check, daily loss %.

**v1.13 defaults:** `InpSlPips` 30 → **35**, `InpHamRatio` 3 → **2.5**, `InpWickMin` 0.35 → **0.45**.

Court: 200 ms fixed delay, $100k deposit, 1 lot; tune on Jan 6–Jul 1, holdout Jul 1–Oct 8.

| arm | Jan–Jun | Jul–Oct holdout | full Jan 6–Oct 8 | PF | max DD |
|---|---|---|---|---|---|
| v1.12 base (= v1.09) | +$112,935 | +$37,958 | +$150,893 | 1.36 | 10.0% |
| **v1.13 (SL 35 + ham 2.5 + wick 0.45)** | — | **+$48,220** | **+$167,534** | **1.43** | **9.5%** |
| SL 35 alone | +$117,393 | +$44,291 | +$161,684 | 1.40 | 9.3% |
| shorts with the old exit (`InpShortTouch 0`) | +$124,718 | +$35,475 ✗ | — | | |
| risk cap $20 | +$126,727 | +$41,615 | +$168,342 | 1.28 | 15.1%, worst day −$8.5k |

**Rejected on real ticks:**
- tighter stops: 5–25 pips, 0.5–1.5×ATR, $2–$10 from entry
- wait for a dip after the break: 0/25/50/75/100% into the candle, 1–3 candles
- liquidity sweep then enter: 20 variants, all losing
- partial close at TP1
- break by 0 pips
- 2×ATR stop: PF 2.04 on Jan–Jun, but only +$17k on the holdout
- choppy filter length 12/20, which collapses the result (a fragile setting)
- CTC at 60% or 90%: 75% is a narrow peak

Logs: `monitor/strategy_lab/zee_loop.jsonl`, `zee_oos.jsonl`, `zee_full.jsonl`.

Compiled into the Axi terminal (0 errors); default lots 0.10.

## Saad_strategy_15min v1.10–v1.11 — trade log; TP1 = next resistance for longs with the EMA below (2026-10-12)

**v1.10 — trade log** (`InpLog`, `InpLogCsv`, both on). Zee asked: *"i want to know what the TP was set
to etc. how can i see that?"*. The broker shows `tp: 0.00` because the EA never sends TPs: TP1 is a
trigger for the trail, and TP2/TP3 are watched by the EA.
- **Experts tab:** every event — SETUP, SKIP, ENTRY (SL, $ risk, TP1 rule), CTC, TP1 (price, TP2),
  TPn → TPn+1, day-close shut, and EXIT (reason, best price, number of SL moves, profit /
  commission / swap).
- **CSV:** one row per closed trade in `Common\Files\Saad15_trades_<symbol>_<magic>.csv`. In the
  visual tester the file name ends `_tester`. Nothing is written in ordinary tester runs.
- Checked on Oct 1–8 at 1 lot: the same trades and result with and without logging (+$10,309).

**v1.11 — `InpLongResTp1 true`.** Zee: *"in case of long entry at time of entry if the 50 EMA is below
our entry, then instead of having 0 tp ... we should have the first target as the TP which is the
next resistance level"*. A long whose exit EMA is below the entry, or within 5 pips of it, now gets:
- **TP1** = the newest swing high at least 5 pips above the entry (pivot 3, last 100 candles)
- **at TP1:** the same as an EMA touch — the stop goes to $2 behind the market, then TP2 / TP3
- **CTC** measured toward that resistance
- only if no resistance exists: trail from the entry, as before

Zee's live PXBT trade #58513632 (BUY 1 lot @ 4191.87, closed at 4191.40, −$47) fits this case. Its
stop moved at the first tick of the 04:45 candle: the 2×ATR candle-close trail of a no-TP long.

**NOT yet measured in MT5.** The rig hung during the full-period check and Zee stopped the runs.
Compiled into the Axi terminal (0 errors). Expect a trading change versus v1.09.

## Saad_strategy_15min v1.09 — marubozu body ≥ 50% of the candle (2026-10-12)

Zee: *"let's goto 0.50 (50%) with +$207,274"*. `InpMaruBody` 0.70 → **0.50**: the two wicks may
now be up to half the candle. Pins and hammers are still recognised first.

Sweep (1 lot, Axi M15, Jan 1–Oct 8, no delay; net / PF / max DD):

| body ≥ | net | PF | max DD |
|---|---|---|---|
| 0.95 | +$60.7k | 1.19 | 24.2% |
| 0.90 | +$77.2k | 1.24 | 22.9% |
| 0.80 | +$118.6k | 1.33 | 19.2% |
| 0.75 | +$127.0k | 1.34 | 13.3% |
| 0.70 (old) | +$167.3k | 1.43 | 12.1% |
| 0.65 | +$162.8k | 1.39 | 13.7% |
| 0.60 | +$182.9k | 1.43 | 13.3% |
| 0.55 | +$190.2k | 1.44 | 11.8% |
| **0.50** | **+$207.3k** | **1.48** | **10.3%** |
| 0.45 | +$192.9k | 1.43 | 11.1% |
| 0.40 | +$203.7k | 1.45 | 11.7% |
| 0.35 | +$195.1k | 1.42 | 12.7% |
| 0.30 | +$185.3k | 1.39 | 12.3% |
| no marubozu | +$57.3k | 1.19 | 25.7% |

0.35–0.55 is a plateau, and 0.50 sits in the middle of it.

**Ship receipt** (compiled defaults): 1 lot **+$207,274 · 1,027 trades (5.4/day) · WR 47.6% ·
PF 1.48 · max DD $19,180 (10.3%) · worst day −$4,840 · 1 losing month (Jul −$6.2k)**. 0.10 lots:
+$20,727, DD 4.7%. Tuned on the same nine months it is scored on — expect less live.

## Saad_strategy_15min v1.08 — directional pin bars: TESTED, left OFF (2026-10-12)

Zee: *"if the direction is long then we accept a bullish pinbar only (body on top of wick and
body in direction of breakout) AND we don't accept the inverted pinbar. same for SHORT"*. Added
`InpPinColor`: the pin's body must close the trade's way, green for LONG and red for SHORT.
It works with the existing `InpPinDir` (the long wick points away from the trade). Both stay OFF.

| arm (1 lot, Axi M15, Jan 1–Oct 8, no delay) | net | trades | WR | PF | max DD |
|---|---|---|---|---|---|
| **any pin, the EMA decides (v1.07, kept)** | **+$167,345** | 926 | 47.0% | **1.43** | **12.1%** |
| pin must point the trade's way | +$89,951 | 955 | 45.6% | 1.22 | 22.8% |
| ...and body closes the trade's way | +$124,020 | 834 | 46.6% | 1.35 | 16.0% |
| no pin bars at all | +$89,466 | 629 | 46.1% | 1.33 | 26.6% |

**The "inverted" pins earn about half the profit.** A pin with its wick toward the trade, at the
EMA, is a rejection the market then breaks through. Every month got worse with directional
pins. No trading change in v1.08.

## Saad_strategy_15min v1.07 — $2 trails on both sides; widening tested and rejected (2026-10-12)

Zee: *"ok let's activate: A fixed $2 trail on both sides"*. `InpLongTrailUsd` and
`InpShortTrailUsd` 3 → **2**. Added `InpTrailStepUsd` (0 = off), which widens the trail at each
TP after TP1. Zee asked to test $2 → $3 → $4.

**THE DATA MOVED UNDER US.** Between the v1.06 runs and these, the rig re-synced Axi's gold ticks:
59,886,606 → 59,410,491 ticks for Jan 1–Oct 8, and the report's history quality now reads "n/a".
The same v1.06 build went from +$141,492 to +$158,490 at 1 lot. Compare only arms run on the
same data. Everything below is on the new data.

| arm (1 lot, Axi M15, Jan 1–Oct 8, no delay) | net | WR | PF | max DD | worst day |
|---|---|---|---|---|---|
| $3 fixed (v1.06) | +$158,490 | 46.9% | 1.41 | $18,395 (13.1%) | −$5,340 |
| $3, +$1 per TP | +$154,794 | 46.8% | 1.40 | 13.4% | −$5,340 |
| **$2 fixed (v1.07 ship)** | **+$167,345** | 47.0% | **1.43** | **$17,458 (12.1%)** | −$5,140 |
| $2 → $3 → $4 (Zee's idea) | +$164,413 | 47.0% | 1.42 | 12.3% | −$5,140 |
| $2, +$0.50 / +$2 per TP | +$165,960 / +$161,715 | 47.0% | 1.43 / 1.42 | 12.2 / 12.5% | −$5,140 |

**Widening never helps:** a looser trail after TP2 gives back more. The ship receipt is the
compiled defaults with no overrides: 0.10 lots +$16,734 (DD 4.7%); 1 lot +$167,345.

**Monthly at 1 lot:**

| Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct 1–8 |
|---|---|---|---|---|---|---|---|---|---|
| +$38,448 | +$12,092 | +$15,935 | +$43,525 | −$5,192 | +$13,706 | −$4,818 | +$29,482 | +$17,314 | +$6,854 |

Compiled into the Axi terminal.

## Saad_strategy_15min v1.06 — TP1 → $3 trail, TP2 → TP3 ladder, for LONGs and SHORTs (2026-10-12)

Zee (RULES_EMA_SAAD.md): *"Set TP to next liquidity (last resistance), call this the TP2. If we
reach the TP2 ... set the TP further to TP3 ... last to last resistance <= In essence we'll exit
at the Trailing SL ... do the same for SHORT trades TP"*.

- **LONG:** TP1 = a touch of the exit EMA. The stop goes to bid − $3 and trails. TP2 = the next
  resistance. When TP2 is reached, TP3 = the resistance beyond it, and so on.
- **SHORT (`InpShortTouch 1`, `InpShortTrailUsd 3`):** TP1 = the last support. The stop goes to
  ask + $3 and trails. TP2 = the next support below, then TP3, and so on.
- **TP2 and TP3 are watched by the EA, not sent to the broker.** A broker TP would close the
  trade at TP2 and TP3 could never happen. The exit is the trailing stop, as the rule says. The
  ladder is drawn on the chart: "TP2 reached → TP3 …".

Court (Axi M15, Jan 1–Oct 8, **1 lot**, no delay):

| arm | net | WR | PF | max DD | worst day |
|---|---|---|---|---|---|
| v1.05 (old short exit: lock + ATR trail) | +$147,294 | 41.2% | 1.39 | $22,753 (16.3%) | −$5,859 |
| **v1.06 default (shorts: $3 trail + ladder)** | +$141,492 | 45.2% | 1.36 | **$21,043 (15.3%)** | −$5,425 |
| v1.06, short trail $2 | +$148,471 | 45.8% | 1.38 | $19,839 (14.1%) | −$5,324 |
| v1.06, short trail $5 | +$127,070 | 44.1% | 1.32 | $24,156 (18.8%) | −$5,624 |
| v1.06, both trails $2 | **+$151,069** | 45.8% | 1.39 | **$19,552 (13.9%)** | −$5,227 |

**Readings:**
- **Zee's short rule at $3** costs about $5.8k against the old short exit, but cuts the drawdown
  and lifts the win rate.
- **At $2 for both sides** it is the best seen: +$151k, DD 13.9%. Defaults stay at Zee's $3.

## Saad_strategy_15min v1.05 — the 30-minute no-new-trades rule removed (2026-10-12)

Zee: *"REMOVE the condition: No new setups or entries in the last 30 minutes before the close.
keep the other one"*. `InpNoNewMins` 30 → **0**. Losers are still shut 3 minutes before the close
(`InpCloseLossMins 3`). CTC 75% and the v1.04 long exit stay on.

**Ship receipt** (compiled defaults, Axi M15, Jan 1–Oct 8, **1 lot**, no delay): **+$147,253 ·
895 trades · WR 41.2% · PF 1.39 · max DD $22,753 (16.3%) · worst day −$5,859 · 1 losing month.**
With the old long exit (`InpLongTouch 0`) it reproduces Zee's chosen row exactly: +$138,133, PF
1.37, DD 17.6%.

## Saad_strategy_15min v1.04 — Zee's LONG exit: touch the 50 EMA → trail $3 + TP at the last resistance (2026-10-12)

`mt5/RULES_EMA_SAAD.md` (Zee): *"In case of TP touched 50 EMA -> 1. Activate Trailing SL at 3 USD
less than current price of the market 2. Set TP to next liquidity (last resistance)"*.

`InpLongTouch 1` (default) · `InpLongTrailUsd 3.0` · `InpLongResTp true`. When the bid touches
the long's exit EMA (the 50 EMA, or the 9 EMA for the inverse rule), three things happen:
- the stop goes to bid − $3
- the TP is set at the last swing high at least 5 pips above
- the stop then follows the market $3 behind, tick by tick, in steps of at least $0.10, and never
  moves back

These longs skip the ATR trail. Shorts and no-TP longs are unchanged.

Court (Axi M15, Jan 1–Oct 8, **1 lot**, no delay):

| arm | net | WR | PF | max DD | worst day |
|---|---|---|---|---|---|
| v1.03 default (old long exit) | +$126,863 | 38.1% | 1.34 | $26,625 (21.2%) | −$5,104 |
| **v1.04 default (touch → $3 trail + resistance TP)** | **+$135,759** | 41.5% | 1.36 | **$22,980 (16.6%)** | −$5,859 |
| v1.04, trail $2 / $5 / $8 | +$137,210 / +$124,202 / +$127,448 | — | 1.36 / 1.33 / 1.34 | 16.3 / 18.2 / 18.3% | — |
| v1.04 without the resistance TP | +$135,800 | 41.5% | 1.36 | 16.6% | — |
| v1.04 + `InpNoNewMins 0` | **+$147,253** | 41.2% | **1.39** | $22,753 (16.3%) | −$5,859 |

**Readings:**
- **Zee's long exit beats the old one:** +$8.9k, and the drawdown falls from 21.2% to 16.6%.
- **$2 and $3 trails are equal** within noise; $5 or more is worse.
- **The resistance TP almost never fires** before the $3 trail closes the trade (same result
  with or without it). It is kept because the rule asks for it.
- The 30-minute no-new-trades rule still costs about $11k at 1 lot.

## Saad_strategy_15min v1.02–v1.03 — CTC at 75% of the TP, day-close rules, clearer labels (2026-10-12)

Zee: *"if 75% of TP has been reached, then CTC breakeven the trade moving the SL to Entry price.
Trailing SL should be activated after TP is hit"* and *"0.5 hours before day close don't take a
trade. if a trade is open on day close, if it is profit, keep it open. if a trade is in loss
on day close, then shut it down"*.

- **v1.02 `InpBeTpPct 0.75`:** once price has covered 75% of the way from entry to the TP, the
  stop moves to the entry. The TP used is the support level for shorts, the exit EMA at that
  moment for longs, or a fixed TP if one is set. Longs with no TP are not affected. Exits at the
  entry are labelled "breakeven (CTC)".
- **Trailing after the TP** was already the behaviour (`InpRide`): before the TP the stop stays
  beyond the candle, or at the entry after CTC. Longs with no TP still trail from the entry.
- **v1.03 `InpNoNewMins 30`, `InpCloseLossMins 3`:** the close comes from the broker's own
  trading sessions for the symbol, so the Friday close counts too. No setups and no entries in
  the last 30 minutes. 3 minutes before the close, trades in loss are shut and winners stay open.
  The log reports the counts.
- **Labels:** text now sits 2.5–4 ATR away from the candle, with an arrow pointing back to it.
  Skip notes are off by default (`InpDrawSkips`).

Court (Axi M15, Jan 1–Oct 8, 0.10 lots, no delay):

| arm | net | trades | WR | PF | max DD | losing months |
|---|---|---|---|---|---|---|
| v1.01 (no CTC, no day rules) | +$13,344 | 796 | 42.1% | 1.30 | 6.1% | 0 |
| + CTC 75% | +$13,431 | 865 | 38.7% | 1.35 | 7.3% | 1 |
| CTC 50% / 90% | +$11,864 / +$11,910 | — | — | 1.32 / 1.29 | 7.5 / 10.4% | 1 |
| + CTC + shut losers at close only | **+$13,813** | 885 | 37.9% | **1.37** | **6.3%** | 1 |
| + CTC + no new trades 30 min only | +$12,424 | 855 | 38.8% | 1.33 | 7.4% | 1 |
| **+ CTC + both day rules (v1.03 default)** | +$12,686 | 872 | 38.1% | 1.34 | 7.6% | 1 |

At 1 lot, v1.03 makes +$126,863 with a 21.2% drawdown.

**Readings:**
- **CTC:** 75% is the best of 50 / 75 / 90, but only slightly better than no CTC. It lowers
  the win rate, because breakeven exits lose the spread.
- **Shutting losers at the close helps** (+$382, drawdown 7.3 → 6.3%).
- **"No new trades in the last 30 min" costs about $1,000** over nine months. It ships ON
  because Zee asked for it; `InpNoNewMins=0` switches it off.

## Saad_strategy_15min v1.01 — chart labels for the visual tester (2026-10-12)

Zee: *"put labels on each setup and their exit candles etc. the labels similar to tradingview ...
such that I can see the labels in the strategy tester while testing with visualization = ON"*.

Drawn only in the visual tester or on a live chart (`InpDraw`, `InpDrawSkips`, both on), so
ordinary tester runs are not slowed. Labels are plain text, since MT5 shows no emoji:
- **SETUP** — a gold box around the candle and the break level, with the candle type and EMA.
  The tooltip gives the exit rule.
- **SKIP** — grey notes: not broken in time, stop too far, no support, choppy, market closed.
- **BUY/SELL #n** — an arrow, the SL, and the TP (support level, or the EMA close for longs).
  The tooltip gives the risk in $.
- **Stop path** — red dashed steps before the TP, orange after. "TP reached → trailing" marks
  the TP, and says when the broker refused the lock.
- **EXIT #n** — the reason (stop loss / trailing stop / TP / EMA close) and the $ result, plus a
  dotted line from entry to exit.

No trading change: the compiled v1.01 reproduces v1.00 exactly (+$13,344, 796 trades, Axi M15,
no delay). Compiled into the Axi terminal.

## Saad_strategy_15min v1.00 — the 15-minute variant (2026-10-11)

**`mt5/Saad_strategy_15min.mq5` · magic 88302 · attach on M15 only.** Zee: *"create a variant of
this EA, which i can test on 15 minutes scale ... find out why 15 mins timeframe is losing"*.
The engine is identical to Saad_strategy v4.03. Five defaults change:

| input | M5 EA | 15min |
|---|---|---|
| `InpMaxRiskUsd` | 9 | **15** |
| `InpBreakBars` | 2 | **1** |
| `InpSwingLook` | 300 | **100** |
| `InpShortLine` | 2 (either EMA) | **1 (9 EMA)** |
| `InpDayTargetUsd` | 150 | **0** |

**Why M5 settings lose on M15** (Axi, real ticks, Jan 1–Oct 8, 0.10 lots): −$1,780, 250
trades, 29% WR, PF 0.87, 8 losing months. The EA's own count: of 2,980 setups, **1,907 were
skipped because the stop was more than $9 away**. Every pips/$ input was sized for 5-minute
candles. On M15 the $9 cap keeps only the smallest candles — the quiet, indecisive ones —
and those lose.

**Ship receipt** (compiled defaults, no overrides, no execution delay): **+$13,344 · 796
trades (4.2/day) · WR 42.1% · PF 1.30 · max DD 6.1% · 0 losing months**. At 1 lot:
+$133,444, DD 18.1%. Monthly at 0.10: Jan +2,083 · Feb +871 · Mar +1,004 · Apr +3,914 ·
May +227 · Jun +704 · Jul +710 · Aug +2,122 · Sep +1,030 · Oct (1–8) +679. Only 91 of 188
days were green: fewer, bigger winners than on M5.

**Robustness:**
- risk cap $14 / $16 / $18 → +$10.0k / +$12.3k / +$10.0k; **$20 falls to +$7.5k (DD 15%)**
- PrimeXBT M15, Sep 1–Oct 8: +$1,400 (the M5 settings lost −$1,298)

**The court** (`monitor/strategy_lab/m15_grid/m15c/m15d`, one no-delay run each, at Zee's request):
- 33 + 71 + 18 variants, each one change from the best-so-far
- helped: shorts on the 9 EMA, no day target, a 4-candle pause after a loss, break +4 pips
- hurt: session hours, trend alignment, 2–3 trades at once, breakeven at $3, longer ER,
  dropping pin bars or marubozu

The court used no-delay runs only; random-delay runs are still to do.

## Saad_strategy v4.03 — more than one trade at a time: TESTED, left OFF (2026-10-11)

Zee: *"we should allow our EA to have more than 1 trade at one time.. we don't wanna miss out
on setups"*. New input `InpExtraDir` (0 any side · 1 same side as the open trade · 2 opposite).
Defaults unchanged (`InpMaxPos 1`), so v4.03 trades exactly like v4.02.

Court: Axi, real ticks, Jan 1–Oct 8, v4.02 settings, 3 random-delay runs per arm, averages.

| positions | trades | WR | net | PF | max DD | green days | worst day |
|---|---|---|---|---|---|---|---|
| **1 (shipped)** | 1,349 | 46.5% | **+$15,349** | **1.35** | **7.6%** | **65.5%** | −$593 |
| 2 | 2,077 | 43.4% | +$13,623 | 1.19 | 11.8% | 61.5% | −$869 |
| 3 | 2,560 | 41.7% | +$5,819 | 1.07 | 20.0% | 58.3% | −$1,246 |
| 5 | 2,874 | 41.5% | +$4,727 | 1.05 | 21.1% | 55.9% | −$1,401 |
| 2 + newer setup replaces the waiting one | 2,255 | 43.2% | +$8,991 | 1.12 | 16.2% | 61.0% | −$864 |
| 2, extra only on the same side | 1,896 | 43.2% | +$13,348 | 1.21 | 10.0% | 60.6% | −$844 |
| 3, extras only on the same side | 2,084 | 43.7% | +$14,065 | 1.21 | 12.0% | 60.9% | −$986 |
| 2, extra only on the opposite side | 2,027 | 42.9% | +$7,456 | 1.11 | 12.0% | 57.3% | −$717 |

**The setups skipped while a trade is open lose money on average** (about −$2.40 per extra
trade at 2 positions). Same-side extras come closest to break-even. Opposite-side extras
(hedging the open trade) are the worst. If Zee wants more trades anyway, the least costly
choice is `InpMaxPos=3, InpExtraDir=1`: +55% trades, about −$1.3k, drawdown 7.6% → 12%.

## Saad_strategy v4.02 — SHIPPED to Axi: the TradingView indicator, ported and tuned (2026-10-11)

**magic 88301 · gold M5 · Axi `XAUUSD.pro` / PrimeXBT `XAUUSDp`.** Zee (while asleep):
*"port these settings to an EA. check how its performing on a daily basis.. does it make us
profit daily? try to tune the EA's settings to see if you can achieve a higher profit / winrate"*
and *"tune it to the max possible. try everything u can."*

**What v4 is.** A rewrite that trades what the indicator `pine/saad_strategy.pine` (v4 engine)
draws. Setup candles:
- pin bars in any direction, with the EMA picking the side
- marubozu
- hammer / shooting star

Longs follow the rule (9 EMA setup → exit at the 50 EMA) and the inverse (50 EMA setup → exit
at the 9 EMA); the exit is a candle close at the EMA. Shorts set up on either EMA and target the
last support at least 5 pips away. Every trade:
- SL beyond the candle
- skipped if the risk is above $9
- "let winners run": at the TP the stop is locked, then a trailing stop takes over
- a waiting setup is cancelled across the daily close

v4.01 added tuning switches, all OFF by default:
- maximum positions; a newer setup replaces the waiting one
- daily loss stop and daily target
- per-candle and per-line switches
- trend, slope, EMA-gap and price-side filters
- spread filter, maximum TP distance
- fixed TP, a "lock $Y at $X" ratchet, time exit, cooldown after a loss

**v4.02 defaults** = Zee's chart settings ([optimal_settings_saad_strategy.md](optimal_settings_saad_strategy.md)) plus six court winners:
- `InpBreakPips` 0 → **2**
- `InpSlPips` 34 → **30**
- `InpTrailMode` → **2** (ATR)
- `InpTrailAtr` → **2.0**
- `InpLockPips` 2 → **0** (lock exactly at the TP)
- `InpDayTargetUsd` → **150** (no new trades once the day made +$150 at 0.10 lots)

**Ship receipt** (compiled defaults, no overrides, real ticks, random delay, $25k, 0.10 lots):

| | trades | per day | WR | PF | net | max DD | green days | worst day |
|---|---|---|---|---|---|---|---|---|
| Axi Jan 1–Oct 8, 3 runs | 1,350–1,366 | 7.6 | 46.0–46.8% | 1.32–1.35 | **+$14,457 – +$15,219** | 6.8–8.0% | 122–126 / 192 | −$588 |
| PrimeXBT Sep 1–Oct 8, 2 runs | 203–207 | 7.2 | 50.7–51.2% | 1.41–1.43 | **+$2,741 – +$2,921** | 3.2% | 22–23 / 30 | −$681 |

**Daily, honestly:**
- **Axi:** not every day is green — 126 green / 66 red. The worst run was 6 red days in a row
  and the worst week −$1,323. 30 of 41 weeks were green; the average day was +$79. 2 losing
  months, both halves of the year positive.
- **PrimeXBT (5 weeks):** every week green; worst day 29 Sep (−$681).

**The court (`monitor/strategy_lab/saad_v4.py`, `saad_v4.jsonl`, `saad_summ.py`; logs
`saad_sweep1..5.log`).**

1. **Random delay makes single runs noisy.** The same build gave +$4.4k to +$7.9k over four
   runs, because one-trade-at-a-time is path-dependent. From sweep 3 on, every arm ran
   **3× with random delay**; the averages are what count. (No-delay runs repeat exactly.)
2. **Zee's chart settings in MT5:** +$5,653 average, WR 44%, PF 1.08, DD 12%, 51% of days
   green. The chart showed 54% WR. The gap is the measured Python/chart haircut again.
3. **Changes that helped** (one at a time, 3 runs each):
   - break must clear the high/low by 2 pips: +$8,763, PF 1.14
   - then ATR × 2 trail: +$11,814, PF 1.18
   - then day target $150: **+$12,191, WR 50.3%, PF 1.28, DD 5.1%, 62.5% of days green**
   - then lock at the TP and SL 30: +$14,770, PF 1.33, DD 7.3%, 64% of days green — the ship
4. **Plateaus:**
   - day target: 100 / 150 / 200 / 250 all fine (+$10.3k – $12.2k)
   - break pips: 2 ≈ 3
   - ATR multiple: 1.75 – 2.5 = +$9.2k – $12.2k, but **1.5 (+$3.1k) and 3.0 (+$4.2k) collapse**.
     Treat 2.0 as the middle of a narrow plateau, not a knife-edge, and expect about +$9–12k.
5. **Win rate is geometry, again.** Fixed TPs win often and lose money (3 runs each):

   | Variant | WR | Net |
   |---|---|---|
   | Fixed TP 10 pips | 86% | −$5,075 |
   | Fixed TP 15 pips | 82% | −$4,763 |
   | Fixed TP 30 pips | 71% | −$3,384 |
   | Lock $0.5 at $2 | 74% | +$4,692 |

   None ships.
6. **Rejected** (single runs, Zee's settings as the base; inside the noise unless large):
   - session hours: 08–17 was −$6.8k worse here, the reverse of v3
   - trend alignment, price side, EMA slope (−$9.5k)
   - maximum TP distance
   - a second or third position (+DD)
   - newer setup replaces the waiting one
   - daily loss stop
   - breakeven at $3
   - wick-only touches
   - "long only when the exit EMA is above"
   - longs only / shorts only (each side alone ≈ $0)
   - no risk cap: **−$2,086, DD 54%** — the $9 cap is essential
   - skipping Monday or Friday
7. **On PrimeXBT's own ticks** (Sep–Oct) Zee's chart settings did best over those five weeks
   (+$3.7k, PF 1.34). The ship (+$2.8k, PF 1.42, DD 3.2%) is the one that holds up across nine
   months on Axi too.

**Rig notes.** With ~3 GB free RAM the portable terminal sometimes hangs *after* a finished test
("tester forced to close"). `saad_v4.py` now times out at 240 s, kills only the rig's terminal,
and retries.

Compiled into the Axi terminal: 0 errors, 0 warnings. **Not attached.** Inputs are stored by
name, so if the v3.20 EA was ever attached, remove it and attach fresh; otherwise the old
hours 08–17 and ER 0.20 would carry over.

## Saad_strategy v3.20 — SHIPPED to Axi: 25-pip stop (2026-10-11)

**magic 88301 · XAUUSD.pro M5 on Axi · defaults: hours 08–17 server (10 AM–7 PM PKT) ·
efficiency ratio ≥ 0.20 · `InpSlPips 20 → 25` · everything else = Saad's rules.**
Zee: *"Yes, commit v3.20 with the 25-pip stop as the default and compile it directly into the
Axi terminal."*

**Ship receipt** (Axi rig, compiled defaults, no overrides, real ticks, random delay, $25k,
0.10 lots, 2026-01-01 → 10-08): **+$5,679 · 272 trades · 65.8% WR · PF 1.66 · max equity DD
$1,135 (4.40%) · a trade on 162 days.** Stop plateau 25–30 pips (court below).
The worst stretch is 20–27 March 2026 (balance −$892, gold's fast slide): setups fired both
ways into a hard trend and stopped out; it is the same cluster in nearly every variant.
Compiled into the Axi terminal: 0 errors, 0 warnings. **Not attached** — Zee attaches it.

## Saad_strategy v2.00 — built from RULES_EMA_SAAD.md, NOT shipped (2026-10-11)

**magic 88301 · EMA 9 / EMA 50 · pin bar or marubozu on the line, enter on the break of its
high/low within 2 candles · long TP = candle touches 50 EMA · short TP = last swing low ·
SL 20 pips ($2.00 gold) beyond the candle.** v1.00 (EMA 9/15, my own reading before the
rules file existed) lost −$6,196 / PF 0.89 and is superseded.

Court (Axi rig, XAUUSD.pro M5, real ticks, random delay, $25k, 0.10 lots, Jan 1 → Oct 8):
rules as written **+$2,112 · 1,536 trades · 58% WR · PF 1.04 · DD 12.3% · 5 losing months**.
Shorts carry it (+$3,103, PF 1.09, DD 6.3%); longs lose (−$1,928, PF 0.93). The rules'
breakeven-at-$3 test HURTS: price-move $3 → −$1,530, profit $3 → −$352. Longs with no
"50 EMA above" condition +$2,591 but DD 21%; pins only (no marubozu) +$83; M15 +$1,152, DD 20%.
No edge strong enough to ship. Harness: `monitor/strategy_lab/saad_court.py`.

**v3.00 (same day) — the suggested fixes, each an input, all OFF by default.** Same court:
| variant | trades | WR | net | PF | DD |
|---|---|---|---|---|---|
| rules | 1,536 | 58% | +$2,112 | 1.04 | 12.3% |
| pin either wick direction | 1,559 | 58% | +$2,227 | 1.04 | 13.3% |
| breakeven at 1R | 1,589 | 57% | +$1,288 | 1.02 | 10.9% |
| trail last 2 candles | 1,833 | 51% | −$2,010 | 0.96 | 13.5% |
| long TP = last swing high | 1,423 | 55% | −$766 | 0.99 | 17.8% |
| SL 1.5×ATR | 1,328 | 68% | −$2,725 | 0.96 | 33.3% |
| SL prior swing + 5 pips | 1,331 | 67% | +$2,414 | 1.04 | 21.1% |
| trend EMA9 vs EMA50 | 424 | 55% | +$3,462 | 1.20 | 4.7% |
| **hours 08–17 broker** | **669** | **63%** | **+$6,056** | **1.28** | **5.4%** |
| hours 10–19 | 658 | 63% | +$4,718 | 1.19 | 9.3% |
| hours 07–18 / 09–16 | 798 / 508 | 61 / 62% | +$4,815 / +$2,986 | 1.17 / 1.18 | 8.2 / 6.1% |
| candle ≥ 1×ATR | 975 | 64% | +$2,089 | 1.06 | 8.1% |
| all suggestions at once | 117 | 74% | +$2,405 | 1.39 | 5.4% |

**The trend filter silently removes every long:** the rules take a long only when the 50 EMA
is above the candle, and the filter wants EMA9 > EMA50 — never both (longs-only + trend = 0
trades). Best: **hours 08–17, nothing else** — +$6,056, PF 1.28, positive both halves
(Jan–Apr +$4,457, May–Oct +$1,599), losing June (−$255) and August (−$358). Within it shorts
+$4,627 (PF 1.36) vs longs +$1,245 (PF 1.13). Defaults still = the rules; not shipped.

**v3.10 — chop filters** (Zee: *"we want to avoid choppy markets"*), all off by default, tested
on top of hours 08–17 (base re-run +$5,816 · 669 tr · PF 1.27 · DD 5.6%):
efficiency ratio ≥0.20 **273 tr +$4,960 PF 1.57 DD 4.4%** · ≥0.30 124 tr +$2,687 PF 1.68 ·
≥0.40 45 tr +$754 · EMA crosses ≤1/≤2/≤4 in 20: +$4,659 / +$6,032 / +$5,972 (PF 1.25–1.29) ·
50 EMA slope ≥1/2/4 pips: +$5,227 / +$4,971 / +$4,874 (PF 1.25–1.28) · ADX ≥15/20/25:
+$4,791 / +$5,286 / +$3,766 (PF 1.22 / 1.31 / 1.30). Only the efficiency ratio clearly lifts
quality, at the cost of frequency (~1.3 trades/day vs ~3). Blueberry/PrimeXBT runs dropped on
Zee's call ("stick to 1 broker"); Blueberry serves real ticks only from Sep 2026 (35% real).

**v3.10 SHIPPED AS THE BASELINE (2026-10-11, Zee: "commit v3.10 as the new baseline").**
Defaults now `InpSessFrom 8` · `InpSessTo 17` (Axi server time, UTC+3 = 10 AM–7 PM PKT) ·
`InpChopEr 0.20`; every other variant stays off. Ship receipt with NO input overrides:
**+$4,801 · 273 trades · 62.6% WR · PF 1.55 · DD $1,135 (4.42%)** — the same 273 trades as the
court row. Not attached anywhere; Axi demo only after the v3.20 tests.

**v3.20 court (2026-10-11) — Zee's four tests, each against the v3.10 baseline.** New inputs,
both off: `InpLongMode 1` = MIRROR longs (pin/marubozu on the 50 EMA, EMA9 > EMA50, TP last
swing high) · `InpTpPips` = fixed TP for both sides.
| test | trades | WR | net | PF | DD | Jan–Apr / May–Oct | losing months |
|---|---|---|---|---|---|---|---|
| v3.10 baseline | 273 | 63% | +$5,012 | 1.58 | 4.4% | +$3,781 / +$1,230 | 2 |
| 1 mirror longs | 210 | 59% | +$3,297 | 1.42 | 4.5% | +$2,272 / +$1,025 | 3 |
| 2A TP 30 pips | 289 | 71% | −$343 | 0.95 | 5.2% | −$378 / +$35 | 5 |
| 2B TP 40 pips | 286 | 69% | +$992 | 1.14 | 4.4% | +$176 / +$815 | 5 |
| 3A SL 15 pips | 274 | 59% | +$4,251 | 1.48 | 4.4% | +$3,488 / +$763 | 3 |
| **3B SL 25 pips** | **271** | **65%** | **+$5,654** | **1.66** | **4.4%** | **+$4,119 / +$1,534** | **1** |
| SL 30 pips | 271 | 66% | +$5,760 | 1.67 | 4.4% | +$4,145 / +$1,615 | 1 |
| SL 35 pips | 271 | 66% | +$5,177 | 1.57 | 4.4% | +$3,763 / +$1,414 | 2 |
| 4 shorts only | 145 | 65% | +$3,381 | 1.73 | 4.4% | +$2,655 / +$726 | 2 |
| shorts only, SL 25 | 144 | 67% | +$4,021 | 1.91 | 4.4% | +$3,144 / +$876 | 2 |
| mirror + TP 30 / 40 | 231 / 224 | 77 / 72% | +$1,330 / +$1,689 | 1.30 / 1.33 | 2.1 / 2.9% | | 3 / 3 |
| longs only: rules / mirror | 139 / 81 | 60 / 46% | +$1,452 / −$351 | 1.34 / 0.91 | | | 6 / 6 |

Findings: the mirror longs LOSE on their own (PF 0.91) — the rules' counter-trend longs
(+$1,452) are better. Fixed targets lose to the structural ones (TP 30 is negative).
**The stop is a plateau at 25–30 pips** (15 < 20 < 25 ≈ 30 > 35): +$5,654–5,760, PF 1.66–1.67,
one losing month. The max-drawdown event ($1,135.40) is the same cluster in almost every arm.
Shorts-only has the best PF (1.91 at SL 25) but half the trades and less money.

## VSISA v1.28 — the looser fade ships: 288 trades instead of 163 (2026-10-10)

**magic 88201 · XAUUSD.pro M5 on Axi · `InpFadePct 0.60 → 0.65` · `InpFadeLook 4 → 5`**

Zee: *"ok ship it"* — for his ask *"we can take as many setups as possible within a single
day.. so we're not kept waiting all day long"*.

**Ship receipt** (Axi rig, v1.28 compiled defaults with no overrides, real ticks, random delay,
$25k, 0.28 fixed lots, 2026-01-01 → 10-08): **+$17,745 · 288 trades · 43.8% WR · PF 1.86 · max
equity DD $1,679 (4.08%) · a trade on 141 days (was 104).** The same settings in the night's
court read +$19,417 / PF 1.96 — random delay alone. Against v1.27's +$17,486 / 163 / 2.65%:
77% more trades, the same money, more drawdown. Every cell of the 0.60–0.75 × 4–6 fade grid
was profitable; 0.65/5 led it and beat 0.60/4 in both halves of the year.

**Compounding stays OFF (`InpCompoundBase = 0`) — a change from what Zee approved.** He
approved "fade 0.65/5 + compounding at 25000". The pre-ship run with both as defaults gave
+$19,390 at **6.63% DD** ($2,879), PF 1.66: 9% more money than fixed lots for 70% more drawdown,
because lots had grown to 0.49 by the weak late months. On v1.26's fade compounding had kept
DD flat (3.85% vs 3.8%); with this fade it does not. It is one input away for whoever wants it.

**ZEE MUST REFRESH + REATTACH.** Navigator → Expert Advisors → right-click → Refresh; the
Journal must read `[VSISA] v1.28 - setup AUTO ...`. In the tester, reset inputs to defaults
(MT5 reuses cached inputs) — `InpFadePct` must show 0.65 and `InpFadeLook` 5.

## VSISA v1.27 — other markets, lot-step fix, and the more-trades court (2026-10-09)

**magic 88201 · defaults unchanged on gold (`InpPtsScale = 1.0` → byte-identical: 163 trades)**

Zee: *"let's aggressively find more trades"*. Two code changes, both inert on gold:
- **`InpPtsScale`** multiplies every point input (stop buffer, floor, cap, fixed target,
  retrace tolerance) so another market runs at gold's proportions.
- **Lots snap to the symbol's volume step.** US30's step is 0.1, so a fixed 4.33 lots was
  refused on every trade ("10014 invalid volume") and the first US30 run fired zero.

**Court** (Axi rig `C:\mt5_rig_axi`, real ticks, random delay, $25k, Jan 1 → Oct 8; harness
`monitor/strategy_lab/axi_rig.py` + `vsisa_more_trades.py`): **other markets and timeframes
fail** — US30 PF 0.96, USTECH 1.13, GER40 1.00, BTC 0.89, GBPUSD 0.74, USDJPY 0.67, gold M15 1.21, gold M1 0.89. **The extra
trades are in the fade path on gold M5**: `InpFadePct 0.65 / InpFadeLook 5` → 288 trades vs
163, +$19,417 vs +$17,486, better in both halves, every month green, DD 2.65% → 4.1%; the
whole 0.60–0.75 × 4–6 grid is profitable. Fake break off with it: 1,192 trades, PF 1.15,
DD 11.5% — rejected again. **Fade change NOT shipped as default — awaiting Zee.** Full tables:
`WINNING_STRATEGY_VSISA.md` → "More trades per day".

## VSISA v1.26 — equity-proportional compounding, and the v1.25 verdict (2026-10-09)

**v1.25 risk-sizing test** (Zee's Axi runs, random delay, $25k, Jan 1 → Oct 8, 163 trades each):
fixed 0.28 lots +$17,014 PF 2.55 DD 3.8% · 0.5% risk +$16,470 PF 2.27 DD 4.3% · 1.0% risk
+$46,897 PF 2.37 DD 8.5%. **Equal-risk sizing loses to fixed lots at the same scale** — fixed
lots weight the wide-stop setups, which are the better ones. `InpRiskPct` stays 0.

**v1.26 adds `InpCompoundBase`** (0 = off): lots = InpLots × equity / base — compounding
without re-weighting the setups. Default off. Details: `WINNING_STRATEGY_VSISA.md`.

**v1.26 receipt** (Zee's Axi run, `InpRiskPct = 0`, `InpCompoundBase = 25000`, same window/settings):
**+$19,291 · PF 2.34 · max equity DD 3.85% · 163 trades · 49.7% WR · lots 0.27→0.49 · every month
green · unseen 18 Sep → 8 Oct +$3,638.** Same DD % as fixed lots (3.8%) with +$2.3k more over 9
months. (An earlier "compound" report had `InpRiskPct = 1` left on, so it was a second 1% run:
+$48,842, DD 6.9% — 1% risk varies 6.9–8.5% DD run to run.)

## VSISA v1.25 — optional risk sizing + the Axi receipt (2026-10-09)

**magic 88201 · XAUUSD.pro M5 on Axi · defaults unchanged (`InpRiskPct = 0` → fixed 0.28 lots)**

**Receipt (Zee's own Axi demo runs, v1.24 defaults, 2026-01-01 → 10-08, 99% real ticks, $25k):**

| | zero latency | random delay |
|---|---|---|
| net | +$14,968.82 | **+$15,817.64** |
| PF | 2.39 | 2.41 |
| trades / WR | 163 / 51.5% | 163 / 49.7% |
| max equity DD | $1,014 (2.7%) | $1,042 (3.3%) |

Every month green; largest win 11% of profit. Unseen days (18 Sep → 7 Oct, after v1.24
shipped): +$2,010.62 random delay / +$1,278.70 zero latency, ~19 trades. Same weeks on
Blueberry tick counts: −$801 — VSISA belongs on Axi.

**v1.25 change (Zee: "Transitioning from a static fixed lot (0.28) to a Fixed Fractional
Risk Model"):** `InpRiskPct` (0 = off) sizes each decision so a full stop + commission loses
that % of equity; `InpRiskMaxLots` caps it; never more than 80% of free margin; lots round
down. **Not yet tested — default OFF.** Test plan and the full how-to-run guide:
`WINNING_STRATEGY_VSISA.md`.

## VSISA v1.21-1.23 — SHIPPED: LAW 14, the FADE (2026-09-17)

**Who ordered it.** Zee took a trade the EA refused — 16 Sep 22:33 broker, **+$858 on 1
lot** — and described how he read it: *"i filtered out the red candles: saw that reds are
ultra highs .. then tried to find a green reaction candle.. i saw that the green's had
reduced alot from one green to another green. so it meant that now buyers have to apply
less force to bring the price up.."* Then: **"ok ship it"**.

**Why the EA could not see it.** Two differences, and neither is a threshold:
1. **His background is not adjacent.** He reads the reds of the whole recent leg. At his
   entry there was no red run at all — the bar before was green. Gaps up to 3 contrary bars
   still fire nothing that night.
2. **His comparison is GREEN-TO-GREEN.** The EA asks "is the reaction quieter than the reds
   behind it". He asks "is each green quieter than the LAST GREEN" — the Base Case forwards.

**What shipped.** `InpFadeMode` = 1 — a SECOND entry path, tried only after the ordinary
setup refuses, so it can only ever ADD trades. `InpFadePct` 0.60, `InpFadeLook` 4,
`InpFadeBigPct` 0.80.

**Two things had to be learned first, and both are in the source.**

*His eye did more than his words.* Built exactly as described it fired **1,455 to 5,558
times** at 0.03–1.46 net per $1 of drawdown against the shipped 9.16. He was also looking at
**a low that had just been made** — applying LAW 13's sweep to this path doubled every
variant.

*It had to survive the spike test.* 0.60/look4 first appeared between neighbours of 5.39 and
6.40 — the shape refused all week. The fine grid made it a RIDGE:

| fade ≤ | look3 | look4 | look5 |
|---|---|---|---|
| 0.55 | 5.19 | 6.58 | 5.62 |
| **0.60** | 6.26 | **15.75** | **12.99** |
| 0.65 | 6.00 | 9.58 | 8.36 |

**Ship-verified:** 121 trades · 51% WR · **NET +$10,400.18** · maxDD $661 (6.6%) · streak 4 ·
ratio 15.75 — matching the pre-ship measurement exactly.

| | v1.20 | **v1.23** |
|---|---|---|
| net, Jan–Sep | +$8,019 | **+$10,400** |
| trades | 66 | **121** |
| win rate | 59% | 51% |
| max drawdown | $875 (8.8%) | **$661 (6.6%)** |
| worst streak | 5 | **4** |
| net per $1 DD | 9.16 | **15.75** |
| halves | 2.06 / 11.15 | **4.16 / 12.43** |

**9 of 9 months green.** Jan +$664, Feb +$598, Mar +$84, Apr +$66, May +$2,754, Jun +$1,422,
Jul +$3,496, Aug +$1,163, Sep +$306.

This answers the frequency question I told him on 2026-09-17 I could not solve — and it came
from him watching a chart and taking the trade, not from any parameter search.

**ZEE MUST REATTACH.** Banner must read `v1.23`.

---

## VSISA v1.20 — SHIPPED: the night's four answers (2026-09-17)

**Who ordered it.** Zee, going to bed: *"i want you to through the night experiment
thoroughly with the following: wicks .. finding out if we're taking all possible setups ..
solving the no-supply candle's mystery .. tuning this strategy further .. increasing the
frequency of trading .. keep working in a loop till you find optimal values."*

**Four defaults moved. Every one is better in BOTH walk-forward halves.**

| input | was | now | why |
|---|---|---|---|
| `InpWickMode` | 2 | **0** | the "a LOUD reaction is fine if it has a wick" exception was losing money |
| `InpSwingMin` | 10 | **5** | a shorter yardstick grades the volume better |
| `InpRatchetStep` | 1.0 | **8.0** | NOT a tighter trail — ONE LOCK AT 2R AND HANDS OFF |
| `InpTargetR` | 5.0 | **10.0** | the target is decorative; raising it stops the ratchet colliding with it |

| | v1.19 | **v1.20** |
|---|---|---|
| net, Jan–Sep | +$8,019 | **+$8,979** |
| trades | 66 | 54 |
| win rate | 59% | **65%** |
| max drawdown | $875 (8.8%) | **$558 (5.6%)** |
| worst streak | 5 | **3** |
| net per $1 DD | 9.16 | **16.09** |
| walk-forward halves | 2.06 / 11.15 | **4.79 / 11.72** |

**Ship-verified:** 54 trades · 65% WR · NET **+$8,979.32** · maxDD $558 · streak 3 —
matching the pre-ship measurement exactly. **8 of 9 months green** (only February red, −$135).

### The two discoveries behind it

**1. The target has been decorative since the ratchet shipped.** Over the full window ALL
trades close at the STOP and not one reaches the target — average stop-exit **+$136.68**, so
most stops are now taken in profit. The ratchet locked at 5R exactly where the 5R target sat,
so the stop always arrived first. That is why `InpTargetR` 4/6/7 returned byte-identical
numbers. "65% win rate" means 65% got past 2R and ratcheted into profit, NOT that they
reached a target.

**2. The right rule is one lock, not a trail.** Step 8.0 and step 20.0 return identical
results, which proves no second rung is ever reached. Trailing beyond the first rung was
cutting winners; locking 2R once and leaving it alone is worth ratio 14.85 against 14.36.

### Refuted the same night — recorded so they are not re-tested

- **The no-supply test, third geometry.** Every variant far worse (best 1.24 against base
  13.25, several negative). Written three ways including his own diagram-11 sequence.
- **Frequency by loosening the volume gate.** 62 trades can become 170, and the first half
  goes NEGATIVE (−0.50) while drawdown quadruples. The big-volume requirement is load-bearing.

### The funnel, counted

`dir 75,487 | not loud 21,895 of 24,498 (89%) | fake 2,342 | trend 36 | FIRED 62`

**ZEE MUST REATTACH — and note the live chart is still on v1.17**, which he attached before
the camel filter shipped. Banner must read `v1.20`, `trendTF 30`, `wick 0`, `0.28 lots`.

---

## VSISA v1.19 — SHIPPED: camel humps on M30 (2026-09-16)

**Who ordered it.** Zee: *"ok ship M30"*.

**What changed.** `InpTrendTF` 0 -> **30**, `InpTrendMode` 0 -> **1** (camel humps). No
logic touched — both shipped as options in v1.18.

**Ship verification.** Compiled v1.19, Jan 1 → Sep 16, Axi real ticks M5, 0.28 lots:
**66 trades · 39 wins (59%) · NET +$8,018.64 · maxDD $875 (8.8% of $10k) · worst streak 5**
— matching the pre-ship measurement exactly.

**Against what it replaces:**

| | v1.17 (no trend filter) | **v1.19 (camel M30)** |
|---|---|---|
| net, Jan–Sep | +$7,918 | **+$8,019** |
| win rate | 51% | **59%** |
| worst streak | 7 | **5** |
| max drawdown | $1,232 (12.3%) | **$875 (8.8%)** |
| trades | 94 | 66 |

More money, +8 points of win rate, a shorter streak, and **29% less drawdown on 28 fewer
trades**. It is the only change this year to improve all four in BOTH walk-forward halves.

**AND IT PUTS THE ACCOUNT BACK INSIDE A 10% FUNDED RULE.** v1.17 sat at 12.3% and breached;
this is **8.8%**. The 0.28 lot was chosen to match v1.15's drawdown, and the trend filter has
now given 3.5 points of that back for free.

**Month by month at 0.28 lots** — and the four-month opening slump is much shallower than the
filter-less build's −$634:

| Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep |
|---|---|---|---|---|---|---|---|---|
| +$619 | −$217 | +$226 | +$83 | +$2,284 | +$1,692 | +$2,713 | +$309 | +$392 |

**8 of 9 months green**, and March — 0-for-7 in the filter-less build — is now **2-3 and
positive**. That is the filter doing exactly what it should: standing aside when structure
says the move is against us.

**Why M30 over H1.** Full window they are tied ($8,019 vs $8,096, under 1%). They separate on
the halves and M30 owns the harder one: 2.06 against 1.27 in Jan–mid-May, 50% win rate
against 43%. That half holds March. H1 is better in the kinder half and is the timeframe the
teacher names, so its case was never numeric. Zee took the conservative read.

**Current shipped configuration (v1.19):**
`M5 · InpLots 0.28 · InpMaxOpen 2 · InpTargetR 5.0 · InpStopRef 0 · InpSlBufPts 120 ·
InpMinSlPts 60 · InpMaxSlPts 900 · InpBreakEvenR 0 · InpRatchetStart 2.0 / Step 1.0 ·
InpLowVolPct 1.00 · InpWickMode 2 · InpFakeBreak TRUE / InpSweepLook 30 ·
InpTrendTF 30 / InpTrendMode 1 / InpCamelPivot 2 / InpCamelLook 120`

**ZEE MUST REATTACH.** Banner must read `v1.19` and `trendTF 30`.

---

## VSISA v1.18 — THE CAMEL HUMPS. Zee's own trend reading, and it wins (2026-09-16)

**Who ordered it.** Zee: *"test if we check trend first what happens then? test all
timeframes for the trend and their impact on us ... because i heard the teacher say
something about trading with the trend ... also TEST the trend detector (camel humps) from
our previous UHV strategy onto this strategy VSISA as a trend checker -- maybe it works?"*

**What shipped (as options, default OFF).** `InpTrendMode` — 0 = the slope the EA already
had, 1 = **CAMEL HUMPS**, his own definition from `LAWS.md`: *"we identify trend by drawing
camel humps .. we call it an uptrend if we're breaking above previous highs. and forming new
higher lows."* Fractal pivots, K bars clear each side, then HH+HL for up, LH+LL for down,
anything mixed is a RANGE and gates nothing. Ported from `trend_eyes.py`, the UHV compass.
`InpTrendTF` also widened from {M15, M30, H1, else H4} to the full ladder M1…D1.

**Full window, Jan 1 → Sep 16, v1.17 geometry at 0.28 lots:**

| trend filter | net | trades | WR | maxDD | streak | net per $1 DD |
|---|---|---|---|---|---|---|
| **OFF (shipped)** | +$7,918 | 94 | 51% | $1,232 | 7 | 6.43 |
| slope M15 | +$680 | 23 | 43% | $880 | 5 | 0.77 |
| slope M30 | +$3,212 | 40 | 52% | $975 | 4 | 3.29 |
| slope H1 | +$5,942 | 50 | 58% | $679 | 3 | 8.76 |
| slope H4 | +$6,299 | 50 | 56% | $834 | 3 | 7.55 |
| camel M15 | +$4,875 | 64 | 50% | $879 | 4 | 5.55 |
| **camel M30** | **+$8,019** | 66 | **59%** | $875 | 5 | **9.16** |
| **camel H1** | **+$8,096** | 67 | 57% | **$865** | 5 | **9.36** |
| camel H4 | +$6,842 | 73 | 52% | $819 | 4 | 8.35 |
| camel D1 | +$3,401 | 64 | 45% | $903 | 5 | 3.77 |

**His reading beats mine at every single timeframe.** Swing structure carries information the
20-bar slope does not, and the difference is not small: M30 goes 3.29 → 9.16, M15 0.77 → 5.55.

**CAMEL H1 DOMINATES THE SHIPPED CONFIG ON EVERY AXIS AT ONCE** — more money (+$8,096 vs
+$7,918), higher win rate (57% vs 51%), 30% LESS drawdown ($865 vs $1,232), shorter worst
streak (5 vs 7), on 27 fewer trades. And M30/H1/H4 are all strong, so it is a plateau rather
than a spike.

**Walk-forward — and this is the rare one that holds in BOTH halves:**

| | H1 (Jan–mid-May) | H2 (mid-May–Sep) |
|---|---|---|
| OFF | 42% WR · +$1,223 · DD $1,232 · streak 7 · **0.99** | 56% · +$6,695 · DD $819 · streak 4 · **8.17** |
| **camel H1** | 43% · +$1,101 · DD $865 · streak 5 · **1.27** | **64%** · +$6,995 · DD $558 · streak 3 · **12.53** |
| camel M30 | **50%** · +$1,798 · DD $875 · streak 5 · **2.06** | **65%** · +$6,220 · DD $558 · streak 3 · **11.15** |
| camel H4 | 52% · +$2,195 · DD $612 · streak 3 · 3.59 | 52% · +$4,647 · DD $819 · streak 4 · 5.67 |

Camel H1 and camel M30 improve win rate, drawdown, streak AND risk-adjusted return in BOTH
halves. Nothing else tested this year has done that — every other candidate was strong in
one half and flat or negative in the other.

**The teacher's own words back H1 specifically:** *"That setup comes on H1, and we take entry
on M5... take the trade in trend direction. Do not catch the top."*

**Recommended: `InpTrendTF 60`, `InpTrendMode 1`. Not shipped pending Zee's call.**

---

## VSISA v1.17 — SHIPPED: the ratchet ON at 2.0R, and 0.28 lots (2026-09-16)

**Who ordered it.** Zee: *"ok let's go for: ratchet 2.0/1.0, 0.28 lots +$7,918 51% 7 $1,232"*.

**What changed.** `InpRatchetStart` 0 -> **2.00**, `InpRatchetStep` **1.00**, `InpLots`
0.15 -> **0.28**. No logic touched — the ratchet itself shipped (off) in v1.16.

**Ship verification.** Compiled v1.17, Jan 1 -> Sep 16, Axi real ticks M5:
**94 trades · 48 wins (51%) · NET +$7,918.12 · maxDD $1,232 · worst streak 7** — every
figure matching the pre-ship measurement exactly.

**Against what it replaces:**

| | v1.15 (no ratchet, 0.15) | **v1.17 (ratchet 2.0, 0.28)** |
|---|---|---|
| net, Jan–Sep | +$5,571 | **+$7,918** |
| win rate | 30% | **51%** |
| worst losing streak | 13 | **7** |
| max drawdown | $1,232 | $1,232 |

Same risk, +42% money, +21 points of win rate, half the streak.

**THE TWO CHANGES ARE ONE CHANGE AND MUST NOT BE SEPARATED.** The ratchet cut drawdown from
$1,232 to $660 at 0.15 lots; the lot rise spends exactly that headroom back. Turning the
ratchet OFF while leaving 0.28 lots would roughly DOUBLE drawdown to ~$2,300. This is
written into the source beside both defaults.

**THE FUNDED-ACCOUNT WARNING, unchanged and now inherited.** $1,232 is **12.3% of $10,000**
and would breach a 10% rule. Zee chose it knowing that — it is the drawdown he was already
carrying at v1.15. For a 10% limit the size is **~0.22 lots** (about $968).

**The caveat from v1.16 still stands.** Walk-forward, the win-rate and streak gains hold in
BOTH halves (27%→42% and 31%→56%; streak 13→7 and 9→4), but risk-adjusted return is 0.99
against 1.14 in the first half and 8.17 against 4.73 in the second. Strongly better in one
half, marginally worse in the other.

**Current shipped configuration (v1.17):**
`M5 · InpLots 0.28 · InpMaxOpen 2 · InpTargetR 5.0 · InpStopRef 0 · InpSlBufPts 120 ·
InpMinSlPts 60 · InpMaxSlPts 900 · InpBreakEvenR 0 · InpRatchetStart 2.0 / Step 1.0 ·
InpLowVolPct 1.00 · InpWickMode 2 · InpFakeBreak TRUE / InpSweepLook 30 · InpTrendTF 0`

**ZEE MUST REATTACH.** Banner must read `v1.17` and `0.28 lots x1`.

---

## VSISA v1.16 — THE RATCHET. Zee's ladder, and it beats the shipped build (2026-09-16)

**Who ordered it.** Zee, after seeing the 11 Sep trade peak at 4.77R and still lose:
*"if 0.75R is reached we breakeven to 0.75R / if 1R is reached we breakeven to 1R / if 2R
is reached we breakeven to 2R / if XR is reached we breakeven to XR"*.

**What it is, and why it is NOT InpBreakEvenR.** The old breakeven moves the stop to ENTRY
and then stops caring, so a trade that reaches 4R and reverses still closes at zero. This
CLIMBS: reach 2R and 2R is banked whatever happens next. `InpRatchetStart` (first rung),
`InpRatchetStep` (spacing). **Default OFF.**

**What prompted it.** Of the 65 losing trades Jan–Sep, four ran past 4R before being stopped
for a full loss (20 May 4.80R, 11 Sep 4.77R, 3 Jun 4.61R, 17 Mar 4.02R) and three more
passed 3R. Nothing protected any of it.

**The ladder matters enormously — and his literal 0.75R start is the wrong rung:**

| ratchet | net | WR | avg win | maxDD | streak | net per $1 DD |
|---|---|---|---|---|---|---|
| **OFF (shipped)** | +$5,571 | 30% | +$420 | $1,232 | 13 | 4.52 |
| start 0.75 step 0.25 | +$1,356 | **67%** | +$69 | $558 | 4 | 2.43 |
| start 1.00 step 1.00 | +$1,819 | 61% | +$93 | $403 | 4 | 4.51 |
| **start 2.00 step 1.00** | **+$4,241** | **51%** | +$178 | **$660** | **7** | **6.42** |
| start 3.00 step 1.00 | +$3,598 | 38% | +$252 | $759 | 8 | 4.74 |

Locking from 0.75R reaches 67% win rate and earns a quarter of the money — it banks 0.75R
on trades that were going to 5R. Starting at 2.0R is the peak on every risk-adjusted measure.

**AT MATCHED DRAWDOWN IT DOMINATES THE SHIPPED BUILD.** Sized to the same $1,232:

| | net | WR | worst streak | maxDD |
|---|---|---|---|---|
| shipped, no ratchet, 0.15 lots | +$5,571 | 30% | 13 | $1,232 |
| **ratchet 2.0/1.0, 0.28 lots** | **+$7,918** | **51%** | **7** | $1,232 |

**+42% more money, 21 more points of win rate, and half the losing streak, for identical
risk.** Nothing else tested this year has improved all three at once.

**Walk-forward, 0.15 lots, Jan–mid-May vs mid-May–Sep:**

| | H1 | H2 |
|---|---|---|
| OFF | 27% WR · +$1,407 · streak 13 · ratio 1.14 | 31% WR · +$4,164 · streak 9 · ratio 4.73 |
| ratchet 2.0 | 42% WR · +$655 · streak 7 · ratio 0.99 | 56% WR · +$3,586 · streak 4 · ratio 8.17 |

The win-rate and streak gains hold in BOTH halves (27→42 and 31→56; 13→7 and 9→4). The
risk-adjusted return is a slight loss in H1 (0.99 vs 1.14) and a large gain in H2. So it is
not universally dominant — but the two things Zee actually asked for are consistent.

**Not shipped pending his call.** Recommended: `InpRatchetStart 2.0`, `InpRatchetStep 1.0`.

---

## VSISA v1.15 — SHIPPED: 0.15 lots (2026-09-16)

**Who ordered it.** Zee: *"ok 0.15 lot adjustment"*.

**What changed.** `InpLots` **0.10 -> 0.15**. Nothing else.

**This spends headroom v1.14 created; it does not add new risk.** Turning on the fake break
cut drawdown from $905 to $586 while halving the income. Raising the lot takes some of that
income back inside the same 10% breach line. MEASURED, not extrapolated:

| lots | net | trades | WR | maxDD | % of $10k | worst streak | worst trade |
|---|---|---|---|---|---|---|---|
| 0.10 | +$3,991 | 78 | 33% | $586 | 5.9% | 9 | −$93 |
| **0.15 — SHIPPED** | **+$5,986** | 78 | 33% | **$879** | **8.8%** | 9 | −$139 |
| 0.17 | +$6,784 | 78 | 33% | $997 | 10.0% | 9 | −$158 |

**0.17 is the hard ceiling on $10k** — exactly 10.0%, no margin at all. 0.15 leaves 1.2
points of room, which is the whole reason to stop there rather than squeeze.

Drawdown scales linearly with size and nothing in the risk machinery changes that: v1.12
tested a tighter stop, a concurrency cap, a risk cap and a daily loss limit, and none of
them moved it. The 9-loss worst streak is unchanged by lot size; at 0.15 it costs about
$780 to sit through.

**Where the account stands now.** Against the shipped v1.13 (no fake break, 0.10 lots,
+$8,196 at 9.0% DD), this configuration earns **$2,210 less** for **33% win rate instead of
25%** and a **9-loss streak instead of 15**. That is the trade Zee chose, made twice — once
with the filter and once with the lot — and it is recorded here so it is never mistaken for
an optimisation.

**Current shipped configuration (v1.15):**
`M5 · InpLots 0.15 · InpMaxOpen 2 · InpTargetR 5.0 · InpStopRef 0 · InpSlBufPts 120 ·
InpMinSlPts 60 · InpMaxSlPts 900 · InpBreakEvenR 0 · InpLowVolPct 1.00 · InpWickMode 2 ·
InpFakeBreak TRUE / InpSweepLook 30 · InpTrendTF 0`

**ZEE MUST REATTACH.** Banner must read `v1.15`, `fake 1`, `0.15 lots x1`.

---

## VSISA v1.14 — SHIPPED: the fake break is ON (2026-09-16)

**Who ordered it.** Zee: *"activate turn on InpFakeBreak with InpSweepLook=30."*

**What changed.** `InpFakeBreak` **false -> true**, `InpSweepLook` stays 30. No logic touched.

**What it is.** His own tier-3 case, written in `LAWS_VSISA.md` from the start: *"case 3.
2 bar setup + fake break of this support + forms a wick + closing again inside support ..
(strongest)"*. The setup must SWEEP a recent extreme and the reaction must close back inside
it. Built early, tested OFF on the OLD build, and never re-examined after the stop and swing
corrections — it took an external analysis naming `InpFakeBreak` to send me back to it.

**It is the best filter found on this project.** Walk-forward, per trade:

| sweep | Apr–Jun | Jul–Sep |
|---|---|---|
| off | 25% WR · $23.66 | 24% WR · $28.21 |
| 20 bars | 33% · $45.40 | 31% · $51.46 |
| **30 bars — SHIPPED** | **34% · $48.76** | **32% · $54.50** |
| 50 bars | 38% · $57.65 | 31% · $59.39 |

Win rate and per-trade value both roughly double, in BOTH halves, at EVERY sweep length.
That plateau is the signature that separates it from everything rejected this year — the cap
bar, the volume floor, close location, effort-per-range and the quiet retracement were each
good at ONE setting and worthless at its neighbours.

**What it buys:** win rate **25% -> 33%**, worst losing streak **15 -> 9**, drawdown
**$905 -> $586** (5.9% of a $10k funded account). Zee turned it on for the streak.

**What it costs, and it is NOT free:** it refuses 75% of setups (318 -> 78), so net falls
**$8,196 -> $3,998** at 0.10 lots. Per unit of drawdown it is WORSE than off — 6.81 against
9.06 — meaning a bigger lot with the filter off earns more for the same risk. This is a
deliberate trade of income for bearability, recorded in the source so no future session
reads it as an upgrade.

**Ship verification.** Compiled v1.14, Apr 1 → Sep 15, Axi real ticks M5:
**26W/52L, NET $3,998.63** — matching the pre-ship measurement exactly. Report
`AXI_bt_032102.htm`.

**Current shipped configuration (v1.14):**
`M5 · InpLots 0.10 · InpMaxOpen 2 · InpTargetR 5.0 · InpStopRef 0 · InpSlBufPts 120 ·
InpMinSlPts 60 · InpMaxSlPts 900 · InpBreakEvenR 0 · InpLowVolPct 1.00 · InpWickMode 2 ·
InpFakeBreak TRUE / InpSweepLook 30 · InpTrendTF 0` — all other experimental inputs OFF.

**ZEE MUST REATTACH.** The banner must read `v1.14` and `fake 1`.

---

## VSISA v1.13 — SHIPPED: InpMaxOpen 10 -> 2 (2026-09-16)

**Who ordered it.** Zee: *"ok ship InpMaxOpen=2"*.

**What changed.** `InpMaxOpen` default **10 -> 2**. Nothing else; no logic touched.

**Shipped on RISK, not on return — and the distinction is the point.** Walk-forward:

| | Apr–Jun | Jul–Sep |
|---|---|---|
| maxOpen=10 | +$4,004 · DD $898 | +$4,004 · DD $950 |
| **maxOpen=2** | +$4,004 · DD $898 — **identical, the cap never binds** | +$4,192 · DD $905 |

One half is untouched and the other moves on FOUR trades. +$188 is not a result worth
defending and is not why this shipped. What is solid: the cap costs nothing measurable in
either half while cutting worst-case concurrent exposure from ~$450 to ~$90 — and on a
funded account with a hard breach line, a free reduction in tail exposure is worth taking.

Measured, the EA rarely holds more than three positions anyway — maxOpen 10, 5 and 3 return
BYTE-IDENTICAL results over Apr–Sep. This binds only in the crowded moments, which are
exactly the moments a breach line cares about.

**Ship verification.** The compiled v1.13 binary, Apr 1 → Sep 15, Axi real ticks M5:
**79W/239L, NET $8,197.60** — four fewer trades than v1.05's 79W/243L and $189 more, exactly
the Jul–Sep difference measured before shipping.

**Current shipped configuration (v1.13):**
`InpLots 0.10 · InpMaxOpen 2 · M5 · InpTargetMode 0 · InpTargetR 5.0 · InpStopRef 0 ·
InpSlBufPts 120 · InpMinSlPts 60 · InpMaxSlPts 900 · InpBreakEvenR 0 · InpLowVolPct 1.00 ·
InpWickMode 2 · InpTrendTF 0` — every experimental input from v1.01–v1.12 defaults OFF.

**ZEE MUST REATTACH** — MT5 does not hot-reload inputs. The banner must read `v1.13`.

---

## VSISA v1.12 — can the drawdown at 0.20 lots be cut? No. (2026-09-16)

**Who ordered it.** Zee: *"if we use flat 0.2 .. can't we reduce the drawdown from 19% by
setting a tighter stop? or something else.. check?"*

**What shipped.** `InpDayLossStop` — stop opening new trades once the day's realised loss on
this magic passes a line, the standard funded-account tool. **Default OFF.**

**Every lever tested at 0.20 lots. Baseline +$16,017, DD $1,901 = 19.0%, ratio 8.43.**

| lever | net | maxDD | % of $10k | net per $1 DD |
|---|---|---|---|---|
| **baseline** | +$16,017 | $1,901 | 19.0% | **8.43** |
| maxOpen 5 | +$16,017 | $1,901 | 19.0% | 8.43 |
| maxOpen 3 | +$16,017 | $1,901 | 19.0% | 8.43 |
| maxOpen 2 | +$16,392 | $1,810 | 18.1% | 9.06 |
| maxOpen 1 | +$13,532 | $1,673 | 16.7% | 8.09 |
| maxSlPts 600 | +$5,974 | $2,125 | 21.3% | 2.81 |
| **maxSlPts 450** | +$3,830 | **$721** | **7.2%** | **5.31** |
| daily stop −$500 | +$16,017 | $1,901 | 19.0% | 8.43 |
| daily stop −$400 | +$13,980 | $1,856 | 18.6% | 7.53 |
| daily stop −$250 | +$13,941 | $1,685 | 16.8% | 8.28 |

**Why each one fails:**

- **A tighter stop is not a lever at all.** At a fixed 5R the target moves in with the stop,
  so everything scales together — arithmetically identical to trading smaller lots, minus the
  extra stop-outs.
- **Concurrency is not the cause.** maxOpen 10, 5 and 3 return IDENTICAL numbers: the EA
  rarely holds more than three positions. maxOpen 2 is the one mild win (ratio 9.06).
- **The risk cap reaches the target and destroys the edge.** maxSlPts 450 gets to 7.2% but
  at ratio 5.31 — far worse than simply trading 0.10 lots, which gives 9.5% at ratio 8.43.
- **The daily stop CANNOT WORK HERE, and the reason is structural.** A −$500 limit returns
  results byte-identical to OFF even though the worst day is −$635. At a 5R target positions
  live for days, so most of a day's damage comes from trades opened on PREVIOUS days, and a
  rule that only blocks new entries cannot touch them.

**THE FINDING: the drawdown is the losing streak, and the streak is the 25% win rate.**
The worst drawdown is $1,587 over five sessions (22–29 July). 15 consecutive losses at
~$113 each IS $1,695. Nothing in the trade-selection or risk machinery moves it, because it
is not a defect — it is what a 25%-win-rate, 4.9:1-payoff system looks like.

Net per $1 of drawdown sits at **8.43 across every lot size and nearly every variant**. That
constant is the strategy; drawdown is simply lot size times it.

**So the practical answer is capital, not settings.** 0.20 lots needs a **$20k** funded
account to sit inside a 10% rule (DD $1,901 = 9.5% of $20k). On $10k the ceiling is
**0.10-0.11 lots**. Defaults unchanged.

---

## VSISA v1.11 — sizing by reaction spread, and why the "quality signal" was not one (2026-09-16)

**Who ordered it.** Zee: *"yes let's let it do position sizing. test"* — after v1.10 found
that wide-reaction setups were worth more per trade in both walk-forward halves.

**What shipped.** `InpSizeBySpread` with two thresholds and three multipliers
(`InpSizeT1/T2`, `InpSizeM0/M1/M2`), so risk can be added to the graded setups OR taken off
the ordinary ones. **Default OFF.**

**Raw profit rises a lot.** Apr 1 -> Sep 15, 1:5 geometry, commission taken from the report
itself (it scales with lots — $193.96 against the flat $144.90, so a flat $0.45/trade
assumption would have flattered these):

| config | net | maxDD | % of $10k |
|---|---|---|---|
| flat 0.10 (shipped) | +$8,008 | $950 | 9.5% |
| sized up 1 / 1.5 / 2.0 | +$11,350 | $1,377 | 13.8% |
| sized up 1 / 2.0 / 3.0 | +$14,693 | $1,804 | 18.0% |
| sized down 0.6 / 1 / 1.5 | +$7,710 | $932 | 9.3% |

**But it is pure leverage, and it is DOMINATED by simply trading a bigger flat lot:**

| config | net | maxDD | **net per $1 of drawdown** |
|---|---|---|---|
| **flat 0.10** | +$8,008 | $950 | **8.43** |
| sized up 1/1.5/2.0 | +$11,350 | $1,377 | 8.24 |
| **flat 0.15** | +$12,011 | $1,426 | **8.42** |
| sized up 1/2.0/3.0 | +$14,693 | $1,804 | 8.14 |
| **flat 0.20** | +$16,017 | $1,901 | **8.43** |
| sized down 0.6/1/1.5 | +$7,710 | $932 | 8.27 |

Flat lots return 8.42-8.43 per $1 of drawdown at EVERY size. Every sized variant returns
LESS (8.14-8.27). Whatever drawdown budget is chosen, a flat lot at that budget earns more.

**THE MECHANISM — and it retracts v1.10's conclusion.** I called the wide reaction "the first
real quality signal of the session". It was not. Measured from the fire log:

| reaction | trades | median risk | WR |
|---|---|---|---|
| narrow (<1.20x) | 167 | **452 pts** | 25% |
| wide (>=1.20x) | 155 | **612 pts** | 25% |

**The wide-reaction trades risk 35% more per trade** — the stop hangs under the reaction
candle's low, so a wider candle mechanically puts the stop further away. Their win rate is
IDENTICAL (25% vs 25%). The higher $/trade was never better setup selection; it was a bigger
bet measured in dollars. Sizing up on them doubles down on the trades that already carry the
most risk, which is why drawdown outruns profit.

**This is the test that separates an edge from leverage**, and the spread grading failed it.
Default OFF; the shipped 1:5 config is untouched.

---

## VSISA v1.10 — the gapped campaign, the wide reaction, and entering ON the test (2026-09-16)

**Who ordered it.** Two ideas from Zee, 2026-09-16.

**(1) "what if the no-supply is itself a reaction candle?"** — a fair answer to my objection
that the test cannot filter the entry. `InpConfirmMode = 2` added: the quiet test bar IS the
reaction, so the trade is taken at ITS close, no confirming bar, no two bars of drift.

**(2) "the initial bullish/bearish candles need not be all consecutive to form the background
campaign (yes we call it that).. several bullish candles with a single red candle in between
them .. again followed by a larger spread low volume engulfing reaction candle"** —
`InpSetupGaps` (contrary bars tolerated inside the campaign; the bar touching the reaction
must still be ours and the run may not END on one) and `InpReactSpread` (reaction range >= x
the average). **All default OFF; regression at gaps=0/mode 0 reproduces 79W/243L, $8,010.00
exactly.**

**Results, 1:5 geometry, Apr 1 -> Sep 15. Shipped = 322 trades, 25% WR, +$8,010, $24.88/trade.**

| idea | trades | WR | net | $/trade |
|---|---|---|---|---|
| **(1) mode 2, test vol <=0.70** | 20 | 30% | +$491 | $24.53 |
| (1) mode 2, test vol <=1.10 | 97 | 20% | +$1,041 | $10.73 |
| **(2a) gaps=1** | 406 | 21% | +$6,304 | $15.53 |
| (2a) gaps=2 | 407 | 21% | +$5,270 | $12.95 |
| (2a) gaps=3 | 411 | 23% | +$7,204 | $17.53 |
| gaps=1 + spread 1.20x | 191 | 21% | +$3,526 | $18.46 |
| gaps=1 + spread 1.20x + engulf | 95 | 20% | +$1,236 | $13.01 |

**(1) and (2a) both fail.** Mode 2 is at best neutral per trade (and on 20 trades); the gapped
campaign is negative at every setting, with or without the wide reaction and the engulfing
requirement. Letting contrary bars into the campaign admits setups that are worth LESS per
trade than the consecutive ones, which is the opposite of the intent.

**(2b) THE WIDE REACTION IS THE FIRST REAL QUALITY SIGNAL OF THE SESSION.** Alone, with no
gaps, $/trade rises MONOTONICALLY with the reaction's spread — no spike anywhere:

| spread >= | trades | WR | $/trade |
|---|---|---|---|
| off | 322 | 25% | $24.88 |
| 1.00x | 214 | 24% | $24.77 |
| 1.20x | 154 | 25% | $28.33 |
| 1.40x | 103 | 25% | $36.23 |
| 1.60x | 62 | 26% | $37.50 |
| 1.80x | 39 | 28% | $45.83 |

**Walk-forward tempers it but does not kill it.** Per trade, Apr–Jun / Jul–Sep:
off $23.66 / $26.24 · **1.20x $26.12 / $30.61 (better in BOTH)** · 1.40x $50.92 / $22.90
(the monotonic slope above is partly Apr–Jun's 1.40x spike, which does NOT replicate) ·
1.60x $43.16 / $33.41 (better in both, on 26 and 36 trades).

So **spread >= 1.20x is a small, consistent grading: +10% and +17% per trade in the two
halves.** It is NOT shippable as a gate — it halves the trade count and takes net from
$8,010 to $4,363. Its honest use is POSITION SIZING, not filtering: the wide-reaction setups
are worth more per trade, consistently, in both halves. That is the first thing found all
session that grades setups rather than just thinning them, and it came from a clause Zee
wrote in passing.

**Defaults unchanged. The shipped 1:5 config is untouched.**

---

## VSISA v1.08/1.09 — LAW 10, the retracement re-entry, finally built (2026-09-16)

**Who ordered it.** Zee: *"if we miss such a breakout on low volume, then we wait for a
retracement to the same low where we initially got to when the red candle's happened giving
way to bullish move. that retracement low when it touches the low line of the missed setup
is also a valid setup .. infact sometimes it can touch several times (increasing the
strength of the upcoming move)"*

His document has said this from the beginning — *"Never chase the market. Always catch the
market on a retracement"* — and `VSISA_IMPLEMENTATION_AUDIT.md` has carried LAW 10 as **NOT
IMPLEMENTED** since day one. This is it.

**What shipped.** Every detected setup now leaves a LEVEL behind at the low the move turned
from (`MathMin(setup extreme, reaction low)`), and a later touch that CLOSES BACK above it is
its own entry, stop hung off the level. Touches accumulate, so `InpRetraceMin` can demand the
"several times" he describes. `InpRetrace` (off), `InpRetraceBars` 60, `InpRetraceTol` 30,
`InpRetraceMin` 1, `InpRetraceMax` 2, `InpRetraceQuiet` 0. **All default OFF.**

**v1.08, price-only — clearly NEGATIVE, and it taught the lesson.** Entering on the touch
alone, attributed trade-by-trade from the tester log over the same run:

| | trades | WR | $/trade |
|---|---|---|---|
| BASE setups | 222 | 22% | **+$13.35** |
| RETRACE entries | 409 | 14% | **−$9.46** |

409 trades is a real sample and the verdict is unambiguous. The fault was mine, not his:
every other entry in this EA is a VOLUME judgement, and I had built a price-only re-entry,
which discards the one thing the method reads.

**v1.09 adds `InpRetraceQuiet` — the retest must arrive on no supply.** Same question Law 3
asks of the reaction: if supply had really gone, the retest is cheap. That flips the sign:

| retest quiet <= | trades | net | vs shipped |
|---|---|---|---|
| **off (shipped)** | 322 | **+$8,010** | — |
| 0.90x | 650 | +$7,596 | −$414 |
| 0.65x | 412 | +$7,838 | −$172 |
| **0.55x** | 354 | **+$8,554** | **+$544** |
| 0.45x | 332 | +$7,932 | −$78 |
| 0.35x | 324 | +$7,969 | −$41 |

**NOT PROVEN, and it should not ship.** 0.55x is a single point with WORSE values on both
sides of it — 0.65x and 0.45x both lose to shipped. And the walk-forward is one-sided:
Apr–Jun **+$27** (flat) against Jul–Sep **+$517**. A rule that does nothing in half the data
and sits on an isolated spike in the other is the same shape as the cap bar and the volume
floor before it.

**What it is worth keeping.** The price-only version is REFUTED with a clean 409-trade
sample — that is a genuine negative result about the idea, not a shrug. The quiet version is
undecided on 32 extra trades, and would need more history to settle. LAW 10 is now built, so
the audit line changes from "not implemented" to "implemented, default off, unproven".

---

## VSISA v1.07 — the no-supply test as an ADDITION, not a gate (2026-09-15)

**Who ordered it.** Zee: *"maybe the no-supply test is not working as a gate, but its
something that acts as a strong confirmation right? so can we test it as an addition?
means test / check its variants etc as an added confirmation? does it help someway"*

**He was right about the diagnosis.** `InpConfirmMode` DELAYS the entry two bars, so it
replaces the trade rather than confirming it. But the test cannot filter the entry either —
at entry time the test bar does not exist yet. The only honest place for it is on a trade
ALREADY OPEN, which is his own law read forwards: *"if in case on no supply test it were big
volume it would mean sustained buying"* — for a buy, a loud bar closing back down says the
supply never left, so the setup has failed and there is no reason to wait for the stop.

**What shipped.** `InpTestExit` (0 = off) — close the position when a bar closing AGAINST it
arrives louder than this multiple of the recent average volume; `InpTestWindow` (bars after
entry to watch) and `InpTestAvgBars` (the average it is judged against). **Default OFF.**

**The receipts — no durable gain.** Shipped 1:5 geometry, Axi real ticks:

| variant | Apr–Jun | Jul–Sep | full-window net | WR |
|---|---|---|---|---|
| **OFF (shipped)** | +$4,022 | +$3,988 | **+$8,010** | 25% |
| 2.20x / 3 bars | +$4,022 | +$4,162 | +$8,184 | 25% |
| 1.50x / 1 bar | +$3,974 | +$4,151 | +$8,125 | 24% |
| 1.20x / 3 bars | +$2,225 | +$3,418 | +$5,643 | **32%** |

- **The best-net variant is a no-op.** 2.20x/3bars returns numbers IDENTICAL to OFF across
  Apr–Jun — it never fired once in that half. Its whole +$174 comes from a handful of
  instances in the other half. A rule that does nothing in half the sample is not evidence.
- **1.50x/1bar** is −$48 in one half and +$163 in the other. Noise.
- **1.20x/3bars DOES raise win rate consistently** — 33% and 31%, the most stable
  high-WR behaviour found all session (the earlier 1.25R+trend+floor collapsed 64% -> 49%).
  It costs $2,367 to do it.

**But that purchase is DOMINATED, which settles it.** Simply running 2.0R instead buys a
**43% win rate for +$5,502** — more money AND eleven more points of win rate than the
test-exit's 32% for +$5,643. If win rate is what is wanted, the target is the cheaper lever
and the no-supply test adds nothing on top of it.

**Default stays OFF.** The shipped 1:5 config is untouched.

---

## VSISA v1.06 — diagrams 10-12: the NO SUPPLY TEST, made faithful and measured (2026-09-15)

**Who ordered it.** Zee: *"i've added an important concept in the diagram 11,12 read and test"*.

**The concept.** Diagram 11 spells out the full sequence, and d12 repeats it:
increasing red volumes with a very large volume on the last bar -> a bullish bar confirming
the reds were buying -> *"the next bar is again red (after the blue surprisingly) -> this is
testing -> WE CALL IT THE NO SUPPLY TEST -> if on testing volume is SMALL WE MUST WAIT FOR
NEXT BAR BULLISH MEANS SETUP CONFIRMED we take entry -> if in case on no supply test it
were big volume it would mean sustained buying."*

This is `InpConfirmMode = 1`, which already existed and already matched the sequence —
EXCEPT for one gap. The old code only required the test bar not to break the setup extreme,
so a bar closing UP could serve as the "test" of a buy, which is not a test of supply at
all. **`InpTestRed` added** (default false) to require the test bar to close AGAINST the
trade, as he draws it.

**The fidelity fix genuinely helps — and the rule still fails.** Apr 1 -> Sep 15, 5.0R:

| config | trades | WR | net | $/trade |
|---|---|---|---|---|
| **baseline, no test** | **322** | **25%** | **+$8,010** | **+$24.88** |
| test, any direction, vol<=0.90 | 51 | 20% | +$106 | +$2.07 |
| **test, RED bar (faithful), vol<=0.90** | 30 | 23% | +$559 | +$18.63 |
| test, RED bar, vol<=0.70 | 12 | 17% | +$57 | +$4.72 |
| test, RED bar, vol<=1.10 | 40 | 18% | −$66 | −$1.65 |

Requiring the red bar multiplies the net five-fold ($106 -> $559), so the gap was real. But
the test as a MANDATORY gate removes **91% of all trades** (322 -> 30) and returns $559
against $8,010.

**And it is not a quality filter either — that is the decisive test.** A confirmation tier
should earn MORE PER TRADE than the base setup. It earns **$18.63 against the base's
$24.88**, on a lower win rate (23% vs 25%). So the no-supply test does not identify better
setups; it identifies fewer of the same ones, two bars later and with a wider stop — because
entry moves to the confirming bar while the stop stays under the reaction candle.

**Diagram 10 and the rest of 11 were already covered.** d10's *"when going up the market has
lower volumes ... lower than the reds previously"* IS Law 3, the live trigger. d11's *"small
candle with high volume is a very powerful signal"* is the cap bar, tested and negative in
v1.03, and again as effort-per-range in v1.04.

**Default unchanged: `InpConfirmMode = 0`.** The shipped 1:5 config is untouched.

---

## VSISA v1.05 — SHIPPED: the target runs to 1:5 (2026-09-15)

**Who ordered it.** Zee: *"SL should not be tied to TP. SL can be below the first reaction
candle's low (low volume bullish candle after bearish background big volumes).. and TP can
be very high up until 1:7 .. can you test this?"* — then, on the result: **"ship 5.0"**.

**What changed.** `InpTargetR` default **2.0 -> 5.0**. That is the whole change; no logic was
touched, and the stop rule is untouched and still structural (`InpStopRef=0`, 120 points
under the reaction candle's low — which is already exactly what he describes).

**I HAD THIS WRONG and the error is recorded in the source.** I swept the R ladder only as
far as 2.5R, found it worse than 2.0R, and shipped 2.0R as the optimum. 2.0R is a LOCAL
peak — the curve dips at 2.5-3.0R and climbs to a second, higher one:

| InpTargetR | WR | net | maxDD | % of $10k funded |
|---|---|---|---|---|
| **2.0 — the old default** | 43% | +$5,502 | $946 | 9.5% |
| 2.5 | 36% | +$4,503 | — | |
| 3.0 | 32% | +$4,624 | — | the dip that fooled me |
| 4.0 | 27% | +$6,374 | $1,014 | 10.1% ⚠ breach |
| **5.0 — SHIPPED** | **25%** | **+$8,153** | **$950** | **9.5%** |
| 6.0 | 22% | +$8,744 | $1,322 | 13.2% ⚠ breach |
| 7.0 | 19% | +$8,112 | — | |

**+48% profit for identical drawdown**, and the only rung that stays under a 10% funded
limit — 6.0R earns $591 more and would breach the account.

**Walk-forward — the best of the whole session.** Apr–Jun **+$4,022** · Jul–Sep **+$3,988**:
the two halves within 1% of each other on a split it was never fitted to, beating the old
default on BOTH (+$3,621 / +$1,741) and more than doubling the unseen half.

**Nothing about the risk changed.** Same 322 setups, same structural stop, same average loss
(−$57.35 at every rung). Only the winners run: avg win **+$279.62** against 2.0R's +$114.99,
payoff 4.9:1. That is precisely what decoupling the target from the stop buys.

**THE COST, so it is never mistaken for free:** win rate **43% -> 25%**, worst losing streak
**11 -> 15**. The H1 trend filter does not rescue it — at 5.0R it halves the profit and
leaves WR at 24%; that benefit was specific to 2.0R.

**Ship verification.** The compiled v1.05 binary re-run on Apr 1 -> Sep 15 returned
**79W/243L, NET $8,010.00** — identical to the pre-ship measurement, so the default in the
source is the one that was tested. Report `AXI_bt_224426.htm`.

**ZEE MUST REATTACH** — MT5 does not hot-reload inputs. The live chart keeps running 2.0R
until the EA is re-dragged onto it, and the banner line must read `v1.05`.

---

## VSISA v1.04 — diagram 9: effort per unit of result (2026-09-15)

**Who ordered it.** Zee: *"i've added another diagram 9. test it?"*

**What diagram 9 adds, and why it matters.** It is the Base Case stated properly for the
first time. He picks two candles and holds one variable fixed: *"let's take the forth blue
candle, and the seventh blue candle -> both has same spread (height of candle body). 4th ->
volume low -> low supply. 7th -> supply hit so a big volume."*

Comparing volume at EQUAL SPREAD is volume-per-range. That diagnoses the v1.03 cap-bar
failure exactly: `InpAnomaly` demanded a small ABSOLUTE range, which is rare and discards
every large bar that is also working hard. Normalising by range asks only the question he
asks — how much volume did this bar spend for the distance it travelled?

**What shipped.** `InpEffortMin` — the last setup bar's volume/range against the swing
average volume/range. **Default 0.00 = OFF.**

**The receipts — no win-rate gain. Again.** Axi real ticks, Apr 1 -> Sep 15, stop 120 / 2.0R:

| InpEffortMin | trades | WR | net |
|---|---|---|---|
| **0 (off)** | 322 | **43%** | **+$5,362** |
| 1.00 | 196 | 41% | +$2,379 |
| 1.20 | 140 | 42% | +$1,650 |
| 1.40 | 83 | 43% | +$1,094 |
| 1.60 | 45 | 40% | +$460 |
| 1.80 | 28 | 54% | +$871 |
| 2.00 | 10 | 40% | +$72 |

The 54% at 1.80 has 40% on both sides of it and rests on 28 trades — a spike, not a plateau.

**Diagram 9's conjunction also tested.** He describes the ideal as low volume AND a small
top wick AND closing near the low. Run as quiet-only (WickMode 0) x close location x
ceiling, every cell landed between 42% and 45% against the 43% baseline, each one costing
money for the trades it removed.

**THE STANDING RESULT AFTER ~30 FILTER CONFIGURATIONS TODAY.** Win rate has not moved off
39-45% for ANY candle-or-volume-shape filter: reaction volume ratio, a volume floor, cap
bar, close location, engulfing, effort per range, the wick exception. Each one removes
winners and losers in almost the same proportion. The single exception is the H1 TREND
filter — market context, not candle shape — which reaches 48%.

That is now a measured claim about where this strategy's edge is NOT, and it should stop a
future session re-testing the same family of ideas: the entry-shape features are exhausted;
context and exit are where the remaining leverage sits.

---

## VSISA v1.03 — diagrams 3-8 read, encoded, and MEASURED (2026-09-15)

**Who ordered it.** Zee: *"i've added new diagrams and their description (until diagram 8)
in the LAWS_VSISA. can you read them and check the diagrams and use this better
understanding to improve our winrate?"*

**What the new diagrams actually add.** Three testable laws, none previously in the EA:

1. **THE CAP BAR — effort against result.** Stated four times: d4 *"small candle with big
   volume shows that big demand came that caps the market"*; d6 *"next candle is small blue
   with a large volume -> supply was hit"*; d7 *"low height / spread but volume is bigger ->
   end of rising market -> price capped"*. The signature is both halves ON THE SAME BAR.
   `InpAnomaly` had the small-spread half; the loud half was missing.
2. **THE REACTION CLOSES AT ITS EXTREME.** d7 *"closing of reaction candle's body is strong
   bearish"*; d8 *"on the low the closing of candle happened"*. `InpBodyFrac` only sizes the
   body; it cannot tell a close-on-the-low from a mid-range close with wicks both sides.
3. **THE REACTION ENGULFS the previous body** (d8) — `InpEngulf` already existed, untested
   since the geometry corrections.

**What shipped.** `InpCapVol` (last setup bar's volume >= x avg) and `InpCloseLoc`
(reaction close within the top/bottom fraction of its range). **Both default 0 = OFF.**

**The receipts — none of them improved win rate durably.** Axi real ticks, Apr 1 -> Sep 15,
M5, geometry fixed at stop 120 / 2.0R:

| rule | trades | WR | net |
|---|---|---|---|
| **baseline** | 322 | **43%** | **+$5,362** |
| cap bar 0.70 / 1.2 | 15 | 67% | +$786 |
| cap bar 0.80 / 1.0 | 45 | 44% | +$706 |
| cap bar 0.90 / 1.0 | 58 | 43% | +$733 |
| cap bar 1.00 / 1.0 | 84 | 39% | +$534 |
| close loc 0.60 | 293 | 42% | +$4,630 |
| close loc 0.70 | 244 | 42% | +$3,769 |
| close loc 0.80 | 188 | 40% | +$2,599 |
| engulf | 111 | 45% | +$2,698 |

- **Cap bar: NOT PROVEN.** The 67% is 15 trades (4W/3L and 6W/2L across the two halves) and
  it decays monotonically to baseline as the sample grows. `InpCapVol` 1.00 and 1.20 return
  BYTE-IDENTICAL results, so the volume half never binds — bars small enough to pass the
  spread test are already loud. The rule as written adds nothing the spread test did not.
- **Close location: REFUTED.** 42% against 43%, at every threshold, costing money throughout.
- **Engulf:** +2 points of WR for half the profit.

**What the diagrams DID corroborate.** d3 *"reaction candle has high volume, means there is
still alot of supply here... so its not a strong setup"* and d5 *"the pink volume is also
relatively big on the reaction candle... so there's buying on this bar too"*. Both say a
LOUD reaction is a weak setup — and the trade-by-trade data agrees exactly:

| reaction | trades | WR | $/trade |
|---|---|---|---|
| QUIET (the core rule) | 289 | 43% | +$16.55 |
| **LOUD + wick (the InpWickMode=2 exception)** | 16 | **25%** | **−$11.12** |

The wick exception is a losing group, and on sells it is 22% WR / −$21.89 a trade. But it is
only 16 of 322 trades, so removing it moves win rate 43% -> 43.8% and costs $131. Left ON.

**Conclusion: no win-rate lever was found in diagrams 3-8.** The best WR config on the book
remains 2.0R + H1 trend + vol floor (48% full window, 43% out-of-sample). Defaults unchanged.

---

## VSISA v1.02 — the target decoupled from the stop (2026-09-15)

**Who ordered it.** Zee: *"yes try decoupling them to check what's the best config"* —
after the 14 Sep 04:10 loss showed that widening the stop cannot rescue a trade while
the target is a multiple of it, because the target retreats as fast as the stop widens.

**What changed in code.** `InpTargetMode`: 0 = R multiple (the coupled original, still
the DEFAULT), 1 = a fixed distance `InpTargetPts`, 2 = the swing origin — the level the
leg came from, read off the pivot `SwingLen()` already finds. Guards `InpTgtMinR` /
`InpTgtMaxR` refuse a target on the wrong side of entry or too close to pay the spread.
Mode 0 regression-checked: identical 170 trades, +$3,621.05 Apr–Jun, unchanged.

**The receipts.** Axi real ticks, M5, model 4, buffer 120 throughout:

| config | Apr–Jun (tuned) | WR | maxDD | Jul–Sep (unseen) | WR | maxDD | total |
|---|---|---|---|---|---|---|---|
| **mode 0, 2R — shipped** | +$3,621 | 46% | $460 | +$1,741 | 39% | $910 | +$5,362 |
| mode 1, 2400 pts | +$3,949 | 27% | $765 | **+$3,309** | 26% | $906 | +$7,257 |
| mode 1, 3900 pts | +$4,117 | 18% | $1,449 | **+$5,947** | 21% | $862 | +$10,063 |
| mode 1, 4500 pts | +$4,885 | 17% | $1,847 | +$5,784 | 18% | $865 | +$10,669 |

Decoupling is a REAL out-of-sample gain, not a tune: every fixed-target row beats the
shipped config on the half it was never fitted to. Exits were audited — all 152 trades
in the 3900 run closed as tp (32) or sl (120), none marked out at test end.

**Mode 2 (swing origin) LOST**: best +$2,949 Apr–Jun against mode 0's +$3,621, and its
optimum sat on the `InpTgtMaxR=3.0` bound — it only works by being capped back into R
terms, which is the coupling it was meant to escape. Not recommended.

**The far targets turn over** past ~9,000 points and drawdown explodes (6.93% at 12,000,
10.28% at 15,000), so 3900–4500 is a real interior band, not a runaway.

**The stop stays at 120.** Buffer 400 with a near target — the exact pair that would have
saved his 14 Sep trade — makes +$3,978 on the tuned half and **−$1,056** on the unseen
one. Every version of "widen the stop" has now failed out-of-sample three times.

**His named trade is still a loss** under every config above: it was stopped at 04:15
before any target mattered, and only a 361pt+ buffer changes that.

**DEFAULT UNCHANGED at mode 0.** This trades win rate (46% → 27%) for money, which runs
against the standing win-rate goal, so it is Zee's call and not a silent flip.

**Receipts:** grids `tgt_fixed`, `tgt_swing`, `wide` in `monitor/strategy_lab/axi_sweep.py`
· reports `AXI_bt_1940*`–`1943*`.

---

## VSISA v1.01 — the reaction-volume floor, built and left OFF (2026-09-15)

**Who ordered it.** Zee: *"i think the reaction candle's volume as compared to the --
high volume selling background candle's volume .. if the reaction candle volume is too
near the selling volumes then our setup might be failing.. such as the setup at Fri 11
Sep 2026 04:30 broker TESTER -86.30 / can u test the difference X between the reaction
volume vs the high volumes in the background"*

**What changed in code.** One new input, `InpMinVolPct` (default **0.00 = off**): a LOWER
bound on the reaction volume, mirroring the existing `InpLowVolPct` ceiling. No
behavioural change at the shipped default. Version and banner string bumped together.

**The receipts — his hypothesis is not supported.** 322 fires from one Axi real-tick run
(Apr 1 → Sep 15, M5, model 4) were joined 1:1 to their own MT5 outcomes, 305 closed:

| measure of "too near the selling volume" | winners' median | losers' median | gap |
|---|---|---|---|
| reaction / setup average (the live rule) | 0.856 | 0.865 | +0.009 |
| reaction / swing MAX (his literal words) | 0.815 | 0.810 | −0.005 |
| reaction / swing average | 1.385 | 1.335 | −0.050 |

No separation in any form. His named trade, 11 Sep 04:30 (−$86.30), fired at 0.87 — the
**52nd percentile**, inside the best-performing band. It was an ordinary setup that lost.

**What the same data DID show — the shape is a band, not a ceiling.** By quintile of
reaction/setup, and stable in both walk-forward halves independently:

| band | trades | WR | $/trade |
|---|---|---|---|
| 0.39–0.76 (quietest) | 61 | 36% | **6.40** |
| 0.76–0.83 | 61 | 46% | 23.13 |
| 0.83–0.89 | 61 | 48% | **27.38** |
| 0.89–0.94 | 61 | 39% | 12.89 |
| 0.94–2.05 (loudest) | 61 | 39% | 5.68 |

The QUIETEST fifth is the worst group on the book. That contradicts the document's *"the
lower the volume on it, the stronger the signal"* read as a monotonic rule.

**Why the floor still ships OFF.** Swept 0.00→0.84 at the shipped geometry. Apr–Jun picked
0.72 (+$3,600 vs +$3,545 with no floor, +$55 on 13 fewer trades); Jul–Sep gave that same
0.72 **+$1,640 vs +$1,672 with no floor** — worse. The out-of-sample best was 0.56, a
different value. A $55 in-sample gain that inverts out-of-sample is noise, so the
parameter exists and stays off.

**Ceiling re-confirmed at 1.00.** Full sweep 0.50→1.05 × WickMode {0,2}, both halves:
1.00 is an interior optimum, not a bound — 1.05 is worse in Apr–Jun, tightening is
monotonically worse from 0.95 down. Tightening to 0.85 (the value that would have
refused his named trade) costs **$2,473 of the $5,217**.

**Receipts:** `mt5/_tester_runs/axi/AXI_bt_051034.htm` · grids `vratio`, `vfloor` in
`monitor/strategy_lab/axi_sweep.py` · 24-pass sweeps per half, Axi XAUUSD.pro M5 model 4.

---

## VSISA v1.00 — a NEW EA, a new strategy (2026-09-09)

**Zee:** *"Since the diamond EA is not converging to a profitable strategy, we will
tonight write a new EA based on a new strategy... so i've written a new strategy called
LAWS_VSISA. Read and implement this strategy as an EA. then test this EA's performance
on the 5 minute chart."*

Volume Spread Imbalance Shift Analysis — Sajid Ahmed's method, from the 22-part course
Zee downloaded plus his own `LAWS_VSISA.md`. Rules inferred into `LAWS_VSISA_INFER.md`
(13 laws, each carrying the quote it came from). **Magic 88201. XAUUSD M5.** Entirely
separate from the Diamond — different magic, different timeframe, nothing shared.

### The engine, in four lines

1. a **cluster** of 2 same-direction bars carrying big volume — effort;
2. a **reaction** bar closing the other way — that names which side the volume was;
3. the reaction arrives on **LOW volume** — the resting orders are gone. *This is the
   trigger and it is a veto, not a score;*
4. enter on its close, stop past the extreme, target a multiple of the risk.

### Receipts — SEVEN MONTHS of real ticks, not one

M5 XAUUSD, model 4 (real ticks), delay 163 ms, 0.10 lots, deposit 50,000,
2026.02.02 → 2026.09.01. Tuned on August alone, then run on the six months it had
never seen.

| month | SHIP (H1 trend) | no trend filter |
|---|---|---|
| 2026-02 | −49.20 | −277.50 |
| 2026-03 | +207.80 | +355.60 |
| 2026-04 | +658.30 | +424.10 |
| 2026-05 | +156.20 | +366.60 |
| 2026-06 | +685.30 | +525.30 |
| 2026-07 | +638.60 | +432.90 |
| 2026-08 *(tuned)* | +830.60 | +1386.50 |
| **TOTAL** | **+3,127.60** | **+3,213.50** |
| trades | 120 | 244 |
| win rate | **34%** | 27% |
| profit factor | **1.94** | 1.42 |
| max equity DD | 0.95% | 0.99% |
| green months | 6/7 | 6/7 |

**Shipped WITH the H1 trend filter**: same money for HALF the trades and seven more
points of win rate at identical geometry — which is exactly the standing goal
(`project_goal_winrate`), and it is bought with fewer trades rather than wider stops.

August is the best month and August is where it was tuned, so some of that is fit. The
other six months are the honest number: **+$2,297 across months it never saw, five of
six green.**

### Laws that EARNED their place

| law | receipt |
|---|---|
| LAW 3 — reaction must be quiet | leaving it unconstrained (LowVolPct>1.1) scores **+$621** against **+$1,024** constrained, same August window |
| LAW 3 — quiet vs the CLIMAX, not vs normal | `QuietRef=0` swept every top row; `QuietRef=1` appears once, at rank 22, on 2 trades |
| LAW 8 — breakeven at 1R | +$1,386.50 with, +$1,212.70 without, otherwise identical |
| LAW 8 — target 2.5R | interior optimum; 1.5R and 3.0R both worse |
| LAW 9 — trade with the H1 trend | the whole reason the ship config exists — see the table |
| LAW 4 — 2-bar cluster | beats 3-bar on net in every sweep (3-bar wins on PF with a third the trades) |

### Laws that were TESTED and did NOT survive

| law | receipt |
|---|---|
| LAW 13 — the fake break | `FakeBreak=false` in **all 30 top rows** of a 336-pass August sweep. This is Zee's own tier-3 "strongest" case, and it does not hold up on M5 gold |
| LAW 6 — the wick | `WickMode=0` beats both "require" and "override" in every paired comparison |
| the no-supply test (confirmed entry) | **+$233 best, most variants negative**, against +$3,213 for the aggressive entry |

**The no-supply test needed fixing before it could be judged.** The first cut compared
the test bar's volume to the REACTION bar — which LAW 3 has already forced to be quiet —
so it asked the test to be quieter than something already quiet, and fired **zero trades
in 48 passes across seven months**. That was my arithmetic, not his rule. Re-measured
against the climax like every other "small volume" in the course, it fires properly and
then genuinely loses. Only the second number is evidence.

### What "volume" actually is here — MEASURED, not assumed

```
VOLUME SOURCE iRealVolume 0 reads, tick-count fallback 8,006,496 reads
             — EVERY judgement used TICK COUNT
```

The broker publishes no exchange volume for gold CFD, so every VSISA decision is made on
**tick count**. Defensible — it is roughly what the teacher reads on his own retail
terminal — but it is a THIRD number alongside broker real volume and the OANDA feed the
Diamond uses, and the EA prints the split at the end of every run so it can never
quietly change underneath us.

### Also tested, also rejected (seven months each)

| variant | receipt |
|---|---|
| LAW 7 — the anomaly (tiny spread, huge volume) | every `Anomaly=true` pass collapsed to 1-4 trades; best +$305, several at zero |
| engulfing reaction required | +$640 best against +$3,376 |
| rising cluster volume required | +$580 best |
| `QuietRef=1` (quiet vs the market, not vs the climax) | one appearance at rank 22, on 2 trades |

### The lookback is a PLATEAU, which is the reassuring part

Seven months, net by `InpVolLookback`: 30 -> $3,284 · 45 -> $3,385 · **60 -> $3,377** ·
75 -> $3,050 · 90 -> $3,196 · **100 -> $3,128** · 105 -> $2,948.

No spike anywhere — a broad flat region, which is what a real effect looks like and what
a curve fit does not. Adjacent settings swing ~$300, so the $249 by which 60 beats 100
is noise. **Shipped at 100** because with net indistinguishable the standing goal decides:
34% WR / PF 1.94 / 120 trades against 60's 31% / 1.83 / 153, at identical geometry.
Lookback 60 is validated too (+$3,376.50 · 153 trades · 31% · 6/7 green) and is a
one-line change if he wants the trades instead.

### A tester trap worth remembering

An "run it on the compiled defaults" validation returned **0 trades**, and its REACH line
quoted thresholds that had been replaced two hours earlier. **An empty `[TesterInputs]`
section does NOT fall back to the EA's compiled defaults — MT5 reuses the inputs it
cached for that EA from a previous run.** `vsisa_court.run_arm()` now refuses to launch
with an empty input list rather than produce a confident wrong answer.

### Honest cautions

- **February loses** (−$49.20) and it is the earliest month. Not fatal, but the strategy
  is not all-weather.
- **27–34% win rate is by design** (2.5R target), not a defect — but it means long
  losing streaks are normal and must not be read as a broken EA.
- **His 2–3 pip stops did not transfer.** Those are FX-major pips; the ship uses a 30-pt
  buffer with a 60-pt floor because a stop narrower than gold's spread is a guaranteed
  loss on entry. Results were insensitive to this (10/30/50/70 all close), which is
  reassuring.
- **The tester's spread is the broker's recorded spread**, and 120 trades over seven
  months is roughly 17 a month. Live behaviour is the only thing that settles it.

### Files

`mt5/VSISA.mq5` · `LAWS_VSISA_INFER.md` · `monitor/_vsisa_transcripts/` ·
`monitor/strategy_lab/vsisa_court.py` (per-day + funnel) ·
`vsisa_sweep.py` (parallel variant search) · `vsisa_validate.py` (month by month)

---

## VSISA v1.24 — the loud gate was too strict (2026-09-17)

**Shipped:** `InpBigAvg 1.20 → 1.10` · `InpBigPct 0.80 → 0.70`. Nothing else moved.

**Why.** Zee asked for more trades: *"waiting the entire day for the EA to take just 1
trade is slow n boring."* The tester's own funnel says 89% of candidate reactions die at
the LOUD test, so that gate was asked what it charges to relax rather than removed.

**Receipts** (Axi rig, real ticks, 2026.01.01–09.16, 0.28 lots, MT5 Strategy Tester):

| | v1.23 | **v1.24** |
|---|---|---|
| net | +$11,911 | **+$13,689** |
| trades | 120 | **143** |
| win rate | 52% | 51% |
| max drawdown | $650 | $778 |
| net per $1 DD | 18.32 | 17.59 |
| walk-forward halves | 5.52 / 13.67 | **6.58** / 12.09 |

+15% money and +19% trades with the win rate intact. Ship-verified: a run with the
inputs pinned to the new values returned 143 / +$13,689 / 51% / $778 — the experiment
exactly.

**It is a ridge, not a spike.** bigAvg at bigPct 0.70: 1.05 $11,927 · **1.10 $13,689** ·
1.15 $12,828 · 1.20 $12,028 · 1.25 $10,470. bigPct at bigAvg 1.10: **0.70 $13,689** ·
0.75 $13,642 · 0.80 $12,927 · 0.85 $12,141. A smooth hill both ways, every neighbour at
or above shipped.

### What was REJECTED the same night, and why

Frequency beyond ~1 trade/day does not pay. Resized so each config's worst drawdown fits
a 10K funded account's 10% limit, the raw-net ranking **inverts**: `no fake break` looks
like +63% money (+$19,460) and becomes **+$5,660** at the 0.081 lots it needs to survive.
`LOUD+fade0.65/look5` earns the most raw money of all (+$14,719, 1.40 trades/day) and
lands at +$9,826 — below shipped.

- **`InpMaxOpen` 3 and 4 are byte-identical to 2** — the concurrency cap never refused a
  trade. Same for `InpSetupMax 14`. Do not re-test these.
- **The exit is exhausted.** `InpRatchetStep 12` is byte-identical to step 8 and
  `InpTargetR 15` barely moves — third confirmation that these trades all die on ONE
  ratchet lock and never see the target. `InpRatchetStart 2.00` is optimal.
- **`InpSetupGaps 1`** destructive again: +$7,672 at $1,578 DD.

### The harness bug this ship uncovered

`monitor/strategy_lab/vsisa_lab.py`'s `SHIPPED` dict was still the **v1.19** pin — wick 2,
ratchet step 1.0, swing 10, target 5R — and passed **no fade inputs at all**, four
versions after the fade shipped. Every "baseline" row it printed was a retired config. It
is now re-pinned line-by-line from the `input` declarations in `mt5/VSISA.mq5`, and the
corrected baseline reproduces v1.23 exactly. **Any VSISA comparison made against that dict
between v1.20 and 2026-09-17 should be re-checked.**

### Files

`mt5/VSISA.mq5` · `monitor/strategy_lab/vsisa_lab.py` (re-pinned) ·
`monitor/strategy_lab/_vsisa_freq{,2,3,4,5}.py` · `_vsisa_ship124.py` ·
`VSISA_AXI_OPTIMISATION.md`

---

## VSISA_Pullbacks v1.00 — a SECOND EA, built for frequency (2026-09-17)

**New EA. Magic 88202.** VSISA (88201) is untouched and keeps trading its own way.

**Why.** Zee, after a night in which six separate routes to a busier VSISA all failed the
funded-account drawdown test: *"we're not beating the live EA here. we want a separate EA
based on VSISA which trades more frequently. i know there's a drawdown thing going on ..
maybe in future days we'd find a hack ;) to make it less drawdown or more accurate?"*

A deliberate product decision — frequency now, drawdown later, on an EA that cannot hurt
the live one. v1.24 is therefore NOT the benchmark. The objective was the most trades per
day that stays clearly profitable with **both walk-forward halves positive**; robustness
was the one thing not deferred, because a config that dies in H2 is not a drawdown problem,
it is the absence of an edge.

**Receipts** (Axi rig, real ticks, 0.28 lots, MT5 Strategy Tester) — ship-verified, the
compiled binary reproduced all three windows to the dollar:

| window | trades | net | WR | maxDD | net per $1 DD |
|---|---|---|---|---|---|
| **FULL** Jan 1 – Sep 16 | **1,864** (10.38/day) | **+$28,757** | 42% | $3,340 | 8.61 |
| H1 Jan – May | 860 | +$19,144 | 43% | $3,340 | 5.73 |
| H2 May – Sep | 1,004 | +$9,756 | 41% | $2,831 | 3.45 |

**10.38 trades a day against the live EA's 0.80** — 13×, with both halves strongly
positive and H2 taking MORE trades than H1.

### What makes it a different EA, not a preset

| input | VSISA v1.24 | **Pullbacks** | why |
|---|---|---|---|
| `InpFakeBreak` | true | **false** | admits PULLBACK lows — dips inside a move. A chart study of 59 bottoms found the sweep requirement rejected **all** of them, five sessions running. |
| `InpLowVolPct` | 1.00 | **5.00** | quiet CAP lifted, so no-supply *and* loud stopping-volume reactions both qualify |
| `InpTrendTF` | 30 | **0** | the camel trend HELPS VSISA and HURTS this EA — built to read sweep reversals, wrong tool for pullbacks. Removing it added trades, money and half-stability at once. |
| `InpRatchetStart` | 2.00 | **1.50** | the accuracy lever: 38% → 42% WR and the best ratio in the regime. Ridge: 1.00 $12,359 · 1.25 $19,195 · **1.50 $28,757** · 1.75 $27,468 · 2.00 $23,824 |
| `InpFadePct` / `Look` | 0.60 / 4 | **0.70 / 5** | the frequency lever |

The three levers reinforce: together they beat every one alone, and drawdown FELL from the
base's $4,231 to $3,340.

### The deferred problem, stated plainly

$3,340 of drawdown does not fit a 10K funded account's 10% limit at 0.28 lots. At the
**0.084 lots** that do fit, it returns about **$8,610** against v1.24's $13,689. That is
Zee's accepted trade, not an oversight. **Their drawdowns ADD on a shared account** — this
EA needs its own account or a carved-out allocation.

When the hack is hunted, two doors are already known to be shut, both tested 2026-09-17:
**a tighter stop** (buffer 120→40 took net $19,740→$10,821 AND raised drawdown
$4,207→$4,340) and **`InpDayLossStop`** (made drawdown worse at every setting, by removing
the trades that recover the day). The live doors are sizing, a better exit — `ratchetStart`
already bought 4 points of win rate — or a separate account.

### Harness change shipped with it

`axi_sweep.py` hardcoded `Expert=VSISA`. A second EA on the same rig would have silently
tested the WRONG BINARY and reported v1.24's numbers under a Pullbacks label — the same
class of bug as the stale-compile found the same morning. It now takes `--ea`.

### Files

`mt5/VSISA_Pullbacks.mq5` (new) · `monitor/strategy_lab/axi_sweep.py` (`--ea`) ·
`_vsisa_freqea.py` · `_vsisa_freqea2.py` · `_pb_ship.py`

---

## TurtleTradeLogger v1.05 / v1.06 — the ledger itself was lying (2026-09-25)

**Who ordered it:** Zee — *"can the manual circular meter on this page take trade
history from the blueberry account.. these trades are taken by me today on blueberry"*.

**What it was meant to be:** a small change so the Manual dial on claudezeeshan.com
could show Blueberry only. **What it turned out to be:** the reason the dial had
nothing to show.

### v1.05 — account + server columns

`turtle_fills.csv` lives in **Common\Files**, shared by every terminal on the machine,
and carried no account identity. Magic separates EA from EA; it cannot separate
Zee-on-Blueberry from Zee-on-anything-else, because both are magic `0,Human`. Rows now
end `...,magic,ea,account,server` — appended at the END, so every reader that indexes
by column keeps working and pre-upgrade rows simply have no 14/15.

`dashboard/claude_trader/server.js` passes account through as a 4th element of each
`/api/fills-history` row. **A filter on it must treat `''` as UNKNOWN, never as "not
Blueberry"** — otherwise the dial silently drops everything logged before today.

### v1.06 — THE BACKFILL WAS APPENDING NOTHING, and said so in a way that looked fine

Attached to the Blueberry chart (5116967, `BlueberryMarketsSVG-Live`, XAUUSD.pi M1), the
logger printed:

```
TurtleTradeLogger: backfill scanned 545 deals since 2026.09.10 — appended 0 missed
```

It had his trades in hand (deals #16298933-37, sells at 4272.01) and wrote none.

**Cause:** `HistoryDealSelect()` is documented to CLEAR the selected-history list and
refill it with the single requested deal — and `LogDeal()` calls it on its first line.
So `BackfillMissedDeals()` destroyed, on iteration zero, the very list it was walking.
On a fresh funded account deal zero is the opening BALANCE credit, rejected as
not-a-trade, so the cache was wiped before one real fill was reached. Fixed by
collecting every ticket BEFORE logging any of them.

**Why this matters beyond one dial:** the failure is invisible from outside. The
open-positions snapshot keeps ticking, the EA reports a large scan, and the account
looks monitored while recording nothing. Any P&L drawn from this file for a newly
attached account before today should be treated as UNVERIFIED, not as zero.

**Not yet done:** the dial is still unfiltered. Filtering was deliberately left until a
Blueberry row exists to check it against — a filter written against no data is a guess.

### Files

`mt5/TurtleTradeLogger.mq5` (v1.04 → v1.06) · `dashboard/claude_trader/server.js`


---

## 2026-10-03 → 10-07 — TickSpeedGauge v1.00 → v1.53, RiskGuardButtons v1.00 → v1.14

Two new EAs. Full working notes in `TICK_SPEED.md` (57 sections) and the handover in
`RESUME_HERE_2026-10-07.md`.

### `mt5/TickSpeedGauge.mq5` — v1.53 — RESEARCH ONLY, DOES NOT TRADE

An order-flow panel: speed dial, bias dial, sweep dial, trapped dial, two spring coils, nine
verdicts, and a per-second CSV logger. **It never places an order.**

Its real output was the logger. Every number below came from it, and the data is now committed
to `data/tickspeed_logs/` because MT5's `Common\Files` does not travel with the repo.

**What it established:**

* **Only PXBT serves a usable book.** 20 levels with 500–1100 lot sizes on `XAUUSDp`. Exness
  returns no DOM at all; Blueberry returns 2 levels with volume **1 and 1 forever**, which
  makes OBI identically zero while the panel still reported `BOOK` mode. v1.53 demotes such a
  book to tick mode loudly rather than displaying a constant as a signal.
* **No broker here tags the aggressor.** Feed probe on all three: flags 0.0%, last 0.0%,
  volume 0.0%. Direction can only come from the book.
* **Nothing under ~10 seconds can be traded on gold.** Mean move must beat the spread before
  any win rate matters; at 1s the mean move is 0.32× the spread, so no win rate pays.

**And four findings that REVERSED, which is the more important result:**

| | looked like | was |
|---|---|---|
| SPRING | 86% @10s, p=0.0001, 36 episodes, passed the mirror test | **38% on gold** |
| SWEEP | 87% @3s, 71 episodes | **never fires on gold** |
| GET READY | "catches 15 of 20, 4s lead" | beat a same-frequency random light by **2 points** |
| ranging block | "chop is poison" | **inverted** at the 5/30 geometry |

All four were fitted on PXBT `ETHUSDTp`, where the mid moves in **5%** of seconds. Gold moves
in **85%**. They were measuring a near-frozen quote feed, not microstructure. Permutation tests
and mirror tests both passed and still did not survive a change of instrument.

### `mt5/RiskGuardButtons.mq5` — v1.14 — THE LIVE ONE

Built 2026-10-06, the day a **$200 PXBT account was liquidated on borrowed money** after lot
size went 0.01 → 0.1, a loser was held, and the position was flipped at the extreme.

The arithmetic, from Zee's own logged ticks: at 0.1 lots a $200 account has **20 points of
room** on a market whose 15-minute range is a median 6.8 points, and a 20-point adverse move
occurs at **10.5%** of entry moments. The direction was not the problem.

Manual BUY/SELL/CLOSE buttons with every limit enforced in code:

```
0.01 lots hard-capped          mandatory stop on EVERY order
max 5 open, total risk <= 4%   emergency close at -10% floating, checked every tick
daily loss cap 5%              12-loss cooldown, read from deal history
support/resistance block       forming candle must agree with the click
5/30 geometry (InpFixedSLPips 5, InpTargetR 6): random wins 17.9%, breakeven 19.1%
```

**Bugs found and fixed in it, each of which would have cost money silently:**

1. **`PipSize()` on metals** returned `point` (0.01) instead of the 0.10 gold pip, making every
   pip input **10× too small**. The 5-pip stop became 0.05 against a 0.17 spread — *inside* it.
   Caught only because a startup line printed "17.00-pip spread". It now prints pip size in
   PRICE on attach.
2. **`LossStreak()` omitted `DEAL_COMMISSION`** while `Score()` included it. On a raw-spread
   account — both brokers in use — a +$0.50 gross trade is a net loss, and the streak guard
   reset on it.
3. **`InpBlockRanging` was honoured in one of four places.** Switching it off stopped the
   refusal but still greyed the buttons and printed the warning.
4. **`OBJ_LABEL` is single-line** — it ignores `\n`, so a six-line panel drew on top of itself.
5. **Light text on a white chart** was invisible; colour now derives from `CHART_COLOR_BACKGROUND`.

### Files

`mt5/TickSpeedGauge.mq5` (new, v1.53) · `mt5/RiskGuardButtons.mq5` (new, v1.14) ·
`monitor/deploy_ea.py` (+`exness` target) · `monitor/strategy_lab/tickspeed_calibrate.py` (new) ·
`TICK_SPEED.md` (new, 57 sections) · `RESUME_HERE_2026-10-07.md` (new) ·
`data/tickspeed_logs/` (new — 34 MB of evidence, gzipped to 6 MB)

### State

**The measurement apparatus is correct and there is no validated edge yet.** Instrument,
horizon and geometry are settled; the entry is not. `RiskGuardButtons` makes being wrong
survivable while that question is answered.


## ZeeUHV_TurtleTV v1.00 - 2026-11-05 (magic 88420) - BUILT, not tested

Zee: "write an EA that follows -> Write a UHV EA that follows the Turtle TV UHV engine and its settings -> I'll TEST IT MYSELF in the MT5
strategy tester once the EA is compiled and ready to attach" + "you can reuse the diamond EA we already have the code for".

- `mt5/ZeeUHV_TurtleTV.mq5`: the Diamond detection (retracement origin, UHV, breakout, camel_trend, laws - from ZeeUHV_Diamond v1.27 via
  monitor/TurtleTVUHV/uhv_diamond.py) + Zee's Pine camel humps for the side + LAWS.md momentum (0.70) and quieter breakout, on tick volume.
- Settings = Turtle TV UHV's names: InpUhv* (entry instant/close, pre-break, stop modes, SlBeyond, RR, FixTp, BeR, MaxSecs, LossSecs, lots),
  InpDet* (camel, detection, UHV/breakout shape), range boxes InpBands*/InpRangeLook*/InpBandOff (ghosts block), trail InpXTr/K/Act.
- Exits managed by the EA on each tick (as uhv_engine._play) + a broker safety stop 0.5 pip beyond.
- Left out: InpUhvSaad (Saad filters), InpTtdOn (Turtle Trader Desk group), the 0.3 s latency (the tester's delay setting stands in).
- Compiled clean in the PXBT terminal (0 errors, 0 warnings). Preset `ZeeUHV_TurtleTV_97.7.set` = Zee's save 2026-11-05 05-45-38
  (Turtle TV Python: 97.7% WR, 7,631 trades, -$25,526 at 1 lot - a hypothesis). No MT5 result yet; not checked trade by trade (Zee's call).

### ZeeUHV_TurtleTV v1.01 - 2026-11-05
Zee's first tester runs went in on the v1.00 defaults (2R target, 5 pips beyond), not his 97.7% setting - the preset was not loaded,
so targets sat 13-20 pips away ("it went into +20, +80 even and we didn't close the trade"). v1.01 makes his save 2026-11-05 05-45-38
the defaults: SlBeyond 19, RR 1, FixTp 0.1, BeR 0, TpPips 4, his range boxes. Trading logic unchanged.

### ZeeUHV_TurtleTV v1.02 - 2026-11-05
MT5 on v1.01 (the 97.7% save), PrimeXBT EURUSDp real ticks, 1 Jan - 15 Jul (account empty at $4 on 15 Jul): from the DEAL prices
5,172 trades, 66.0% WR (3,414 won / 556 at $0 / 1,202 lost), -2,502 pips = -$25,018 at 1 lot. The EA's own "target" prints said 97.3% -
the 0.1 pip target fills a tick late and slips to $0 / a loss. Net matched Turtle TV (-$25,526); the win rate did not.
Zee: "let's test the 95.1% setting as it has i think higher tp setting than 0.1". v1.02 defaults = save 2026-11-05 04-18-08:
stop mode 2 (beyond the breakout candle) + 20 pips, fixed TP 0.6 pip, BE off, every range box ticked. Trading logic unchanged.

### ZeeUHV_TurtleTV v1.03 - 2026-11-09 - the TWICE AN HOUR save's loss filters, MT5-tested
Zee: "saved winner is TWICE AN HOUR - 2+ trades every weekday hour, 98.46 pct (11656 trades) in Saved settings -> can you run mt5 tester on it".
No EA had the save's filters (v1.02 stopped at geometry + detection + range boxes), so v1.03 ports them from monitor/TurtleTVUHV/uhv_filters.py /
uhv_engine.py one to one: InpUhvNoClose (16:45-17:45 New York by the tick time, US DST rule, InpSrvUtcOff 0 = the engine's "server time is UTC"),
InpUhvMaxTrigSpread (ask-bid at the breakout tick), InpUhvMinTicks (mean tick volume of the last 10 closed candles), InpUhvSpikeAtr/SpikeBars and
InpUhvMinSpanAtr/MinSpanBars on a 14-candle true-range mean (sim._atr_adx), InpUhvMaxFlips60/FlipsBars (share of close-direction flips),
InpUhvWickFake/WickBars (1-candle pivots, >=, known one candle later), InpUhvWall/WallTouches/WallBars/WallFig (tested 00-figure walls 0..x pips
ahead), and InpMaxPos (rounds open at once; the single round became an array of 64). Defaults = the save (stop mode 1 beyond 22.5, RR 1,
FixTp 0.1, PreBreak 1, TpPips 4, BandOff 0, every box ticked, InpMaxPos 2).
- Rig: C:\mt5_rig_pxbt with the live PXBT terminal's EURUSDp ticks copied in (Bases\PXBTTrading-1\ticks, 122 MB; the 2026 .hcc was locked, the
  rig downloaded the bars itself). axi_rig.compile_ea / run, model 4 "100% real ticks", random delay, 6 Mar-5 Nov 2026, $100k, 1 lot, 44-55 s a run.
- Run 1 found two EA bugs: a rejected close (Friday 21:00 "market closed", 65 of them) dropped the round and left the position open - 6 positions
  rode to the end of the test (+$17.8k on 4 Nov, an artifact); and with the random delay the position can appear after the order, which the old
  "not found = closed by the safety stop" read as a finished round. Fixed: a rejected close keeps the round on and retries; a round waits up to
  10 s for its position; a sweeper closes any position of ours no round tracks (fired on 32 positions in run 2, 0 in run 3).
- **Run 3 (clean): 11,244 trades, net -$21,556, PF 0.56, DD $22,046 (22%), 1 end-of-test close.** Breakdown of the exits: 179 full stops
  (1.6%, -$42,571) - the tester's 179 losses exactly (1.54%); 26 mid losses; 1,875 small losses (16.7%, -$5,180); 1,458 at $0 (13.0%); 4,238 wins
  of $0-2 and 3,467 wins above $2 (+$27.3k). **WR 81.5% with $0 exits counted as wins, 68.5% strictly positive, vs 98.46% in the Turtle TV tester.**
  Net matches the tester (-$22,120) within 3%, trade count within 4%, and the structural loss rate is the same: the entries and filters are faithful.
  The gap is the 0.1-pip target: in MT5 the close at "target" fills a tick late, so a third of the trades end at $0 or a few dollars down (the v1.01
  lesson of 5 Nov, again). This is the setting's geometry, not the filters.
- Report kept at monitor/TurtleTVUHV/runs/ZeeUHV_TurtleTV_TWICE_AN_HOUR_mt5.htm; the saved setting carries the result in its row.
- **MT5 target sweep (same evening):** FixTp 0.2-3.0 at 2 positions, 0.8-1.5 at 4 and unlimited positions (14 runs, ~50 s each). WR peaks 93.2-93.4% at 0.8-1.0 pip; wider loses more stops than it saves. Chosen: **FixTp 1.0 + InpMaxPos 4 = 9,963 trades (2.4/h), 527 stops (5.3%), WR 93.2%, -$15,065, PF 0.88, DD 17%** (saved setting 'TWICE AN HOUR - MT5 tuned ...', report runs/ZeeUHV_TurtleTV_TWICE_tp1_mp4_mt5.htm). Every target is net negative (22.5-pip stop vs 1-pip target needs 95.7% to break even).

### ZeeUHV v1.08 + InpDetDojiUhv - 2026-11-14 - a doji inside the retracement can be the UHV

Zee, on B3 PURE's 26 Oct 3:28 PM sell: "the uhv selected is 326 pm .. but the 325pm candle has higher volume than the 326 so that one should be the uhv".
The 3:25 candle closed exactly where it opened (1.12015, 87 ticks against 74): the detector only counted counter-COLOURED candles, so a doji was skipped.
- `InpDetDojiUhv` (uhv_diamond DOJI_UHV, uhv_engine DET, scan.py, EA v1.08): 1 = a doji inside the retracement can be the UHV. Off by default (B3 / B4
  unchanged); ON in the saved B3 PURE and in ZeeUHV_B3_Pure. With it the 3:28 PM sell is not taken (the red candle did not close below the doji's low).
- B3 PURE now: 870 trades whole data, shown run 99.77% +$382, average MT5 run 99.48% -$173 (was 827 / 99.34% / -$476). MT5 (random delay, to 5 Nov):
  843 trades, 842 on the tester's ticks, 4 not won = 99.53%, -$120 (tester average 3.7 not won, 99.56%, -$49).

### ZeeUHV v1.07 + ZeeUHV_B3_Pure + chart setup marks + engine InpUhvRetEnd - 2026-11-14

Zee, inspecting B4's trades on the chart (trade #1441): "we're not waiting for the retracement to end .. and so we pick up uhvs which are lesser than
upcoming uhvs in the same retracement" -> "let's do a purify of the strategy ... make a B3 version of saved setting which has it fixed".
- **Chart (static/app.js + uhv_engine.trade_setups):** every trade shows `ret.` on the candle where the retracement starts, `uhv` on the UHV candle, a thin
  dotted line along the level being broken to 4 candles past the entry, and "$X earned / $X lost" on its label. The info line starts with the name of
  the setting on screen (and how many settings differ from the save last loaded).
- **Measured first (tester average, engine only): waiting for the retracement to end with the instant entry** (`InpUhvRetEnd` 1 / 2 / 3) is worse:
  B3 99.21% -> 98.86-98.98%, B4 99.65% -> 98.69-98.95%; at 1:1 / 1:2 targets 46-47% / 30-32%. 85% of B3's entries fire before any trend-coloured candle
  has closed since the UHV; in 15% the entry candle itself becomes a louder counter candle (98.13% vs 99.40%).
- **Saved setting "MT5-LABEL B3 PURE - candle closes beyond the UHV of the whole retracement"** = B3 + InpUhvEntry 0 (LAWS.md breakout: a momentum,
  quieter, trend-coloured candle closes its body beyond the UHV level; entry on the next tick) + InpUhvPreBreak 0 + InpDetRetStart 1 (the retracement
  counts from its first counter-coloured candle, so the UHV is the loudest counter candle of the whole retracement). Whole data: 827 trades, shown run
  99.64% +$79, average MT5 run 99.34% -$476.
- **EA v1.07** (all files): `InpDetRetStart`. New copy `ZeeUHV_B3_Pure.mq5` (magic 88428). MT5 (rig pxbt, random delay, to 5 Nov): 803 trades, the
  same 803 ticks as the tester, 4 not won = 99.50%, -$180 (tester average 4.7 not won, 99.42%, -$347). Parity check rerun after the engine changes:
  17 runs, 47,052 trades, no impossible outcome, all within 2 spreads. Compiled in Zee's PXBT terminal (8 EAs).

### ZeeUHV v1.06 + engine InpUhvCamExit - 2026-11-14 - the hump-line exit, measured: worse

Zee (trade #1441, held through many humps to a -$249 stop): "once we buy and the next candle's start going down .. we can kinda predict ok the trend is
now downwards let's exit the trade" -> "yes measure it".
- `InpUhvCamExit` in uhv_engine.py and the EA (v1.06, all 8 files): 1 = close at market when the camel hump line turns against the round (checked at each
  candle open, from the second candle after the entry), 2 = when it is no longer with it. Off by default. Exit reason 18 in the trade list.
- B4, whole data, average MT5 run: as saved 99.65% +$278 -> hump exit 91.02% -$1,614 (132 hump exits, none in profit, -$3,026; no full stops left).
  B3: 99.21% -$6,370 -> 90.68% -$9,875. MT5 (random delay, to 5 Nov): B4 + hump exit 1,420 trades, 115 not won = 91.90%, -$1,356 (engine 129.6, -$1,590;
  MT5 is a little better because its market close is delayed and some rounds reach the target meanwhile - not modelled).
- Also measured in the tester on B4: every tighter stop (15 ... 1 pip beyond) and every "close a loser after N seconds" is worse than the saved stop;
  98 trades went 3+ pips against and 93 of them still won.

### Turtle TV UHV tester = MT5 (InpUhvExec 1) + ZeeUHV v1.05 - 2026-11-14

Zee: "fix our internal python tester so it has no or near zero differences with MT5 tester ... the remaining few differences -> fix them -> so then
instead of going to MT5 for each run we can rely on the internal python tester we currently use on turtle tv uhv".

**What MT5's random delay is (measured on 29,565 replay fills):** a whole number of seconds, 0-8 at 10% each and 9-18 at 1% each (a digit 0-9; a 9 adds
one more digit). The order fills that many seconds after it is sent, at the price of that moment (the last tick at or before it). Given MT5's own fill,
a Python walk over the ticks reproduced the outcome of every position: 29,561 of 29,561 (target = a touch in whole points from the fill, inside a
trade session; stop = the order's price, first). Predicting without MT5's fill: expected stops 553.9 vs MT5's 552.5 a run (6 runs), 509.7 vs 508.6 (20 runs).

**Engine (monitor/TurtleTVUHV/uhv_engine.py):**
- New setting `InpUhvExec` (default 1): trades execute as MT5's Strategy Tester does with random delay and the target held at the broker
  (`_play_mt5`: delayed fill, the order's absolute stop, whole-point target inside a trade session paying exactly the target, a 24 h close that waits
  for the next trade session, a market close that holds its InpMaxPos place until its own delay has passed). 0 = the old tester.
- `InpUhvDelaySeed`: every trade's delay is fixed by its entry time and this number, so a setting always shows the same run; another number = another run.
- Every run also gives the average over all delays (stats mt5_n / mt5_exp_wins / mt5_exp_net / mt5_sd_wins; Overview card "Average MT5 run").
- Whole points where float32 ticks meet a level: the breakout tick against the level, the trigger price, the spread and the fill price are rounded to
  0.1 pip (a bid exactly on the level used to read as beyond it at random). B3 is now 8,469 entries to 5 Nov (was 8,416).
- hungry.py ignores the new mt5_ stats; app.js shows the card.

**EA v1.05 (ZeeUHV_TurtleTV + the 7 named copies, recompiled in the rig and in Zee's PXBT terminal):** the breakout tick is compared with the level in
whole points; a setup that arrives while InpMaxPos rounds are open is skipped for good (it used to wait for a later tick in the minute).

**Check: `py monitor/TurtleTVUHV/mt5_parity.py 3`** (16 MT5 random-delay runs, 52,782 trades, 321 s; rig pxbt, EURUSDp real ticks, 6 Mar-5 Nov 2026):
- Without a position limit: entries on the same tick and side 99.8% (B4 1,420 of 1,420; B3 8,455-8,463 of 8,467-8,470; the rest change from one MT5 run
  to the next, because an executing order hides ticks from the EA).
- Not one outcome the engine calls impossible (MT5 losing a trade that wins under every delay, or the reverse).
- MT5 trades not won against the engine's average (run-to-run spread): B3 71 / 65 / 68 vs 64.4 (+-4.5); B4 6 vs 4.5 (+-1.4); B3 no pre-break 26 vs 27.9;
  B3 candle close 7 vs 6.2; without the momentum rule 13 vs 14.2; B4 candle close 3 vs 2.8; candle close without the spread filter 28 vs 31.6 and 5 vs 4.7;
  stop 3 pips beyond the candle at 1:1 / 1:2: B4 738 vs 734.0 and 970 vs 966.0, B3 candle close 467 vs 469.5 and 635 vs 635.4. All within 2 spreads.
- With a position limit (InpMaxPos 1 / 2) the win rate and count agree (39 vs 40.4 not won of ~5,390; 61 vs 56.7 of ~7,400) but 300-600 entries differ:
  which setups find a free place depends on the random delays, and two MT5 runs differ from each other by as much (251 / 389 and 566 / 715).
- Not modelled: the swap on positions held overnight; the EA being blind while its own order executes.

### ZeeUHV_TurtleTV v1.04 + ZeeUHV_B3 / ZeeUHV_B4 - 2026-11-14 - B3 and the half rule as native EAs, MT5-tested

Zee: "create an EA of B3 and B4 = B3 + half rule 0.5 .. and compile and place in data folder of pxbt MT5 broker ... then i can run the
strategy tester on this EA".
- `mt5/ZeeUHV_TurtleTV.mq5` v1.04 (defaults = the saved setting MT5-LABEL B3) and two named copies that differ only in defaults:
  `ZeeUHV_B3.mq5` (magic 88421) and `ZeeUHV_B4.mq5` (magic 88422, InpUhvMaxEntryPos 0.5). Built by scratchpad ea/build.py from v1.03.
- New inputs: InpUhvLateUtcFrom, InpUhvFriCutAllNY, InpUhvMaxFromSwing (B3), InpUhvMaxEntryPos (the half rule), InpWriteCsv. MAXR 64 -> 512.
- The stop is the order's own stop loss at the engine's stop price (was a software stop measured from the slipped fill).
- The target: EURUSDp's stops level refuses a 0.1-pip take profit, so the EA closes at market at the touch (the tester report shows that:
  about 63% strictly positive) and counts every touch as UhvEntryReplay v1.06 does (whole points, inside a trade session, ticks hidden by an
  executing order read back). The Journal ends with "TARGET HELD AT THE BROKER: ..." and OnTester returns that win rate.
- **Bug found and fixed: candle volume.** The broker's M1 tick_volume counts fewer ticks than Turtle TV's bars (82 vs 103 a minute on
  9-11 Jun; prices identical), so the "loudest candle" differed and 11% of the entries were other setups (v1.03 had this too). v1.04 counts
  every tick of the minute itself. Entries identical to the engine at the millisecond: 7,516 -> 8,406-8,409 of 8,416.
- **Engine fix (uhv_filters.py InpUhvMaxEntryPos):** tick prices are float32, so an entry exactly at the half read as 0.5003 and was
  skipped (147 of B3's 275 exact-half entries). Now compared in whole points, as the EA: B3 + half 0.5 = 1,410 trades (was 1,263);
  on the MT5 labels (pb2c3, 6 runs) 99.67% / 4.7 stops (was 99.63% / 4.7).
- MT5 (rig pxbt, EURUSDp real ticks, 6 Mar-5 Nov 2026 - all trades fall on 9 Jun-4 Nov, the spread filter - random delay, 1 lot, ~20 s a run),
  target held at the broker: **ZeeUHV_B3 8,468 trades 99.29% 60 stops -$4,577, and a second run 8,471 / 99.14% / 73 stops / -$7,798**
  (replay: 8,397-8,416, 99.27-99.31%). **ZeeUHV_B4 1,420 trades 99.58% 6 stops +$34** (all 1,410 engine entries present).
  Reports monitor/TurtleTVUHV/runs/ZeeUHV_B3_v104_mt5.htm, ZeeUHV_B4_v104_mt5.htm (the reports show the market-close figures).
- **ZeeUHV_B3_NoPreBreak** (magic 88423, same day; Zee: "another version which is B3 -> but with pre-break turned off"): B3 with InpUhvPreBreak 0.
  MT5 same window, random delay, target held at the broker, two runs: 3,315 trades 99.06% 31 stops -$4,044; 3,312 / 99.15% / 28 / -$3,359.
  3,272 of the engine's 3,278 entries at the millisecond. Report runs/ZeeUHV_B3_NoPreBreak_v104_mt5.htm. Compiled in Zee's PXBT terminal.
- **ZeeUHV_B3_CandleClose** (magic 88424, same day; Zee: "we wait for candle close above the uhv high for a buy trade ... 1. its a momentum candle
  2. its a low volume candle (volume lower than UHV)"): B3 with InpUhvEntry 0 - the engine's LAWS.md entry (the first trade-coloured candle whose body
  closes beyond the UHV level; body >= 70% of its range; fewer ticks than the UHV), entered on the first tick after the close. InpUhvMaxTrigSpread now
  also applies to this entry (the spread at the entry tick) in the EA and in uhv_engine.py; no saved setting was affected.
  MT5 same window, random delay, target held at the broker, one run: 920 trades 99.35% 6 stops -$544 (920 of the engine's 922 entries).
  Without the momentum rule (InpDetMomBody 0): 1,519 trades 98.95% 16 stops -$2,274. Report runs/ZeeUHV_B3_CandleClose_v104_mt5.htm.
- **Three more candle-close copies** (same day; Zee: "1. b4 with candle close 2. b3 and b4 with candle close and spread filter turned off"). The half rule
  (InpUhvMaxEntryPos) cannot act on a candle-close entry (the close is already beyond the level: 922 trades with or without it), so the candle-close B4
  uses the UHV candle's own close instead: new input InpUhvMaxUhvClosePos 0.5 (the engine's filter of that name, in whole points).
  MT5 same window, random delay, target held at the broker, one run each:
  ZeeUHV_B4_CandleClose (88425): 157 trades 98.09% 3 stops -$577. ZeeUHV_B3_CandleClose_NoSpread (88426): 2,145 / 98.41% / 34 / -$6,396
  (old feed 6 Mar-9 Jun 720 / 97.64% / -$3,825; current feed 1,425 / 98.81% / -$2,571). ZeeUHV_B4_CandleClose_NoSpread (88427): 380 / 98.68% / 5 / -$863
  (old feed 134 / 99.25%; current feed 246 / 98.37%). Entries = the engine's (157/157, 2,138/2,144, 378/378).
- Compiled 0 errors / 0 warnings in the rig and in Zee's PXBT terminal (MQL5\Experts\ZeeUHV_B3 / ZeeUHV_B4, .mq5 + .ex5).

### UhvEntryReplay v1.04 - 2026-11-13 - speed: a 26,861-trade run in 33 s (was ~93 min)

Zee: "it sholdnot take 90 minutes each -> rather 90 seconds each ... if its taking more tell me". The EA walked every position ever
opened on every tick, and searched that list again per open position (cost grew with trades squared). v1.04 walks only the open
positions, looks for new ones only when PositionsTotal grows, grows arrays in blocks, logs CTrade errors only, and reads the deal
history once at the end. Same answer: the 976 save 99.49% / 5 stops (v1.03 99.49% / 5). Test tool only, never attach.

MT5 results added the same day (one random-delay run each, target held at the broker at each save's own target, 6 Mar - 5 Nov
2026, 16-34 s a run) for the 16 saves with 1+ trades per hour and tester WR > 94%: MT5 WR 94.95-98.41%, every one net negative
(-$12.5k to -$102.8k at 1 lot). The three "losers closed at N min" saves were not run (the replay has no time exit) and were deleted
at Zee's request (moved to settings/saved_deleted/).

### UhvEntryReplay v1.03 - 2026-11-13 - the 3-pip eject, and "net if each loss was ejected timely"

Zee: "net: if each loss was ejected timely +xxx.00" (a new line in the Saved table's MT5 Winrate column). Zee's testing rule
the same day: "we always go for -> MT5, random delay, target held at broker -> and nothing else. no delay is out of question so
it must not be tested. we don't need an average of 2 runs. just 1." The column now shows only that figure.

- v1.03 adds `InpEjectPips` (0 = off): closes a position at market once it is N pips against its own fill (bid for a buy, ask for a
  sell), the live game player's harvest eject (3 pips). The per-position log gains an "ejected" column. Test tool only, never attach.
- One random-delay run per save, target held at the broker, at each save's own 0.1/0.2-pip target, 6 Mar - 5 Nov 2026, 1 lot.
- **A 3-pip eject on every trade is worse on all 15 saves** (976 save: -$228 -> -$3,062, 128 ejects vs 5 stops): most trades that
  dip 3 pips recover to touch the 0.1-pip target.
- **Hindsight - only the losing trades closed at 3 pips** (that entry's MT5 fill in the eject run): 13 of 15 saves turn positive,
  976 save -$228 -> +$414, ONION 29 -$8,560 -> +$605. Not achievable by a rule; it is the value of telling a loser early.
  A loser that touched the target in the eject run (different random fill) keeps its full loss (conservative).
- Saves: `mt5_replay.broker_tp` = this one run (old 3-run median kept as `broker_tp_median3`), `ejected_timely`, `broker_tp_eject`.

### UhvEntryReplay v1.00-v1.02 - 2026-11-12 - MT5 execution of the tester's entries for every >99% save
Zee: "the best two onion entries you found, can u check their MT5 winrate? and also test all settings with winrate above 99% in the list of saved settings on MT5 and populate the MT5 winrate column in saved settings".
ZeeUHV_TurtleTV v1.03 has 52 inputs; the 15 saves above 99% use up to 40 UHV filters it lacks (SaadShape, SafeEr, MinErN, BuyRes, HourFrom, News, Box*, HarvestWins, ...),
so running them through it would test a looser setting under their names. New tool EA `mt5/UhvEntryReplay.mq5` reads the tester's entries (scratchpad mt5rp/export.py
writes Common\Files\uhv_rp_NN.csv: entry ms, side, stop price, target pips) and sends a market order at the first tick at or after each entry with the tester's stop.
- v1.00 put the 0.1-pip target on the order: EURUSDp's stops level rejected 386 of 976 ("invalid stops").
- v1.01 closes at the touch in software, measured from MT5's own fill (as ZeeUHV_TurtleTV v1.03).
- v1.02 registers targets from the position list every tick (the v1.03 random-delay race; counter "registered late" = 0 on all 60 runs) and writes
  <csv>.out.csv per position (touched the target, closed P/L) = the broker-held-target figure.
Tester exits for these saves are only stop or target (no lab exits active), so the replay's exits are the tester's. Rig C:\mt5_rig_pxbt, EURUSDp real ticks,
6 Mar-5 Nov 2026, model 4, $100k, 1 lot, ~15 s a run; 3 random-delay runs (median stored; run-to-run stops vary, e.g. 4 / 5 / 8) + 1 no-delay run per save.
- **No delay reproduces the tester** (976 save: tester 976 / 0 losses, MT5 975 / 1 stop / 99.9%). That shows the replay is faithful; it does not validate the settings.
- **Random delay, software target: 65.2-79.7% strictly positive, 78.5-87.4% counting $0 exits**, on all 15; full stops roughly 2-6x the tester's.
- **Random delay, broker-held target: 98.5-99.7%**; net positive on only 2 of 15 (the angel 610 save +$169, 03-40-14 +$340); a delayed entry alone roughly doubles the full stops.
- ONION 31: tester 2,160 / 15 losses / 99.31% -> MT5 delay 67.5% (24 stops, -$1,378), broker-target 98.94% (-$3,309), no delay 99.26% (+$213).
  ONION 29: 4,381 / 40 / 99.09% -> 68.0% (54 stops, -$3,849), broker-target 98.77% (-$8,382), no delay 99.04% (-$2,259).
- Each save carries `mt5_replay` (median, per run, broker_tp, nodelay, tester on the same window); the Saved table's MT5 Winrate column falls back to it
  (static/app.js mtWrCell). Median-run reports copied to monitor/TurtleTVUHV/runs/UhvRP2_NN_dK_mt5.htm.

### Saad_C_MaxPos3 v1.41 - 2026-12-15 - news filter (off), and what the 9-10 Dec / 19 Nov losses really were

Zee: "on 9th and 10th there was a -5206 loss trade on both days .. FOMC and CPI news ... find out how we can avoid such loss on news.. and
implement it so its not happening again" and, for the 19 Nov loss, "work hard on finding a solution, this is bread and butter for me".

- **v1.41 adds `InpNewsMode`** (MT5's economic calendar live; Common Files `news_calendar.csv` in the tester, written by the new script
  `mt5/NewsCalendarExport.mq5`: 15,564 USD events Nov 2022 - Jan 2027). **OFF by default**: with it off v1.41 trades exactly as v1.39.
- **The losses were not hit by a release.** PXBT's server clock is UTC:
  - 9 Dec: stopped at 14:50, four hours **before** FOMC (19:00), in the steady run-up.
  - 10 Dec: stopped at 13:20, ten minutes **before** CPI (13:30).
  - 19 Nov: a 07:24 BUY that bled 5 h, with no release that day before 13:30.
  - MT5 on PXBT XAUUSDp (rig C:\mt5_rig_pxbt, random delay) reproduces all three live trades.
- **News rules are not durable.** Same-fills effect of "no entries 60 min before .. 30 after FOMC / CPI / NFP":
  - tester: 2023 -$4.7k, 2024 -$2.7k, 2025 -$3.5k, 2026 -$3.1k
  - MT5 2025: -$2.5k / -$2.0k
  - MT5 2026: +$1.6k / +$5.7k / +$1.0k
  - The 8-hour version (it blocks both December losses): MT5 2025 -$5.0k twice, 2026 +$4.5k to +$10.8k.
  - Closing open trades before a release: -$36k to -$120k over 4 years (tester).
- **The pasted 19-Nov fixes:**
  - Close after 4 candles: MT5 2026 +$6.6k vs about +$46k (WR 85%); tester -$268k. A quarter of the winners take over 1 h. Refuted.
  - Session blackout: 07:00 and 13:00 UTC are among the best hours. Refuted.
  - **Risk sizing is the fix that matters.** MT5 2026 from $10k: fixed 2 lots wiped the account by March; `InpRiskPct` 5 made +$4,549
    (worst -$1,110); `InpRiskPct` 10 made +$14,005 (worst -$2,817, drawdown $6,206).
- **Insurance, about neutral on profit (MT5):**
  - `InpXLossCap` 20: 2026 avg +$48.6k vs +$46.3k, drawdown $15.4k vs $23.5k; 2025 avg +$52.6k vs +$56.5k; worst trade about -$4.4k.
  - `InpXFriHour` 20: 2026 +$59.0k / +$59.8k; 2025 +$50.3k / +$48.4k. It removes the weekend-gap losses (-$9,014 on 26 Apr).
- **MT5 random-delay noise:** the same setting gave +$36.9k / +$48.0k / +$53.9k on 2026. One run cannot separate changes under about $20-30k
  a year for this strategy; the same-fills comparison does.
- Full report: daily_reports/2026-12/REPORT_2026-12-15_saad_c_news_and_tail_losses.md. Scripts: monitor/saad_view/news_study/.
- Not deployed: SSH to the AWS instance (new IP 16.171.62.12) timed out on port 22 while RDP answered.

### Saad_C_MaxPos3 v1.42 - 2026-12-15 - the news filter's live calendar, hardened

- Live, `NewsLoad()` reads MT5's calendar again every minute while no listed release is loaded (the calendar may not be synced when the
  EA is attached); otherwise hourly as in v1.41.
- Every live load prints `[NEWS] N listed releases loaded; next: <time>` so the Experts log shows the filter is armed.
- Compiled 0 errors on the Blueberry rig. With `InpNewsMode` 0 (the default) trading is identical to v1.39.
- Corrections to v1.41's entry:
  - **Both parts of the pasted time-decay idea fail.** After 45 min, taking entry + $0.10 on the next bounce cost -$118,948 over 4 years in
    the tester (21 losers saved, 604 slow winners cut), negative in both halves for every variant.
  - **The tester-side costs:** the 8-hour news rule cost $9.8k / $20.4k / $14.8k in the tester's 2023 / 2024 / 2025, and the $20 cap was
    $5k-$27k a year worse there.
  - **At the live day-loss threshold** (InpDayLossPct 0.09 on $200k = about 1% of $18k), MT5 gives 2026 +$48.6k and 2025 +$48.6k.
  - The EA has traded on the AWS demo since 2 Nov.
