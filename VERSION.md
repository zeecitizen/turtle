# VERSION.md — every EA and every version, one line each

The quick index. Newest first inside each EA. The full story, receipts and reasons for each version
are in `VERSION_HISTORY.md`; the test results are in `report.md`.

**Rule:** every time an EA version ships, add its row here **and** its entry in `VERSION_HISTORY.md`,
in the same commit.

Status words: **LIVE** = attached on a real or demo account · **READY** = compiled in the terminal,
safe to attach · **BUILT** = exists, not attached · **TEST** = test copy, never attach ·
**REFUSED** = failed testing, do not attach · **RETIRED** = replaced.

---

## Which EA is which (latest version of each)

| EA | File (`mt5/`) | Magic | Latest | Chart | Status |
|---|---|---|---|---|---|
| **Saad 15-min** | `Saad_strategy_15min.mq5` (+ `MlxFeatures.mqh`) | 88302 | **v1.40** (2026-11-03) | XAUUSD M15, 2 lots | **READY**: v1.40 adds the skip log `InpSkipLog` (off; skipped entries followed as virtual trades -> Common\Files Saad15_skips_*.csv, read by Turtle TV's Deploy tab), v1.39 adds the ONNX ML gate `InpMlFilter` / `InpMlThresh` / `InpMlDir` / `InpMlLog` (off; the triple-barrier stacked model of monitor/saad_view/mlx, features `mt5/MlxFeatures.mqh`, exporter `mt5/MlxExport.mq5`), v1.38 adds the microstructure gates `InpMicro*` (off), v1.37 ER sizing `InpErSize*` + entry hours `InpHours` (off), v1.36 the probe entry `InpProbe*` (off).  v1.27 + `InpSkipBothEma` (off) + the v1.29 stand-aside fix + the Exit Lab inputs `InpX*` incl. the v1.31 loss cutters (all off) - defaults trade exactly as v1.27. v1.35 logs every refused order (`[ORDER REJECTED]`, trading unchanged). v1.27 = v1.26 + nose 0.35 - MT5 full year +$250,919 / +$253,195, PF 2.80 / 2.85, DD $28.3k. Folder `v1.27/`. LIVE elsewhere is still v1.17 / v1.23 |
| **UHV Turtle TV / B3 / B4** | `ZeeUHV_TurtleTV.mq5`, `ZeeUHV_B3.mq5`, `ZeeUHV_B4.mq5`, `ZeeUHV_B3_NoPreBreak.mq5` | 88420 / 88421 / 88422 / 88423 | **v1.08** (2026-11-14) | PrimeXBT EURUSDp M1, Strategy Tester (real ticks) | **MT5-TESTED**: B3 and B4 (= B3 + half rule 0.5) as native EAs, in Zee's PXBT terminal. Random delay, target held at the broker (Journal line; the report itself shows the market close, ~63%): B3 8,468 trades 99.29% -$4,577 (second run 99.14% -$7,798); B4 1,420 trades 99.58% +$34. Counts candle volume itself (the broker's tick volume is lower) |
| **UHV entry replay** | `UhvEntryReplay.mq5` | 88430 | v1.04 (2026-11-13) | PrimeXBT EURUSDp M1, Strategy Tester only | **TOOL, never attach**: executes the Turtle TV UHV tester's own entries (CSV in Common\Files) on real ticks - the tester picks the trades, MT5 fills them; target = software close at the touch (EURUSDp's stops level rejects a 0.1-pip broker target), plus a per-position log for the broker-held-target figure. On the 15 >99% saves: no delay = the tester (976 save 99.9%), random delay 65-80% strict (median of 3), broker-held target 98.5-99.7%. v1.03 adds InpEjectPips (close at market N pips against the fill): a 3-pip eject on every trade makes all 15 saves worse; hindsight-ejecting only the losers turns 13 of 15 positive (Saved table line). v1.04 = speed: 26,861 trades in 33 s (was ~93 min) |
| **Saad_C_MaxPos3 (AWS)** | `Saad_C_MaxPos3.mq5` (+ `MlxFeatures.mqh`) | 88302 | **v1.42** (2026-12-15) | PXBT XAUUSDp M15, 2 lots | **LIVE (running v1.39) on the AWS PXBT demo 1365989**: Saad 15-min v1.39 with the 'C MaxPos3' save as defaults ($2 target, stop 95 pips beyond the setup candle, 3 positions). v1.41 adds the news filter `InpNewsMode` (OFF: it loses money in 2023-2025; 2026 only helps), v1.42 hardens its live calendar - see daily_reports/2026-12/REPORT_2026-12-15_saad_c_news_and_tail_losses.md. MT5 PXBT random delay: 2025 avg +$56.5k, 2026 avg +$46.3k at 2 lots; 2 lots from $10k was wiped by Mar 2026 -> size by `InpRiskPct` |
| Saad 15-min v1.33 | `Saad_strategy_15min_v133.mq5` | 88319 | v1.33 (2026-10-21) | XAUUSD M15 | **DEMO first**: Zee's save 2026-10-21 07-53-45 ($25 stop) as defaults - MT5 2026 no delay (r20261021_072342) 94.2% WR, 513 trades, +$60,654, PF 1.42, DD $17,979; avg win $426 vs avg loss -$4,837, break-even WR 91.9% |
| Saad 15-min v1.32 night | `Saad_strategy_15min_v132_night.mq5` | 88318 | v1.32 (2026-10-21) | XAUUSD M15 | **DEMO / overnight test**: v1.31 with Zee's Exit Lab save + $15 stop as defaults - MT5 2026 no delay 90.7% WR, 443 trades, +$50,033, DD $9,350; avg win $431 vs avg loss -$3,010 (break-even WR 87.5%) |
| Saad 15-min chart test | `Saad_strategy_15min_chart_test.mq5` | 88306 | v1.00 (2026-10-19) | XAUUSD M15 | **TEST, never attach**: v1.25 + the indicator's range boxes and "stand aside" ghost - to test Zee's TradingView settings in MT5 |
| Saad 15-min on the chart's candles | `Saad_strategy_15min_tvbars.mq5` (+ `monitor/saad_compare/tv_bars_bridge.py`; built by `monitor/strategy_lab/make_tvbars_ea.py`) | 88309 | v1.00 (2026-10-20) | XAUUSD M15 | **TEST, never attach**: v1.27 on the TradingView chart's own 15-min candles - Aug 3 - Oct 16: all 57 chart trades taken, 52 with the same result; WR Aug 71% / Sep 68% / Oct 83% (chart 75 / 83 / 92) |
| Saad 15-min, save 2026-12-20 01-50-51 | `Saad15_save_2026_12_20_015051.mq5` (+ `MlxFeatures.mqh`, `SaadEMAs`) | 88321 | v1.43 (2026-12-20) | XAUUSD M15, 2 lots | **TEST, for Zee's own Strategy Tester runs**: Saad_strategy_15min v1.43 with that Turtle TV save as defaults (make_ea_from_settings.py; settings/save_2026-12-20_01-50-51_export.json). Compiled 0 / 0 in his Blueberry terminal 27280402. MT5 2026 Jan 1 - Oct 17 random delay: 219 trades, about 38%, +$589,601, PF 3.69, DD $75k |
| Saad 15-min viewer (Turtle TV) | `Saad_strategy_15min_view.mq5` (built by `monitor/saad_view/make_view_ea.py`) | 88316 | v1.43 + export (2026-12-20) | XAUUSD M15, Strategy Tester only | **TOOL, never attach**: Saad_strategy_15min (now v1.43) verbatim + an export of every candle and decision for Turtle TV (127.0.0.1:8773), regenerated by make_view_ea.py - trading identical to the EA (defaults = v1.27: +$242,911 / 198 trades no delay) |
| Saad 15-min v128test | `Saad_strategy_15min_v128test.mq5` | 88308 | 2026-10-19 | XAUUSD M15 | **TEST, never attach**: v1.27 + no setup on the exit candle / minimum distance of the target EMA - neither beats v1.27 |
| Saad 15-min betest | `Saad_strategy_15min_betest.mq5` | 88307 | 2026-10-19 | XAUUSD M15 | **TEST, never attach**: v1.26 + breakeven / partial / fixed-$ target / profit-lock options - all cut profit |
| Saad 15-min + pyramiding | `Saad_strategy_15min_pyramiding_max_3.mq5` | 88330 | v1.01 (2026-10-13) | XAUUSD M15 | READY, demo first (bigger risk) |
| Saad 5-min | `Saad_strategy_5min.mq5` | 88320 | v1.01 (2026-10-13) | XAUUSD M5 | READY, demo first: SELL ONLY, small edge |
| Small-account tiers | `EA_20USD … EA_200USD.mq5` | 88310–88314 | v1.14 base (2026-10-12) | XAUUSD M15 | READY ($80+ only) |
| Saad (M5 original) | `Saad_strategy.mq5` | 88301 | v4.03 (2026-10-11) | XAUUSD M5 | RETIRED by the 15-min |
| VSISA | `VSISA/mt5/VSISA.mq5` (moved 2026-12-12; + 4 `Vsisa*.mqh` model files, still in `mt5/`) | 88201 | **v1.30** (2026-10-14) | XAUUSD M5 | READY: ML filters ON + live status panel |
| **saad_vsisa_hybrid** | `saad_vsisa_hybrid.mq5` (+ `saad_vsisa_hybrid_saad.mqh` + 4 `Vsisa*.mqh`) | 88350 Saad part · 88351 VSISA part | **v1.00** (2026-10-14) | XAUUSD **M5** (Saad part reads M15 itself) | READY, demo first; do not run beside Saad 15-min / VSISA on the same account (it already trades both) |
| **saad_vsisa_diamond_hybrid** | `saad_vsisa_diamond_hybrid.mq5` (+ `svd_saad.mqh`, `svd_diamond.mqh`, 4 `Vsisa*.mqh`) | 88360 Saad · 88361 VSISA · 88362 Diamond | **v1.00** (2026-10-14) | XAUUSD **M5** | READY, demo first: bigger drawdown (15%) than saad_vsisa_hybrid |
| **Trinity_1min** | `Trinity_1min.mq5` (+ `TriSaad.mqh`, `TriVsisa.mqh`, `TriDia.mqh`, 4 `Vsisa*.mqh`) | 88370 Saad · 88371 VSISA · 88372 Diamond | **v1.00** (2026-10-14) | XAUUSD **M1**, 0.01 lots | READY, demo first: ~$15/day at 0.01 lots on $500 |
| **Saad raw** | `Saad_raw.mq5` | 88303 | **v1.00** (2026-10-14) | XAUUSD M15 | RESEARCH, do not attach: the core Saad rules with no filters (Zee) - MT5 full year +$76,834, DD $76,520 vs v1.23 +$211,032 / $13,119 |
| Saad 1-min | `Saad_strategy_1min.mq5` (+ `monitor/saad_compare/tv_bars_bridge.py`) | 88305 | v1.39 (2026-10-18) | XAUUSD **M15** (M1 still works) | MIRROR of the TradingView chart: trades on the chart's own candles (bridge must run) - **83 of 83** chart trades on Blueberry Oct 12-15. Settings still REFUSED on long periods (Axi TK Sep 15 - Oct 15 -$53,632) - demo only |
| **FractalBreakout** | `FractalBreakout.mq5` | 88410 | **v1.00** (2026-10-15) | XAUUSD **M5** | TEST, do not attach: Williams Fractals (25) breakout + trailing stop. Beats a no-rules control at every trail, but most of the profit was Jan–Mar |
| **bread_winner** | `bread_winner.mq5` (+ `bread_saad/vsisa/dia/pb/vsisa2.mqh`, 4 `Vsisa*.mqh`) | 88390–88395 (shots 88393, Diamond 88392) | **v1.03** (2026-10-14) | XAUUSD, any chart | READY, demo first: ONE ~$11.5 shot per Pakistan day; ~92% of weekdays bread (88% random delay), ~1 in 15 red |
| VSISA_Pullbacks | `VSISA/mt5/VSISA_Pullbacks.mq5` (moved 2026-12-12) | 88202 | v1.00 (2026-09-17) | XAUUSD | BUILT |
| ZeeUHV_Diamond | `ZeeUHV_Diamond.mq5` | 88154 | v1.27 (2026-09-29) | XAUUSD M1 | BUILT |
| BasedOnLaws | `BasedOnLaws.mq5` | 88184 | v1.44 (file) / v1.43 ledger (2026-08-28) | XAUUSD M1 | BUILT |
| ZeeUHV (main, old) | `ZeeUHV.mq5` | 88094 | v1.62 (2026-08-23) | XAUUSD M1 | RETIRED |
| ZeeUHV_Loud_Breakout | `ZeeUHV_Loud_Breakout.mq5` | 88104 | v1.2 (2026-08) | XAUUSD M1 | RETIRED |
| ZeeUHV_M3 "Shop B" | `ZeeUHV_M3.mq5` | 88134 | v1.10 (2026-08-20) | XAUUSD M3 | RETIRED |
| TurtleUHV | `TurtleUHV.mq5` | 88601 | v1.00 (2026-10-09) | XAUUSD | REFUSED (not promoted) |
| ZeeBreakout | `ZeeBreakout.mq5` | 88501 | v1.00 (2026-10-09) | XAUUSD | REFUSED (not promoted) |
| **TradeLifecycle** | `TradeLifecycle.mq5` (+ `SaadEMAs.mq5`, embedded) | — | **v1.03** (2026-10-14) | any | READY tool: draws one trade's whole life on the chart + the Saad EMAs (50 red, 9 blue), never trades |
| RiskGuardButtons | `RiskGuardButtons.mq5` | 77001 | v1.14 (2026-10-07) | any | LIVE tool (risk buttons) |
| TickSpeedGauge | `TickSpeedGauge.mq5` | — | v1.53 (2026-10-07) | any | research panel, never trades |
| TurtleTradeLogger | `TurtleTradeLogger.mq5` | — | v1.06 (2026-09-25) | any | LIVE logger |
| ShanoExitManager | `ShanoExitManager.mq5` | 77777 | v2.00 | XAUUSD | Shano's account |
| ShanoTickLogger | `ShanoTickLogger.mq5` | — | v1.10 | XAUUSD | logger |

---

## Saad_strategy_15min (magic 88302, XAUUSD M15)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.43** | 2026-12-20 | The five range-box families Turtle TV's tester had alone: `TvBox_prem_*`, `TvBox_expn_*`, `TvBox_h1_*`, `TvBox_fvg_*`, `TvBox_disp_*` (rbox.py definitions; all ticked by default = trading unchanged). v1.41 / v1.42 are Saad_C_MaxPos3's news filter, not in this file | Compiled 0 / 0 (bb rig, EA + view EA). Save 2026-12-20 01-50-51, XAUUSD_BB M15 Jan 1 - Oct 17 2026: tester 218 trades 39.0% +$702k; MT5 no delay 217 trades +$674k PF 4.40; random delay 219 trades about 38% +$590k PF 3.69, DD $75k (before v1.43 MT5 ignored those boxes: 351 trades, about 34%) |
| v1.40 | 2026-11-03 | Skip log (off by default): `InpSkipLog` - every entry `DSkip()` refuses becomes a virtual trade (same entry / stop / TP, followed on live ticks until TP, stop or 72 h) -> `Common\Files\Saad15_skips_<symbol>_<magic>.csv`; setup-level skips logged as "setup never triggered". For Turtle TV's Deploy tab / Fetch History ("are we skipping genuinely profitable setups?") | Compiled axi4 0 / 0 (EA + view EA). Trading unchanged with the input off. Live receipts: pending (deployed to the PXBT terminal on the AWS VM 2026-11-03) |
| **v1.39** | 2026-11-01 | ML gate (off by default): `InpMlFilter` / `InpMlThresh` 0.75 / `InpMlDir` "MLX" / `InpMlLog` - the triple-barrier stacked classifier (monitor/saad_view/mlx) as ONNX, run at every M15 bar close on the 85 features of the new `mt5/MlxFeatures.mqh`; a BUY needs P(upper barrier) > thresh, a SELL P(lower). New `mt5/MlxExport.mq5` dumps / streams the features + the next 48 bars for the Python side | Compiled axi4 0 / 0 (EA, view EA, exporter). Self-test Sep 2026 with a throw-away model: models load, gate skips, Parity EA vs Python (onnxruntime and sklearn on the exporter's own features, all 1,923 candles): max |P difference| 1.3e-6 (the log prints 6 decimals), no candle off by more than 1e-4; the exporter's c0_* / hour / minute / dow re-derived from its bars file agree to 5e-9. The real model and its MT5 test: pending (Python side) |
| **v1.38** | 2026-10-28 | Microstructure gates (off by default): DTW (`InpMicroDtw`), synthetic VPIN (`InpMicroVpin`), Gaussian HMM on M15 (`InpMicroHmm`), score log (`InpMicroLog`); range-box families `TvBox_*` (Keltner, value area, VWAP, Asian range, Initial Balance; all-ticked defaults) | **MT5 M15 2023-Oct 2026:** 93.8% save +$254,763 / 93.89%; save 15-00-01 WR 96.6 robust +$229,568 / **96.53%**; 15-00-02 +$229,253 / 96.32%. Gates don't help on M15 (VPIN −$9k, HMM −$98k) |
| **v1.37** | 2026-10-28 | ER sizing `InpErSize*` and entry hours `InpHours` (off by default) | MT5 2026: ER sizing +$1,200 / −$12,560 (random) - no real gain |
| **v1.36** | 2026-10-27 | Probe entry (off by default): `InpProbeMode` 1/2, `InpProbeLots`, `InpProbeUsd`, `InpProbeDipUsd` - open a small probe, add the rest of the lots when price confirms (mode 1: moves $X our way; mode 2: dipped $Y then came back). Hedging accounts swap the probe for one full position | MT5 2026 (r20261027_235528) on save 2026-10-25 05-58-25, mode 1 0.01 lot +$0.50: **+$21,471** vs -$4,101 without, worst -$5,293 (unchanged), DD $48.9k. Tester said +$482 vs -$1,749 (same direction, smaller). MT5 trade count includes the probe swaps |
| **v1.35** | 2026-10-22 | A refused order is logged, never silent: `[ORDER REJECTED]` with the retcode, comment and free margin (trading identical to v1.34) | Found by the tester-vs-MT5 audit: from 19 Mar 2026 09:04 the MT5 run (r20261022_091133, 100k deposit, 2 lots) had no free margin, every order failed "not enough money", the EA kept logging setups and took no entries |
| **v1.34** | 2026-10-22 | `InpXEntryWait` (off = v1.31): the next-EMA target waits out the entry minute, as the Turtle TV Tester (Zee: "fix the EA to respond just like the tester") | Zee's M1 Exit-Lab exit, MT5 2026 M1 no delay: off -$97,969 / 2,297 (r20261022_024353), on -$90,593 / 2,773 (r20261022_025401). Same day: Tester fix - a dip entry (mode 1) filled at the minute's extreme instead of the level |
| **v1.31** | 2026-10-21 | Three loss cutters for the Exit Lab, all off (= v1.30): `InpXLossCap` (stop never beyond $X), `InpXLpR`/`InpXLpFrac` (close a share at -R), `InpXDecayBars`/`InpXDecayR` (stop tightens after N candles) | MT5 Blueberry 2026, no delay: off +$242,911 / 198 (= v1.30); cap $10 +$224,981 / 202 (tester +$238,493 / 201); cut 50% at -0.5R +$171,731 / 198 (+$187,352); decay 4 -> BE +$165,873 / 199 (+$178,937); decay 8 -> -0.5R +$242,981 / 198 (+$254,076). On v1.27 none beats off |
| **v1.30** | 2026-10-21 | The Turtle TV Exit Lab as EA inputs (`InpX*`, 27 of them, all off = v1.29): targets in R / ATR / $, the no-EMA-beyond fallback's buffer and closes, close-based exits, partial closes, breakeven, lock ladder, $ / ATR / keep-% / EMA / candle / N-candle / swing trails, time / no-progress / ADX / Friday exits (exit modes 1-2). Fix: a position adopted after a restart in exit mode 1 keeps the mode-1 exit (it was given the v1.23 exits) | MT5 Blueberry 2026, no delay: all off **+$242,911 / 198** = v1.29; fallback 3 closes +$186,409 / 187 (tester +$201,642 / 187); 2R + BE 1R +$74,095 / 174 (+$89,350 / 177); trail 2 ATR from 1R +$148,439 / 204 (+$152,556 / 204); half at 1R + BE +$144,408 (265 deals = 198 trades + 67 partials; +$150,804); 16 candles +$194,401 / 202 (+$205,028 / 202). Defaults unchanged |
| **v1.29** | 2026-10-20 | Fix (found building the Exit Lab): under the v1.23 exits (`InpExitMode` 0) with stand-aside (`InpBandOff` 1), a stand-aside ghost on a LONG with no target only ended at its stop - in a rally it lasted forever and the EA never traded again (seen in the Turtle TV Tester on Blueberry's 4 years: no trade after Oct 13 2023 - MT5's rig only has 2026 ticks; the EA has the same code). `GhostBar` now also ends it on a close below its exit EMA, as the real trade closes. Exit modes 1-2 (the default): no change | MT5 Blueberry Jan 1 - Oct 17, no delay: defaults **+$242,911, PF 2.67, 198 trades, DD $28,320** = v1.27/v1.28 to the dollar. Exit mode 0 + stand-aside: MT5 +$121,836 (PF 1.76) vs Turtle TV +$122,999 (before the fix the tester stalled at +$103,931). Turtle TV 4 years now trades to 2026 |
| **v1.28** | 2026-10-20 | New `InpSkipBothEma` (Zee: "Skip setup if pinbar/maribuzu/setup candle touches both EMAs"): skip a setup whose candle touches BOTH EMAs (touch tolerance included). **Off by default** = v1.27 | MT5 Blueberry Jan 1 - Oct 17, random delay, 2 lots: off **+$241,077, PF 2.68, 198 trades, DD $28,320** (= v1.27) · on **+$92,348, PF 1.97, 138 trades, DD $22,098**, max losing streak 9 -> 4, Jan/Feb/Apr red. Turtle TV predicted the same 198 / 138 trades. **Keep it off** |
| **v1.27** | 2026-10-19 | `InpNoseMax` 0.20 -> **0.35** (Zee's chart change; every other v1.26 setting unchanged) | Pure defaults, full year, random delay, 2 lots: **+$250,919 / +$253,195, PF 2.80 / 2.85, WR 53-54%, 197 trades, DD $28,320**, only June red (-$0.4k / -$0.5k). Nose 0.30-0.45 all +$244-248k (a plateau); ~$24k of the gain is one trade (Mar 31 BUY). Folder `v1.27/` |
| **v1.26** | 2026-10-19 | **Zee's TradingView chart setup becomes the defaults** (Zee: "make our chart setup PF 2.53 be the next version"): EMA 16/32, break 3, ATR stop 1.6x, max risk $20, chop off, ADX >= 30, `InpExitMode` 1 (next EMA beyond the entry), range boxes `InpBandsB` 111110010100001010111 / `InpBandsS` 111111100010001001110 (look 7) with stand aside (`InpBandOff` 1), 2 lots. Range boxes + stand aside from the chart-test copy | Pure defaults, Blueberry XAUUSD_BB M15, Jan 1 - Oct 16, random delay, $100k: **+$213,915, PF 2.54, WR 53.9%, 191 trades, DD $35,172 (13.8%)**, only June red (-$11.0k). v1.23 settings now = InpEmaFast 9 / InpEmaSlow 50 / InpExitMode 0 / all boxes 1 / InpLots 1 etc. |
| **v1.25** | 2026-10-19 | `InpExitMode` (Zee: "ok test it"): 1 = the indicator's TP1 METHOD "Next EMA beyond the entry" (close all on the touch of the nearer EMA beyond the entry), 2 = close after a candle closes back across the slow EMA; no partial / breakeven / trail. **Off by default** | Mode 0 identical to v1.24 (+$127,425.40 / 1,257 deals). Full year, random delay, 1 lot, v1.23 settings: v1.23 exits **+$121,496** PF 1.31 DD 7% · mode 1 +$65,670 PF 1.14 DD 23% · mode 2 +$127,774 PF 1.34 DD 15%, WR 26%, 5 red months. With Zee's chart settings (2 lots): normal TP1 +$78,124 PF 1.14 DD 58% · mode 1 +$158,275 PF 1.28 DD 24%. **Keep mode 0** |
| **v1.24** | 2026-10-19 | For the MT5 optimizer (Zee): the 1-min EA's ATR band (`InpAtrMinUsd` / `InpAtrMaxUsd`), ADX gate (`InpAdxMin` / `InpAdxPeriod`) and `OnTester` score (`InpOptScore` / `InpOptMinTrades`). **All off by default** | Trades identical to v1.23: Blueberry XAUUSD_BB M15, Jan 1 – Oct 16, no delay, 1 lot: +$127,425.40, 1,257 deals, PF 1.33 on both |
| **v1.23** | 2026-10-14 | `InpTouchPips` 0 → **1**: a candle within 1 pip ($0.10) of the EMA counts as touching it (Zee) | Full year **+$211,032** (v1.22 +$202,222), PF 1.63, DD $13,119; Jan–Jun +$3.8k, Jul–Oct +$5.0k; random delay +$210,737 vs +$203,260. Plateau 1–3 pips, 4 flat, 5+ worse |
| **v1.22** | 2026-10-14 | The EMA 9 (thick blue) and EMA 50 (thick red) are drawn on the chart when the EA is attached (embedded `SaadEMAs` indicator, `InpShowEmas`); same timeframe and periods the EA trades on | Display only, skipped in the fast tester: trades identical to v1.21 |
| **v1.21** | 2026-10-14 | More chart text colours (Zee): the EXIT label and the SETUP label text in **black** (`InpExitTextColor`, `InpSetupTextColor`); the TP1 labels ("TP1: touch of the 50 EMA", "TP … (last support)", "TP1 … (next resistance)") in **blue** (`InpTpTextColor`). The setup box/break line keep the side colour; stop lines red, target lines lime | Trades identical: +$202,221.80, 1,169 deals |
| **v1.20** | 2026-10-14 | Stop-loss TEXT in black (Zee): the "SL price" label at entry and the stop-move notes; input `InpSlTextColor` (default clrBlack). The stop lines stay red | Trades identical: +$202,221.80, 1,169 deals |
| **v1.19** | 2026-10-14 | Chart colours by side (Zee: "anything about the LONG trades should be dark green ... anything related to SHORTS should be red"): setup box / break line / SETUP label, entry arrow, "BUY #n @ price" / "SELL #n @ price", TP-reached notes. Inputs `InpLongColor` (clrGreen) / `InpShortColor` (clrRed). Stop lines stay red, target lines lime; exit label keeps profit/loss colour | Trades identical to v1.18: full year +$202,221.80, 1,169 deals |
| **v1.18** | 2026-10-13 | Trade comments name the EA: `Saad15 v1.18 BUY` / `SELL` (Zee). No trading change | +$202,221.80, identical to v1.17 |
| v1.17 | 2026-10-13 | Default lot 0.10 → **1.00** (Zee) | +$202,222 at 1 lot, Jan 6 – Oct 8, real ticks |
| v1.16 | 2026-10-12 | **Zee's rule:** close 50% at TP1 + breakeven on the rest (`InpPartialPct 0.5`, `InpTp1Be`) | +$202,222; win rate per deal 48% → 61%; worst day −$3,806 |
| v1.15 | 2026-10-12 | H1/H4 trend filter switch `InpHtfMin`, **off** | tested: costs most of the profit |
| v1.14 | 2026-10-12 | Min candle 0.55 ATR, marubozu body 0.53, choppy filter 0.11 | +$206,705, PF 1.62, DD 5.5%, 0 losing months |
| v1.12–v1.13 | 2026-10-12 | Real-tick test symbol; v1.11 bug fixed; **SL 35**, hammer 2.5, pin wick 0.45; stop-change back-off, quiet tester logs, test switches (all off) | v1.13 Jul–Oct +$48.2k vs v1.09 +$38.0k |
| v1.10–v1.11 | 2026-10-12 | Trade log (Experts tab + CSV); long TP1 = next resistance (later found to cost −$70k, turned off in v1.12) | |
| v1.09 | 2026-10-12 | Marubozu body 0.70 → 0.50 (Zee) | |
| v1.08 | 2026-10-12 | Directional pin bars, tested, left **off** | |
| v1.07 | 2026-10-12 | $2 trails on both sides (Zee); wider trails tested and rejected | |
| v1.06 | 2026-10-12 | TP1 → $3 trail, TP2 → TP3 ladder, longs and shorts | |
| v1.05 | 2026-10-12 | 30-minute no-new-trades rule removed (Zee: cost about $11k at 1 lot) | |
| v1.04 | 2026-10-12 | Zee's long exit: touch the 50 EMA → trail $3 + TP at the last resistance | |
| v1.02–v1.03 | 2026-10-12 | CTC breakeven at 75% of the TP; day-close rules; clearer labels | |
| v1.01 | 2026-10-12 | Chart labels for the visual tester | |
| v1.00 | 2026-10-11 | The 15-minute variant of Saad_strategy v4.03 | |

## Saad_strategy_15min_chart_test (magic 88306, XAUUSD M15) — TEST

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.00** | 2026-10-19 | Saad_strategy_15min v1.25 + the indicator's TOP / BOTTOM range boxes (`InpRangeLook/S`, `InpBandsB/S`) and `InpBandOff` 1 = "stand aside while it would have run" (a ghost trade with the same stop and exit, no order, no new trade until it ends); close-back exits wait for the candle after the entry candle (as the indicator) | All off = v1.25 (+$127,425.40 / 1,257 deals). Zee's chart settings (EMA 16/32, ATR stop 1.6x, ADX 30, next-EMA exit, boxes + stand aside, 2 lots), full year random delay: **+$228,316, PF 1.92, WR 51%, 247 trades, DD $52,950 (23%)**, Jan -$40.5k; plain v1.23 at 2 lots +$250,315, PF 1.32, DD 11% |

## Saad_strategy_15min_tvbars (magic 88309, XAUUSD M15) — TEST

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.00** | 2026-10-20 | v1.27 on the TradingView chart's own 15-min candles (`InpBarSource` 1, bridge file `tv_bars_XAUUSD_M15.csv`): the chart's candle clock (Monday 01:01), EMAs, ATR, ADX (the indicator's formula) and range boxes; the chart's rules (no setup on a candle that closed with a trade open, stop / risk / target EMA from the chart's entry price, a BUY banks its EMA only above the entry, day-close "in loss" on the chart's entry); `InpTvVerdict` = the chart's candle decides cents disagreements; `InpBlindEntryBar` diagnostic | Blueberry ticks Aug 3 - Oct 16, no delay: **all 57 chart trades taken, 52 same result; WR Aug 71% / Sep 68% / Oct 1-16 83%** (chart 75 / 83 / 92; v1.27 on MT5's candles 48 / 58 / 67). +$125,428, PF 7.03. Blind diagnostic = chart: 75 / 76 / 92%, 55 of 57. The rest = TradingView has no 1-minute data before Oct 12 (entry-candle stops, day-close check) + overnight swap, which the chart doesn't charge |

## Saad_strategy_15min_view (magic 88316, XAUUSD M15) — TOOL for Turtle TV

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.27 + export** | 2026-10-20 | Saad_strategy_15min v1.27 VERBATIM (generated by `monitor/saad_view/make_view_ea.py`) + `InpExport` / `InpExportTag`: every closed candle (OHLC, the EA's EMAs, ADX, ATR) and every decision (setup, skip + reason, entry, exit + reason, stand-aside ghost start / end) to `Common\Files\saadview_<tag>_*.csv` | Trading identical: Blueberry Jan 1 - Oct 17, no delay **+$242,911, PF 2.67, 198 trades, DD $28,320** = v1.27's own run to the dollar. Random delay +$250,031, PF 2.81, 197 trades |

## Saad_strategy_15min_v128test (magic 88308, XAUUSD M15) — TEST

| Version | Date | What changed | Result / note |
|---|---|---|---|
| - | 2026-10-19 | v1.27 + `InpNoEntryExitBar` (no setup on a candle that closed while a trade / ghost was open) + `InpNxMinPips` (the target EMA must be at least N pips beyond the entry) | Full year, random delay, 2 runs: v1.27 +$246,885 / +$239,177; no-exit-candle +$208,888 / +$204,096 (PF 2.70 / 2.64; March $42k lower); 5-pip target +$237,769 / +$238,151. Neither shipped |

## Saad_strategy_15min_betest (magic 88307, XAUUSD M15) — TEST

| Version | Date | What changed | Result / note |
|---|---|---|---|
| - | 2026-10-19 | v1.26 + breakeven at +$X / at a % of the way, partial close at TP1, $ trail, fixed +$X target, profit lock | Partials and %-breakeven ~no change; $8 breakeven PF 2.71 but -$22k; fixed +$X targets / locks all cut profit hard (close at +$8: +$53k). The EMA target stays |

## Saad_strategy_15min_pyramiding_max_3 (magic 88330, XAUUSD M15)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| v1.01 | 2026-10-13 | Built on v1.18; comments name the EA: `Saad15-PYR3 v1.01 BUY` / `SELL`, add-ons `… ADD` (Zee) | +$479,814.52, identical to v1.00 |
| v1.00 | 2026-10-13 | v1.17 + scale-in pyramid: add 0.75× after each 0.25× ATR move, up to 5 positions (about 3.05 lots), no breakeven lock (Zee's pick) | +$479,815 (random delay +$468,075), max DD $41.8k, worst day −$12,338 |

## Saad_strategy_5min (magic 88320, XAUUSD M5)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.01** | 2026-10-13 | Optuna winner (150 MT5 trials): **sell only**, setup ≥ 1.1 ATR, stop 15 pips, risk ≤ $8, $4 trail, TP1 ≥ 30 pips, no setups before hour 8; comments `Saad5 v1.01 SELL` | Jan–Jun +$13,651, Jul–Oct (unseen) +$16,505, PF 1.26; random delay +$32,992. Gold fell in the test year; buys allowed = only +$4,457 |
| v1.00 | 2026-10-13 | v1.17 rescaled for M5 (risk cap $9, stop 20 pips, choppy window 48) | NOT profitable: best Jan–Jun +$16k, Jul–Oct −$28k. Demo only |

## EA_20USD · EA_40USD · EA_80USD · EA_100USD · EA_200USD (magics 88310–88314, XAUUSD M15)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| v1.14 base | 2026-10-12 | Rebuilt on Saad_strategy_15min v1.14 at a fixed 0.01 lot, 1:1000 | $80, $100 and $200 survived all 9 monthly starts; $20 and $40 did not |
| v1.13 base | 2026-10-12 | First small-account tiers (v1.13 at 0.01 lot) | |

## Saad_strategy (magic 88301, XAUUSD M5)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| v4.03 | 2026-10-11 | More than one trade at a time: tested, left **off** | |
| v4.02 | 2026-10-11 | **Shipped to Axi:** the TradingView indicator, ported and tuned (break +2 pips, SL 30, ATR ×2 trail) | |
| v3.20 | 2026-10-11 | Shipped to Axi: 25-pip stop | |
| v2.00 | 2026-10-11 | Built from `RULES_EMA_SAAD.md`, not shipped | |

## Saad_strategy_1min (magic 88305, XAUUSD M1)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| v1.39 | 2026-10-18 | Defenses (off by default): cost gate, hard TP, ADX gate, volatility band, bar-open entry (`InpEntryMode` 3) | Smoke test with all on (M1): PF 0.92, account gone by March; genetic search running |
| v1.38 | 2026-10-18 | `InpExitPreset` = the indicator's EXIT quick pick; the EXIT LAB is its own sorted panel with drawdown | - |
| v1.37 | 2026-10-18 | `InpHtfIdx`, `InpOptScore` 5 = profit factor | - |
| v1.36 | 2026-10-18 | `InpCoolN` / `InpCoolDir` / `InpCoolWinOnly`: the indicator's cool-down after an exit | Zee's 1-min chart: -$1.03M (PF 0.87) vs -$1.20M (PF 0.85) without; 1,226 trades blocked |
| v1.35 | 2026-10-18 | `InpReEntry`: re-enter the setup when price breaks back after an ORIGINAL stop-out (off); indicator has it too | M15: 45 stop-outs, 8-17 re-entries, about break-even (+$109-110k vs +$110.6k off) |
| v1.34 | 2026-10-18 | `InpTpFixUsd`: one fixed $ target for both sides (optimizer) | - |
| v1.33 | 2026-10-18 | `InpAdaptToday`: range boxes re-judged after every trade from today's trades (off by default) | 1-min year still loses (WR ~63%, PF 0.83-0.85) |
| v1.32 | 2026-10-18 | `InpAdaptWeeks` / `InpAdaptDays`: self-tuning range boxes, rebuilt weekly / daily from recent trades (off by default) | 1-min year: every variant still loses (WR ~63%, PF 0.82-0.85); fewer trades = smaller loss only |
| v1.31 | 2026-10-18 | `InpOptScore` 4 = trade win rate always (optimizer). No trading change | 1-min EMA grid: all 35 combos lose with Zee's 1-min settings (WR 67-78%, PF 0.81-0.87) |
| v1.30 | 2026-10-18 | No chart-candle file -> MT5's own candles (Zee's Blueberry test had stopped at OnInit) | Defaults, random delay: +$109,772, WR 83.5%, PF 1.72, DD 7.3% |
| v1.29 | 2026-10-18 | Defaults: ATR stop 2.5x (`InpSlMode` 1) + TP1 10 pips early | M15 random delay: +$106,855, WR 81.9%, PF 1.71, DD 8%, 9/10 months green; Jan-Jun 83.6% / Jul-Oct 80.1% |
| v1.28 | 2026-10-18 | `InpOptScore` 3 = worst month (optimizer). No trading change | - |
| v1.27 | 2026-10-17 | Day-close loss cut judged at the chart candle's open on M5+ (the chart never fires it on 15-min candles; the EA cut 2 October winners at 4:57 PM) | 190 of 192 chart trades the same; October MT5 92.9% / +$34,275 vs chart 93.0% / +$35,507 |
| v1.26 | 2026-10-17 | 15-min mirror: chart candles on any timeframe (`InpTvFile` auto), chart clock for TradingView's Monday 01:01 candles, Zee's 15-min settings as defaults - attach to M15 | 189 of 192 chart trades the same in MT5 (Aug 4 - Oct 16); MT5's own candles with random delay: Jan-Jun +$85,041 WR 74.0%, Jul-Oct +$28,738 WR 73.3% |
| v1.25 | 2026-10-17 | `InpOptScore` 2 = win rate of whole trades (TP1 + rest) for the optimizer. No trading change | Win-rate tuning on M15 reached 83.2% no-delay, but random delay Jul-Oct lost (-$32.7k SL 60, -$25.3k SL 36): avg loss ~4x avg win, break-even ~81% |
| v1.24 | 2026-10-17 | MT5 optimizer support: `OnTester` score (`InpOptScore` net/DD or win rate), the 42 range boxes as bool inputs (`InpBoxInputs`), `InpCsvName` per-trade CSV with `range_pct`. No trading change | All boxes, Jan-Oct: WR 78.3% but avg loss $1,273 vs avg win $311 (-$787k). The 6 boxes positive in both halves: Jan-Jun +$16,895, Jul-Oct -$52,918 in MT5. Range boxes do not carry to unseen months |
| v1.23 | 2026-10-17 | `InpBarSource` 1 with no chart candles for a date (before the chart's 1-min history + warm-up, or after the file ends in the tester) -> MT5's own candles instead of no trades | Zee's 10-month test in his terminal traded only Oct 12-16 (+$33,404, an upward curve) while the page's 10-month view said -$584,047: the EA had no chart candles before Oct 11 and stood still. Now XAUUSD_BB Oct 1-17 = +$8,694 (Oct 1-10 on MT5 candles about -$28k; Oct 11-17 on chart candles +$37,190 as before) |
| v1.22 | 2026-10-17 | A trade the chart's candle stopped out counts as closed DURING that candle (not busy at its close; entries allowed) | Compare page, Blueberry Oct 11-16: **333 same, 4 almost same (feed diff), 0 chart only, 0 MT5 only**. The page tags as "almost same (feed diff)" an MT5-only trade the EA closed because the chart's candle never broke, or one MT5 took after its real broker stop fired on MT5's price while the chart was still in the twin trade |
| v1.21 | 2026-10-17 | `InpTvVerdict` also for TP1: the chart's candle reached a fixed TP1 that MT5's bid missed by cents -> TP1 at the next open, its stop from that candle | 16 Oct: 69 of 69 (was 67). Oct 11-16 per day, chart / MT5 (Blueberry real ticks, delay 0): 11: 4 100% +$1,137 / 4 100% +$856 · 12: 63 92% +$8,057 / 63 92% +$7,890 · 13: 59 76% -$2,244 / 59 73% -$3,042 · 14: 69 86% +$14,662 / 70 83% +$13,221 · 15: 69 83% +$10,030 / 71 80% +$8,815 · 16: 69 83% +$8,501 / 71 82% +$6,151 · total 333 84% +$40,143 / 338 82% +$33,890 (-$19 a trade: real spread and fills) |
| v1.11-v1.20 | 2026-10-17 | Exact chart sync. v1.11 no management in the entry minute · v1.12 a stop moved mid-minute counts from the next minute · v1.13 entry decisions at the chart's price · v1.14 the chart's candle decides breaks / stop hits when the feeds disagree (`InpTvVerdict`) · v1.15 no setup on a candle that closed with a trade open · v1.16 retry "market closed" · v1.17 decisions use the chart's spread (`InpChartSpread` = 0.17; Blueberry's measured mean is $0.169) + a fixed TP1 below the fill still fires · v1.18 undo a pause the chart never had · v1.19 the stop after TP1 from the chart's TP1 candle · v1.20 stop decisions at the chart's entry price (+ fix: two fields were wiped at entry) | Blueberry, Zee's settings (Fib TP1, pause 3, 42 range boxes), Oct 11-15: **264 of 264 chart trades in MT5** (was 174 of 207 / 240 of 264); 3 MT5-only trades = MT5 broke a level the chart's candle did not, closed at the next open (-$458). 16 Oct: 67 of 69 |
| v1.10 | 2026-10-17 | `InpBandPauseBars` = the chart's new "Pause N candles" for an unticked range: after a trade skipped there, no new trade for N candles (an executable stand-aside) | Chart, Oct 11-16, Zee's ranges: stand aside 88% +$45,075 (265 tr) · skip 83% +$29,700 (389) · pause 3: 84% +$39,011 (333) · 5: 83% +$31,003 · 10: 85% +$24,796 · 20: 85% +$17,787 · 30: 85% +$13,592. No fixed pause reproduces stand-aside |
| v1.09 | 2026-10-17 | `InpTpNoFixSkip`: a TP1-method target too close to the entry skips the trade (as the EXIT LAB row) instead of the normal TP1 | - |
| v1.08 | 2026-10-17 | Bug fix (indicator + EA): a TP1 share of 1 now closes the whole trade at TP1 (before, the remainder check refused it and NOTHING closed - the whole position trailed) | Found checking Zee's Fibonacci question: chart Fib 161.8 + share 1 had shown 56%; fixed: 74% (82% with CTC off). EXIT LAB's 94% is the same entries only; the real engine takes 437-455 trades instead of 190 |
| v1.07 | 2026-10-16 | `InpTpMode` = the chart's "TP1 METHOD": 0 normal (BUY other-EMA touch, SELL last swing low) · 1 fixed $ (`InpTpFixUsdB/S`) · 2 Fibonacci extension of the setup candle (`InpTpFibPct`, 161.8) · 3 partial: a share (`InpTpPartPct`) at the fixed $, the rest trails `InpTpPartTrailUsd`. A target not `InpMinTpPips` beyond the entry falls back to the normal TP1 | From the chart's EXIT LAB (Zee). Default 0 = unchanged behaviour. Not yet judged on the 10-month view |
| v1.06 | 2026-10-16 | `InpHtfMin` accepts 5 (the chart's new "Require trend alignment with: Off / 5 min / 15 min / 30 min / 1 hour / 4 hour", mapped with `InpHtfEma`) | Chart's trend table, October 1-min (keep only trades WITH each trend): 5m 136 tr 67% +$8,861 · 15m 145 62% +$4,019 · 30m 153 63% +$7,310 · 1h 168 60% +$6,738 · 4h 160 60% +$4,150 vs every trade 321 64% +$31,901. Hypothesis only - judge on the 10-month view |
| v1.05 | 2026-10-16 | TOP / BOTTOM as 21 tick-boxes a side (`InpBandsB` / `InpBandsS`, one digit each: 0-5% ... 95-100%, over 100%) = the indicator's new range tick-boxes; `InpRangeMin/Max` kept for old .set files | MT5 check (Axi TK Sep 1-3, BUY 65-70% unticked): 7 setups at 66-69% skipped. The chart's "stand aside" mode (no other trade until the skipped one would have closed) is chart-only: MT5 takes the next setup |
| v1.04 | 2026-10-16 | `InpBarSource` 1 (default): every candle, EMA and ATR the strategy judges come from the TradingView chart (Common\Files	v_bars_XAUUSD.csv, written by `tv_bars_bridge.py`; orders still fill on MT5). `InpUsdTrailMode` 1: the $ trail after TP1 per candle; `InpNoEntryExitBar`: no entry in the candle of an exit; band 50.000000000008% = 50%; exit report = the last closing deal | Blueberry, Oct 12-15: **83 of 83 chart trades identical** (side, entry minute; 79 exit the same minute), chart +$34,588 vs MT5 +$32,219 (real spread / slippage, ~$28 a trade). Long-period courts need `InpBarSource=0` (the chart holds ~5 days of 1-min history) |
| v1.03 | 2026-10-16 | Chart alignment: `InpLockMode` 1 = the STOP NEAR PEAK lock set once per closed candle, only when the whole candle stayed past entry + $5.5 (was tick by tick); `InpBandAtLevel` = the entry band judged at the break level + 0.01 like the chart (was the live bid, a few cents further); `InpDumpBars` debug CSV | Blueberry (Zee's terminal vs BLUEBERRY:XAUUSD chart, Oct 12-15): **74 of 83 chart trades identical** (v1.02: 63); every remaining one traced to 1-27 cents of feed on the setup candle. Axi XAUUSD_TK Sep 15 - Oct 15, random delay: **-$53,632** (465 tr, 57%, PF 0.76) vs v1.02 behaviour -$49,751 (PF 0.76). Still REFUSED |
| v1.02 | 2026-10-16 | BUY and SELL entry bands separate (`InpRange*S`) | - |
| v1.01 | 2026-10-16 | A trail level that the next candle already opened through closes at market (the broker refuses that stop; the chart exits at the open) | Axi TK Jul 1 - Oct 8 -$64,692 (PF 0.83; v1.00 -$79,975). Trade-by-trade vs the chart, Oct 12-15: Axi XAUUSD.pro 16 of 21 trades identical (+$12,558, 88%, PF 5.3; chart +$15,447, 78%); PXBT 13 of 24 (the 0.2 x ATR trail flips on 3 cents of feed). Axi XAUUSD.pro by week: Sep 14 -$10,126 · Sep 21 +$2,370 · Sep 28 -$7,355 · Oct 5 -$6,212 · Oct 12 +$9,918 (the tuning week) |
| v1.00 | 2026-10-16 | Saad_strategy_15min v1.23 engine with Zee's TradingView settings of 16 Oct (VANTAGE 1 min: EMA 3/4, SL 43 pips, break 5 pips, max risk $10.5, pivot 8/90, trail ATR 0.2, CTC 60%, partial 95%, lock $2 -> $5.5, 2 lots) + 3 chart-only rules ported: InpTrailGapUsd 0.1, InpCutRunN 6, entry band 25-35% of the last 7 candles | **REFUSED.** Chart (Oct 11-15): 27 trades, 78%, +$15,447, PF 4.8. MT5 real ticks, random delay: PXBT XAUUSDp Oct 1-14 **-$8,888** (55%, PF 0.76); Axi XAUUSD_TK Jul 1 - Oct 8 **-$79,975** (54%, PF 0.79, DD 77%, every month red) |

## FractalBreakout (magic 88410, XAUUSD M5)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.00** | 2026-10-15 | Zee's TradingView "Williams Fractals, Periods 25" on M5. BuyStop at the newest CONFIRMED up-fractal high, SellStop at the newest confirmed down-fractal low (confirmed = 25 bars later, 2h05m); one trade at a time; exit = trailing stop only, no target. `InpEntryMode` 1 = no-rules control | MT5, XAUUSD_TK real ticks, random delay, 0.10 lot, Jan 6–Oct 8: trail $2 **+$2,431** (696 tr, 40.7% WR, DD $659) · $3 **+$2,670** (40.4%, DD $814) · $12 +$7,001 (38.5%, DD $2,242) · fractal-to-fractal trail +$11,162 (30.6%, DD $4,912). Control, same exits: −$3,501 / −$7,316 / +$5,340 / +$2,053. Detector = TradingView 22/22 fractals. $2–3 trail: Apr–Oct ≈ flat |

## bread_winner (magics 88390–88394, XAUUSD, one shot per Pakistan day)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.03** | 2026-10-14 | + NY BURST filler (Zee): 8:00–8:45 AM New York, a 1-minute candle with body ≥ 60% and range ≥ 1.5× ATR(M1) takes the day's shot in its own direction, if nothing fired yet (`InpTrig` 165, `InpNyMode` 2) | Full year: **181 / 196 weekdays ≥ $10 (92.3%)**, 13 red, 1 no shot, +$1,407 (v1.02: 172 / 9 / 14 / +$1,712). Random delay 173 / 196, 15 red. Better bread days in both halves; ~4 more red days and ~$300 less a year |
| **v1.02** | 2026-10-14 | + VSISA_Pullbacks as a late FALLBACK: may take the day's shot only after PKT 22:00 if nothing fired yet (21–23 h plateau) | Full year: **172 / 196 weekdays ≥ $10 (87.8%)**, 9 red, 14 no shot, +$1,712 ($8.74/day); random delay 164 (83.7%), 11 red, +$1,472; Jul–Oct random delay 61/71 (86%) (report §36) |
| **v1.01** | 2026-10-14 | Stop $6 → **$8**, lots 0.11 → **0.12** (win ≈ $11.52, stays ≥ $10 under slippage). $8–10 was a plateau that raised bread days AND money in both halves | Full year: **164 / 196 weekdays ≥ $10 (83.7%)**, 9 red, +$1,615 ($8.24/day); random delay 156 (79.6%), 11 red, +$1,464; Jul–Oct random delay 59/71 (83%). Worst day about −$134 (report §36) |
| **v1.00** | 2026-10-14 | One shot per PKT day: the first VSISA low-volume reaction (looser: campaign ≥ 0.60× max, ≥ 1.0× avg, body ≥ 25%) or Diamond UHV breakout after PKT 17:00; 0.11 lots, TP $1 (≈ $10.56), SL $6, re-anchored to the fill; then waits for tomorrow | Full year, random delay: **151 of 196 weekdays ≥ $10 (77%)**, 15 red, 24 no shot, +$1,219 ($6.22/day), worst day −$69, DD $377. Jul–Oct random delay 57/71 (80%). Not yet "every day" (report §36) |

## Trinity_1min (magics 88370 / 88371 / 88372, XAUUSD M1, 0.01 lots)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.00** | 2026-10-14 | Saad, VSISA and UHV Diamond as three exact engines in one M1-chart EA, each on its own timeframe input (defaults M15 / M5 / M1), all 0.01 lots; Diamond only when the 15-min efficiency ratio ≥ 0.45 (94% WR, report §34) | $500 account: full year **+$2,880 = $15.40/trading day**, DD $98; Jul–Oct **$15.56/day**; random delay $15.23 / $15.99. Every month green. True 1-minute candles for Saad/VSISA failed on unseen data (report §35) |

## saad_vsisa_diamond_hybrid (magics 88360 / 88361 / 88362, XAUUSD M5)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.00** | 2026-10-14 | saad_vsisa_hybrid + the UHV Diamond engine (M1, Axi volume, fires only during a same-direction Saad/VSISA trade). Saad at 2× lots when VSISA SAW a same-direction setup within 240 min (the "$288k" setting, report §32) | Full year **+$263,367** (end balance $288,367 on $25k), DD $13,572 (15%), net÷DD 19.40; Jul–Oct +$86,405 (6.64). Optuna (120 trials, report §33) found nothing better at the same drawdown |

## saad_vsisa_hybrid (magics 88350 Saad part / 88351 VSISA part, XAUUSD M5)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.00** | 2026-10-14 | Saad 15-min v1.18 + VSISA v1.30 in one EA. Both trade on their own; a Saad trade opens at **2× lots** (comment "x2") when VSISA opened a same-direction trade within the last 60 min. Best of ~50 blend variants (report §29–31) | MT5 XAUUSD_TK, random delay: Jul–Oct **+$88,194** (net÷DD 7.26 vs 6.43 for both EAs side by side), full year **+$241,320** (21.45 vs 19.57). Own defaults reproduce the 200 ms test to the cent. Only ~28 boosted trades/yr: judge live |

## VSISA (magic 88201) · VSISA_Pullbacks (magic 88202)

| EA / Version | Date | What changed |
|---|---|---|
| **VSISA v1.30** | 2026-10-14 | Live status panel on the chart (Zee: "we can't leave the user with a blank chart"): state + countdown, the candle just checked (boxed) with BUY/SELL verdict = which stage the setup reached / why it failed, trend + regime, last meta score, open trades with R + exhaustion reading, today's funnel + top rejection reasons. Display only: Jul–Oct identical (+$10,018.82) |
| VSISA v1.29 | 2026-10-14 | v1.28 + meta-label classifier (skip P<0.40) + regime GMM (skip the high-vol cluster) + exhaustion exit (P≥0.75), trained on Jan–Jun. Jul–Oct unseen: **+$10,019 vs +$7,379**, PF 3.37 vs 1.77, DD $981 vs $1,987; random delay +$10,221 |
| VSISA v1.28 | 2026-10-10 | The looser fade ships: 288 trades instead of 163 |
| VSISA v1.27 | 2026-10-09 | Other markets, lot-step fix, the more-trades test |
| VSISA v1.26 | 2026-10-09 | Equity-proportional compounding |
| VSISA v1.25 | 2026-10-09 | Optional risk sizing + the Axi receipt |
| VSISA v1.24 | 2026-09-17 | The loud gate was too strict (loosened) |
| VSISA v1.21–v1.23 | 2026-09-17 | Shipped: LAW 14, the fade |
| VSISA v1.20 | 2026-09-17 | Shipped: the night's four answers |
| VSISA v1.19 | 2026-09-16 | Shipped: camel humps on M30 |
| VSISA v1.18 | 2026-09-16 | The camel humps: Zee's own trend reading |
| VSISA v1.17 | 2026-09-16 | Shipped: the ratchet on at 2.0R, 0.28 lots |
| VSISA v1.16 | 2026-09-16 | The ratchet (Zee's ladder) |
| VSISA v1.15 | 2026-09-16 | Shipped: 0.15 lots |
| VSISA v1.14 | 2026-09-16 | Shipped: the fake break on |
| VSISA v1.13 | 2026-09-16 | Shipped: `InpMaxOpen` 10 → 2 |
| VSISA v1.12 | 2026-09-16 | Can the drawdown at 0.20 lots be cut? No |
| VSISA v1.11 | 2026-09-16 | Sizing by reaction spread |
| VSISA v1.10 | 2026-09-16 | Gapped campaign, wide reaction, entering on the test |
| VSISA v1.08–v1.09 | 2026-09-16 | LAW 10, the retracement re-entry |
| VSISA v1.07 | 2026-09-15 | No-supply test as an addition, not a gate |
| VSISA v1.06 | 2026-09-15 | Diagrams 10–12: the no-supply test |
| VSISA v1.05 | 2026-09-15 | Shipped: target runs to 1:5 |
| VSISA v1.04 | 2026-09-15 | Diagram 9: effort per unit of result |
| VSISA v1.03 | 2026-09-15 | Diagrams 3–8 encoded and measured |
| VSISA v1.02 | 2026-09-15 | Target decoupled from the stop |
| VSISA v1.01 | 2026-09-15 | Reaction-volume floor, built and left off |
| VSISA v1.00 | 2026-09-09 | New EA: Sajid Ahmed's volume method |
| VSISA_Pullbacks v1.00 | 2026-09-17 | Second EA, built for frequency |

## ZeeUHV_TurtleTV (magic 88420, PrimeXBT EURUSDp M1)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| v1.00 | 2026-11-05 | New: the Turtle TV UHV engine as an EA (Diamond detection + Pine camel + LAWS momentum/quieter breakout, instant / candle-close entry, stop modes, R or fixed TP, BE, trail, time exits, range boxes + ghosts) | BUILT, not tested |
| v1.01 | 2026-11-05 | Defaults = Zee's save 2026-11-05 05-45-38 (97.7% tester) | Zee's MT5 1 Jan-15 Jul: 5,172 trades, 66.0% WR, -$25,018 (net matched the tester, the WR did not - the 0.1-pip target slips) |
| v1.02 | 2026-11-05 | Defaults = save 2026-11-05 04-18-08 (95.1% tester): stop mode 2 + 20 pips, fixed TP 0.6 pip | Zee tests it |
| **v1.03** | 2026-11-09 | Loss filters from the TWICE AN HOUR save (InpUhvNoClose, MaxTrigSpread, MinTicks, SpikeAtr/SpikeBars, MaxFlips60/FlipsBars, MinSpanAtr/MinSpanBars, WickFake/WickBars, Wall/WallTouches/WallBars/WallFig) + InpMaxPos (rounds open at once) + InpSrvUtcOff; rounds as an array; a rejected close keeps the round on (Friday "market closed" orphaned 6 positions to the end of the first run); orphan sweeper; defaults = that save | **MT5 (rig pxbt, EURUSDp real ticks, 6 Mar-5 Nov 2026, random delay, 1 lot): 11,244 trades, -$21,556, PF 0.56, DD $22k; 179 full stops = 1.6% (tester 179 = 1.54%); 13.0% $0 exits + 16.7% small losses -> WR 81.5% ($0 as win) / 68.5% strict vs tester 98.46%. Report monitor/TurtleTVUHV/runs/ZeeUHV_TurtleTV_TWICE_AN_HOUR_mt5.htm** |
| **v1.08** | 2026-11-14 | `InpDetDojiUhv`: a doji (close = open) inside the retracement can be the UHV; on in `ZeeUHV_B3_Pure`, off elsewhere | **B3 PURE: MT5 843 trades, 4 not won = 99.53%, -$120; tester average 99.56%** |
| **v1.07** | 2026-11-14 | `InpDetRetStart` (retracement from its first counter-coloured candle); new copy `ZeeUHV_B3_Pure` (magic 88428) = B3 with the LAWS.md candle-close entry on the UHV of the whole retracement | **MT5 random delay, target held at the broker: 803 trades (the tester's 803 ticks), 4 not won = 99.50%, -$180; tester average 99.42%** |
| **v1.06** | 2026-11-14 | `InpUhvCamExit` (off): close at market when the camel hump line turns against the round (1) / is no longer with it (2); same setting in uhv_engine | **Measured, worse: B4 99.65% +$278 -> 91.02% -$1,614 (tester average); MT5 91.90% -$1,356** |
| **v1.05** | 2026-11-14 | Breakout tick compared with the level in whole points; a setup arriving while InpMaxPos rounds are open is skipped for good. With uhv_engine InpUhvExec 1 (the Turtle TV UHV tester executing as MT5 does with random delay, target held at the broker) | **`py monitor/TurtleTVUHV/mt5_parity.py`: 16 MT5 runs, 52,782 trades - same tick and side 99.8% without a position limit, no outcome the engine calls impossible, MT5's trades not won within 2 run-to-run spreads of the engine's average on all 15 settings** |
| **v1.04** | 2026-11-14 | B3 / B4 as native EAs (copies `ZeeUHV_B3`, `ZeeUHV_B4`): InpUhvLateUtcFrom, FriCutAllNY, MaxFromSwing, MaxEntryPos (half rule); stop on the order at the engine's price; touch counting as UhvEntryReplay v1.06 + "TARGET HELD AT THE BROKER" Journal line and OnTester; candle volume counted from every tick (broker tick volume was 20% lower -> 11% other setups); defaults = B3 | **MT5 random delay, target held at the broker: B3 8,468 / 99.29% / 60 stops / -$4,577 (run 2: 8,471 / 99.14% / 73 / -$7,798); B4 1,420 / 99.58% / 6 stops / +$34. Candle-close copies 88425-88427: `ZeeUHV_B4_CandleClose` 157 / 98.09% / -$577; `ZeeUHV_B3_CandleClose_NoSpread` 2,145 / 98.41% / -$6,396; `ZeeUHV_B4_CandleClose_NoSpread` 380 / 98.68% / -$863. `ZeeUHV_B3_CandleClose` (magic 88424, B3 entering when a momentum, quieter-than-UHV candle closes beyond the level): 920 / 99.35% / 6 stops / -$544. `ZeeUHV_B3_NoPreBreak` (magic 88423, B3 with InpUhvPreBreak 0): 3,315 / 99.06% / 31 stops / -$4,044 and 3,312 / 99.15% / 28 / -$3,359. Entries = the engine's at the millisecond (8,406-8,409 of 8,416)** |

## ZeeUHV_Diamond (magic 88154, XAUUSD M1)

| Version | Date | What changed |
|---|---|---|
| v1.27 | 2026-09-29 | Shipped: Zee's camel hump, read strictly |
| v1.19–v1.23 | 2026-09-29 | The detection audit |
| v1.17 | 2026-09-09 | Hump budget 3 → 2 |
| v1.16 | 2026-09-09 | The hump budget |
| v1.15 | 2026-09-06 | His eye or no trade |
| v1.14 | 2026-09-01 | His line 42, obeyed |
| v1.12 | 2026-09-01 | The sweep required |
| v1.10 | 2026-08-20 | Built: the untouched streak-era ancestor (commit 718b68a) |
| — | 2026-09-07 | LAW 45 as a gate: tested, not shipped |

## BasedOnLaws (magic 88184, XAUUSD M1)

| Version | Date | What changed |
|---|---|---|
| v1.43 (file says v1.44) | 2026-08-28 | His page restored, on receipts |
| v1.35 | 2026-08-23/24 | Built from Zee's own eye on his marked setups; not attached |
| v1.00 | 2026-08-23 | LAWS.md mechanized whole, every provision a hard gate |

## ZeeUHV (main, magic 88094, XAUUSD M1) and its siblings

| EA / Version | Date | What changed |
|---|---|---|
| ZeeUHV v1.62 | 2026-08 | Latest in the file |
| ZeeUHV v1.61 | 2026-08-23 | The teacher's exits on our entry (all off) |
| ZeeUHV v1.60 | 2026-08-22 | LAW 13, the momentum breakout (off) |
| ZeeUHV v1.58–v1.59 | 2026-08-20/21 | The volume source (`InpVolSource`, OANDA volume) |
| ZeeUHV v1.56–v1.57 | 2026-08-20 | Sticky trend (refused) |
| ZeeUHV v1.53–v1.55 | 2026-08-20 | Pulse-switched target; conviction geometry (refused) |
| **ZeeUHV v1.52** | 2026-08-20 | **Live:** the hour dimmer (hours 02/03/09/10 quarter-sized) |
| ZeeUHV v1.50–v1.51 | 2026-08-20 | Wick-diamond switch; hour dimmer (off) |
| **ZeeUHV v1.49** | 2026-08-19 | **Live:** the diamond season machine |
| ZeeUHV v1.46–v1.48 | 2026-08-19 | Diamond mode, crash-control organs (failed), fast-red dial |
| **ZeeUHV v1.45** | 2026-08-19 | **Live:** the self-aware switch (pulse of the last 20 tickets) |
| ZeeUHV v1.35–v1.44 | 2026-08-18/19 | Census, probe, HTF gate, LAW 11/12, exhaustion tags, Feb-11 exit lab |
| **ZeeUHV v1.34** | 2026-08-18 | **Live:** rank 6 UHV candidates |
| **ZeeUHV v1.30** | 2026-08-18 | **Live:** hold 5 → 3 min |
| **ZeeUHV v1.29** | 2026-08-17 | **Live:** LAW 10c, loud breakout opens ¼ tickets |
| **ZeeUHV v1.26** | 2026-08-17 | **Live:** LAW 9, impulse origin |
| ZeeUHV ≤ v1.23 | 2026-08-10..16 | Diamond era (see `05_AUGUST_DIAMONDS_FINDINGS.md`) |
| ZeeUHV_Loud_Breakout v1.2 | 2026-08 | Counter-experiment: fires on loud breakouts |
| ZeeUHV_M3 v1.10 | 2026-08-20 | The pulse ported to M3 |
| ZeeFade v1.00 (88164) | 2026-08 | Refused |
| ZeeScalp v1.00 (88174) | 2026-08-23 | Refused as standalone |
| ZeeUHV_Bull v1.00 (88144) | 2026-08 | Refused |
| ZeeSimple v1.20 (88111) · ZeeUHV_R1 v1.00 (88121) | 2026-08-18 | Retired |

## Tools and other EAs

| EA / Version | Date | What changed |
|---|---|---|
| TradeLifecycle v1.03 | 2026-10-14 | The two EMAs Saad trades on, drawn thick on the chart (Zee: "the 50 EMA (thick line red) and 9 EMA (thick line blue)"): EMA 50 red / EMA 9 blue, width 3, computed on M15 by default (`InpEmaTF`) so they're right on any chart timeframe; a small indicator `SaadEMAs` embedded as a resource, so nothing extra to install. Checked: 1,902 M5 bars equal the M15 iMA values, 0 mismatches |
| TradeLifecycle v1.02 | 2026-10-14 | Saad EA trades (magic 88302/88330/88320): the EA's own expected TP1, recomputed with its rules (SELL: last support; BUY: the exit EMA drawn bar by bar, or "no TP1, 2×ATR trail"), the 75% breakeven line, and what happens at TP1, on the chart and in the panel. Not yet cross-checked against the EAs' logged TP1 values |
| TradeLifecycle v1.01 | 2026-10-14 | Labels placed in free screen space: measured with TextGetSize, kept above/below the candles under them and off each other and the panel, with dotted leader lines; re-laid out on scroll/zoom; room on the right for open trades; panel sized to its text (Zee: "clear labels … not overlapping") |
| TradeLifecycle v1.00 | 2026-10-13 | Trade analyzer (Zee: "a lifecycle diagram EA"): picks the open or last closed trade (or a ticket), draws entries/add-ons, the SL/TP path, labelled stop moves (breakeven / trail / widened), partial closes, exit + who/why, best/worst price, and a timeline panel. Records every SL/TP change of every open position to `Common\Files\TradeLifecycle\<login>.csv` (MT5 keeps no SL/TP history). Self-test in the tester passed |
| TurtleUHV v1.00 (88601) · ZeeBreakout v1.00 (88501) | 2026-10-09 | MT5 port of the TradingView indicator + live bridge: not promoted |
| RandomTouch v1.00 (77101) · SignalReplay v1.00 (77201) | 2026-10-09 | Test EAs (random baseline, indicator replay), rig only |
| RiskGuardButtons v1.00 → v1.14 (77001) | 2026-10-03..07 | Risk buttons, the live one |
| TickSpeedGauge v1.00 → v1.53 | 2026-10-03..07 | Order-flow research panel, never trades |
| TurtleTradeLogger v1.05–v1.06 | 2026-09-25 | The ledger fixed (backfill was appending nothing) |

## Test copies (never attach)

Built to measure ideas; each one reproduces the parent EA exactly when its new switches are off.

| File | Date | Tests |
|---|---|---|
| `Saad_mini`, `Saad_guard`, `Saad_fvg` | 2026-10-12 | M5/M1 variants; min R:R, failure / structure exits; FVG safe zone (report §2, §9) |
| `Saad_cut` | 2026-10-13 | Loss-cutting list: hard $ cut, EMA exit, weekend flat (report §12) |
| `Saad_meta` | 2026-10-13 | Meta-labeling, classifier + regression (report §13–14) |
| `Saad_regime` | 2026-10-13 | GMM market regimes (report §15) |
| `Saad_v118test` | 2026-10-13 | "v1.18" daily loss limit + Friday close, test only (report §16) |
| `Saad_exhaust` | 2026-10-13 | In-trade exhaustion exit (report §17) |
| `Saad_drl` | 2026-10-13 | PPO position sizing (report §19) |
| `Saad_mature` | 2026-10-13 | Mature-runner H1/H4 exit (report §20) |
| `Saad_pyramid` | 2026-10-13 | Pyramiding: spacing, tiers, sizing, locks (report §21–23) |

## Saad_C_MaxPos3 (magic 88302, PXBT XAUUSDp M15) - the AWS EA

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.42** | 2026-12-15 | Live calendar: read again every minute while no listed release is loaded; each load logs the next release | Compiled 0 errors (Blueberry rig). Trading identical to v1.39 with InpNewsMode 0 |
| v1.41 | 2026-12-15 | News filter (off by default): `InpNewsMode` (1 no new setups / entries `InpNewsBefore`..`InpNewsAfter` min around a listed release, 2 also close open trades `InpNewsCloseMins` before), `InpNewsEvents` (default FOMC decision + press conference, CPI, NFP), `InpNewsFile` (tester: Common Files news_calendar.csv from `mt5/NewsCalendarExport.mq5`), `InpNewsSrvOffH`. Live: MT5's calendar, hourly. Defaults trade exactly as v1.39 | Built for the -$5,206 losses of 9 / 10 Dec: neither was hit by the release (stopped 4 h before FOMC / 10 min before CPI). Same-fills effect of FOMC/CPI/NFP 60/30: MT5 2025 -$2.5k / -$2.0k, 2026 +$1.6k / +$5.7k / +$1.0k; tester 2023-26 negative every year. Compiled 0 errors on the PXBT rig. Not deployed (AWS SSH port 22 closed) |
| v1.39 | 2026-11-02 | Saad_strategy_15min v1.39 with C_maxpos3_export.json as defaults (written by Claude from the saved setting) | Trading on the AWS demo since 2 Nov (deposit 12 Oct); $10,000 -> $18,160 by 14 Dec; losses 19 Nov -$5,378, 9 Dec -$5,206, 10 Dec -$5,206 |

## Saad_raw (magic 88303, XAUUSD M15)

| Version | Date | What changed | Result / note |
|---|---|---|---|
| **v1.00** | 2026-10-14 | New, written from scratch (Zee: "remove all bells n whistles like filters etc. and just keep the core raw strategy of SAAD with trailing SL / TP"): pin / marubozu on the 9 EMA, 1-candle break by 2 pips, SL 35 pips, TP1 = 50 EMA touch (long) / last support (short), then $2 trail; no-TP1 longs trail 2xATR. No chop, size, risk cap, CTC, partial, day close, gap, hammers | Full year **+$76,834**, PF 1.07, DD **$76,520**, worst day -$14,062 (v1.23: +$211,032 / 1.63 / $13,119 / -$3,806) |
