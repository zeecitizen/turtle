//+------------------------------------------------------------------+
//| Saad_strategy_15min.mq5  v1.00 (15-MINUTE variant of Saad v4.03)|
//| Built from mt5/RULES_EMA_SAAD.md. EMA 9 + EMA 50.                |
//|                                                                  |
//| v4.00 (2026-10-12) ports the TradingView indicator               |
//| pine/saad_strategy.pine (v4 engine) so the EA trades what the    |
//| chart shows:                                                     |
//|  * setup candles: pin bar (any direction - the EMA decides),     |
//|    marubozu, hammer / shooting star                              |
//|  * LONG: rule (on the 9 EMA, exit at the 50 EMA) and/or inverse  |
//|    (on the 50 EMA, exit at the 9 EMA); exit when a candle CLOSES |
//|    at the exit EMA (or touches it)                               |
//|  * SHORT: on the 50 / 9 / either EMA; TP = last support at least |
//|    InpMinTpPips below the entry                                  |
//|  * break of the high / low within InpBreakBars candles           |
//|  * SL InpSlPips beyond the candle; skip if risk > InpMaxRiskUsd  |
//|  * "let winners run": when the TP is reached the stop is locked  |
//|    InpLockPips short of it and a trailing stop takes over        |
//|  * a waiting setup is cancelled across the daily close / weekend |
//|  * longs whose exit EMA is below / too close to the entry have   |
//|    no TP: trailing stop from the entry (or exit on a close below)|
//| Tuning switches (all off at the chart's settings): more than one |
//| position, newer setup replaces the waiting one, daily stop /     |
//| target, per-candle-type and per-line switches, trend / slope /   |
//| EMA-gap / price-side filters, spread filter, max TP distance.    |
//|                                                                  |
//| M15 VARIANT (2026-10-11): the same engine as Saad_strategy v4.03 |
//| with five defaults rescaled for 15-minute candles - see          |
//| VERSION_HISTORY "Saad_strategy_15min v1.00". Attach on M15 only.   |
//| v4.02 defaults = the MT5 court winner (2026-10-11/12, Axi real    |
//| ticks Jan 1-Oct 8, 3 random-delay runs each): break +2 pips, SL  |
//| 30, ATR x2.0 trail after the TP, lock exactly at the TP, no new  |
//| trades after +$150 in a day. The rest = Zee's chart settings.    |
//| 1 gold pip = 10 points ($0.10). Hours are broker server hours.   |
//+------------------------------------------------------------------+
#property copyright "turtle"
#property version   "1.43"
#property strict

#include <Trade/Trade.mqh>
#resource "\\Indicators\\SaadEMAs.ex5"   // v1.22: EMA 9 (blue) + EMA 50 (red) drawn thick, embedded: no separate install
#include "MlxFeatures.mqh"                // v1.39: the ML gate's per-bar features (monitor/saad_view/mlx/FEATURE_SPEC.md) - keep the .mqh beside the EA
// v1.43 (2026-12-20, Zee: "yes Add the five missing families to the MT5 EA.."): the five range-box families Turtle TV's tester had
//        alone - TvBox_prem_* (premium / discount of the last 50 candles), TvBox_expn_* (last 10 candles' range / the 10 before),
//        TvBox_h1_* (developing H1 candle), TvBox_fvg_* (newest fair value gap of the last 20 candles), TvBox_disp_* ((fast EMA - slow EMA) / ATR).
//        Same definitions as monitor/saad_view/rbox.py; all ticked by default = trading unchanged. (v1.41 / v1.42 = Saad_C_MaxPos3's news filter.)
// v1.40 (2026-11-03, Zee: "pull the logs of history of trades taken on this EA on MT5 and bring the history including any skipped setups (and
//        write if they would've been beneficial)"): InpSkipLog (off) follows every skipped entry as a virtual trade with the same entry, stop and TP
//        until TP / stop / 72 h and writes Common\Files\Saad15_skips_<symbol>_<magic>.csv; Turtle TV's Deploy tab reads it ("Fetch History").
// v1.39 (2026-11-01, Zee: the triple-barrier ML blueprint for the Turtle TV "Machine Learning" tab): InpMlFilter - an ONNX gate on the
//        entries: the stacked classifier trained by monitor/saad_view/mlx (LightGBM + CatBoost -> LogisticRegression, triple-barrier labels,
//        purged CV, SHAP-pruned features) runs at every M15 bar close on the features of mt5/MlxFeatures.mqh; a BUY needs P(upper barrier)
//        > InpMlThresh, a SELL P(lower barrier) > InpMlThresh. InpMlDir = the model folder, InpMlLog = a probability row per bar for the
//        parity check. OFF by default: trading identical to v1.38. Every Python number is a hypothesis - only MT5's tester promotes.
// v1.34 (2026-10-22, Zee: "fix the EA to respond just like the tester"): InpXEntryWait - the next-EMA target (exit modes 1-2) also waits out
//        the entry minute, as the Turtle TV Tester does (only the broker stop / TP act in that minute). Off by default (= v1.31). Matters on M1.
// v1.31 (2026-10-21, Zee: "i want you to add a mode which helps reduce loss ... make it the most intelligent loss cutter possible"): three
//        loss cutters for the Exit Lab, all off by default (= v1.30): InpXLossCap - the stop never further than $X from the entry (the tighter
//        of the setup's stop and this, before the stand-aside ghost and the sizing); InpXLpR / InpXLpFrac - close a share when the trade is
//        InpXLpR R in loss (only where that level comes before the stop); InpXDecayBars / InpXDecayR - after N candles the stop tightens to
//        the entry + InpXDecayR R (negative = still in loss; out at once if the price is already beyond it). Exit modes 1-2, like every InpX.
// v1.30 (2026-10-21, Zee: "we don't need to treat Exit lab's exits differently -> they can be saved and applied like normal settings"): the Turtle TV
//        Exit Lab as EA inputs (InpX*, all off = v1.29): targets in R / ATR / $, the fallback's buffer and closes, close-based exits, partials,
//        breakeven, lock ladder, trails, time / no-progress / ADX / Friday exits - for exit modes 1-2. Also: a position adopted after a restart in
//        exit mode 1 keeps the mode-1 exit (it was given the v1.23 exits).
// v1.29 (2026-10-20, found building the Exit Lab): a stand-aside ghost under the v1.23 exits (InpExitMode 0) on a LONG with no
//        target only ended at its stop - in a rally it lasted forever and the EA never traded again (seen in the Turtle TV Tester on
//        Blueberry's 4 years: no trade after Oct 13 2023; MT5's rig only has 2026 ticks, the EA has the same code). GhostBar now also ends
//        it on a close below its exit EMA, as the real trade closes. Exit modes 1-2 (the default): no change.
// v1.28 (Zee 2026-10-20: "Skip setup if pinbar/maribuzu/setup candle touches both EMAs"): new InpSkipBothEma, OFF by default -
//        with it off, trading is identical to v1.27.
// v1.27 (Zee 2026-10-19: "keep nose 0.35"): InpNoseMax 0.20 -> 0.35 - every other v1.26 setting unchanged. MT5 full year: nose 0.30-0.45
//       all +$244-248k, PF 2.74-2.79, DD $28.3k (v1.26 +$211k, PF 2.52, DD $35k); about $24k of the gain is one trade (Mar 31 BUY)
// v1.26 (Zee 2026-10-19: "make our chart setup PF 2.53 be the next version of saad_ea_15min"): the chart setup as DEFAULTS -
// EMA 16/32, break 3, ATR stop 1.6x, ADX 30, no chop / max risk, next-EMA exit, range boxes + stand aside, 2 lots.
// Built from the TEST copy (Zee 2026-10-19: "take the current settings from tradingview and test them in MT5 on saad_ea_15min (just test, if
// implementation needed make a test copy)"): Saad_strategy_15min v1.25 + the indicator's TOP / BOTTOM range boxes and its "Stand aside
// while it would have run" (a ghost trade: same stop and exit, no order, no new trade until it ends). TEST - never attach to an account.
// v1.25 (Zee 2026-10-19: "ok test it"): InpExitMode - the indicator's two chart-only TP1 METHODs as EA exits (OFF by default, = v1.24)
// v1.24 (Zee 2026-10-19: "run the optimizer for 15 min to saad_strategy_15min on all settings that u think made the most effect"):
//       the 1-min EA's ATR band + ADX gate and its OnTester optimizer score - ALL OFF by default, trading identical to v1.23
// v1.23 (Zee): EMA touch tolerance 1 pip ($0.10) - a candle within 10 cents of the EMA counts as on it (MT5: +$8.8k full year, both halves, random delay +$7.5k)
// v1.22 (Zee): the two EMAs it trades on are drawn on the chart when attached - EMA 9 thick blue, EMA 50 thick red (InpShowEmas)
// v1.21 (Zee): EXIT label and SETUP label text in black; the TP1 labels in blue (InpExitTextColor / InpSetupTextColor / InpTpTextColor)
// v1.20 (Zee): stop-loss text in black (InpSlTextColor); the stop LINES stay red
// v1.19 (Zee): chart text colour by side - everything about a LONG in dark green, about a SHORT in red
// v1.18 (Zee): every trade's comment names the EA + version, so the account history shows where it came from
// VIEWER copy (Zee 2026-10-20: "a tradingview's copy web app which can show the entire year's candles and my MT5 EA's code applied to the
//   candles"): Saad_strategy_15min VERBATIM + an export of every candle and decision for the web chart (monitor/saad_view). Built by
//   monitor/saad_view/make_view_ea.py - do not edit by hand. TEST - run it in the Strategy Tester, never attach to an account.
#define EA_COMMENT "Saad15 view v1.34"

//--- the two lines
input int    InpEmaFast     = 16;      // InpEmaFast
input int    InpEmaSlow     = 32;     // InpEmaSlow
input bool   InpShowEmas    = true;   // InpShowEmas — draw the two EMAs on the chart: EMA 9 thick blue, EMA 50 thick red

//--- ① setup candle
input double InpWickMin     = 0.45;   // InpWickMin — pin: long wick >= this x range [v1.13: 0.35->0.45]
input double InpBodyMax     = 0.6;   // InpBodyMax — pin: body <= this x range
input double InpNoseMax     = 0.35;   // InpNoseMax — pin: short wick <= this x range [v1.27: 0.20 -> 0.35]
input bool   InpPinDir      = false;  // InpPinDir — pin must point the trade way (false = any pin, the EMA decides)
input bool   InpPinColor    = false;  // InpPinColor — pin body must close the trade way too: LONG green, SHORT red (with InpPinDir)
input bool   InpUsePin      = true;   // InpUsePin — accept pin bars
input bool   InpMarubozu    = true;   // InpMarubozu — accept a marubozu
input double InpMaruBody    = 0.53;   // InpMaruBody — marubozu: body >= this x range [v1.09: 0.70->0.50, Zee; 0.35-0.55 plateau] [v1.14: 0.50->0.53]
input bool   InpHammer      = true;   // InpHammer — accept hammers (LONG)
input bool   InpStar        = true;   // InpStar — accept shooting stars (SHORT)
input double InpHamRatio    = 2.5;    // InpHamRatio — hammer: long wick >= this x body [v1.13: 3->2.5]
input double InpHamNose     = 0.5;   // InpHamNose — hammer: opposite wick <= this x range
input double InpMinRangeAtr = 0.55;   // InpMinRangeAtr — candle range >= this x ATR(14) (0 = off) [v1.14: 0.50->0.55]

//--- ① on the EMA
input int    InpLongRule    = 2;      // InpLongRule — 0 on 9 EMA exit 50 (rules) · 1 on 50 exit 9 (inverse) · 2 both
input int    InpShortLine   = 1;      // InpShortLine — 0 the 50 EMA (rules) · 1 the 9 EMA · 2 either [M15: 2->1, SHORT setups on the 9 EMA]
input int    InpTouchMode   = 0;      // InpTouchMode — 0 candle touches the EMA · 1 wick touches, body on the trade side
input double InpTouchPips   = 1;      // InpTouchPips — touch tolerance [v1.23: 0->1; 1-3 pips plateau, 4+ worse]
input bool   InpLongExitAbove = false;// InpLongExitAbove — LONG only when its exit EMA is above the candle
input bool   InpSkipBothEma = false;  // InpSkipBothEma — skip the setup when its candle touches BOTH EMAs (touch tolerance included) [v1.28, Zee]

//--- ② break · ③ entry
input int    InpBreakBars   = 1;      // InpBreakBars — the high/low must break within this many candles [M15: 2->1, one 15-min candle = three 5-min ones]
input double InpBreakPips   = 3;      // InpBreakPips — break must clear the high/low by this many pips [v4.02: 0->2, MT5 court]
input bool   InpTrigBid     = true;   // InpTrigBid — LONG break judged on the BID like the chart (false = the ASK, a real buy stop)

//--- ④ stop · ⑤ target
input double InpSlPips      = 31;     // InpSlPips — stop beyond the candle [v4.02: 34->30] [v1.13: 30->35, real-tick court + Jul-Oct holdout]
input double InpMaxRiskUsd  = 20;    // InpMaxRiskUsd — skip if the stop is more than this $ of price away (0 = off) [M15: 9->15; 14-18 plateau, 9 skips 2/3 of M15 setups]
input int    InpLongExit    = 1;      // InpLongExit — 0 a candle touches the exit EMA · 1 a candle CLOSES at / beyond it
input double InpLongTpPips  = 0;      // InpLongTpPips — LONG: take profit this many pips before the EMA
input int    InpSwingPivot  = 3;      // InpSwingPivot — SHORT "last support" = swing low with this many candles each side
input int    InpSwingLook   = 100;    // InpSwingLook — candles back to search for the support [M15: 300->100 candles = 25 hours]
input double InpShortTpPips = 0;      // InpShortTpPips — SHORT: take profit this many pips before the support
input double InpMinTpPips   = 5;      // InpMinTpPips — TP at least this far from the entry
input double InpMaxTpPips   = 0;      // InpMaxTpPips — skip a SHORT whose support is further than this (0 = off)

//--- ⑥ breakeven
input double InpBeUsd       = 0.0;    // InpBeUsd — stop to entry once price moved this $ (0 = off)
input int    InpNoNewMins   = 0;      // InpNoNewMins — no new setups / entries this many minutes before the day's close (0 = off) [v1.03 30; v1.05 OFF, Zee: costs ~$11k at 1 lot]
input int    InpCloseLossMins = 3;    // InpCloseLossMins — this many minutes before the close: shut trades in loss, keep winners (0 = off) [v1.03, Zee]
input int    InpLongTouch   = 1;      // InpLongTouch — LONG at the exit EMA: 1 on a TOUCH trail $X below the market + TP at the last resistance (Zee 2026-10-12) · 0 old exit
input double InpLongTrailUsd = 2;   // InpLongTrailUsd — ...the trailing stop's distance below the market, $ of price [v1.07: 3->2, Zee]
input bool   InpLongResTp   = true;   // InpLongResTp — ...and aim for the next liquidity: TP2 = last resistance, then TP3 = the one beyond (watched by the EA; the exit is the trail)
input bool   InpLongResTp1  = false;  // InpLongResTp1 — LONG whose exit EMA is below / too close to the entry: TP1 = the next resistance above the entry (false = no TP, trail from entry) [v1.11 Zee; v1.12 OFF: -$70k on real ticks (trailing from entry is better)]
input bool   InpResTp1Ride  = true;   // InpResTp1Ride — with InpLongResTp1: also trail from the entry (2xATR) until that resistance is reached
input int    InpShortTouch  = 1;      // InpShortTouch — SHORT at the support (TP1): 1 trail $X above the market + TP2/TP3 = the supports below (Zee 2026-10-12) · 0 old (lock + ATR trail)
input double InpTrailStepUsd = 0;     // InpTrailStepUsd — widen the $ trail by this much at each TP reached after TP1 (TP2 +1x, TP3 +2x ...; 0 = fixed)
input double InpShortTrailUsd = 2;  // InpShortTrailUsd — ...the trailing stop's distance above the market, $ of price [v1.07: 3->2, Zee]
input double InpBeTpPct     = 0.75;   // InpBeTpPct — CTC: stop to entry once price covered this share of the way to the TP (0 = off) [v1.02, Zee]

//--- ⑦ trailing
input bool   InpTrail       = true;   // InpTrail — use a trailing stop
input int    InpTrailSide   = 2;      // InpTrailSide — 0 LONG only · 1 SHORT only · 2 both
input bool   InpRide        = true;   // InpRide — let winners run: trail from the TP instead of exiting
input int    InpTrailMode   = 2;      // InpTrailMode — 0 low/high of last N candles · 1 X pips behind best · 2 ATR x behind best [v4.02: 0->2 ATR]
input int    InpTrailN      = 6;      // InpTrailN — N candles
input double InpTrailPips   = 30;     // InpTrailPips — X pips
input double InpTrailAtr    = 2;    // InpTrailAtr — ATR multiple [v4.02: 1.3->2.0; 1.75-2.5 plateau]
input double InpTrailStart  = 0;      // InpTrailStart — without ride: start trailing after this many pips of profit
input int    InpRideLock    = 0;      // InpRideLock — when the TP is reached lock the stop at: 0 the TP · 1 the entry · 2 don't lock
input double InpLockPips    = 0;      // InpLockPips — lock this many pips short of the TP [v4.02: 2->0]

//--- ✖ filters
input double InpChopEr      = 0;   // InpChopEr — skip if the efficiency ratio is below this (0 = off) [v1.14: 0.10->0.11]
input int    InpChopErLook  = 16;     // InpChopErLook — efficiency ratio length
input int    InpSessFrom    = 0;      // InpSessFrom — broker hour, inclusive (Axi UTC+3; 0/24 = all day)
input int    InpSessTo      = 24;     // InpSessTo — broker hour, exclusive
input bool   InpGapCancel   = true;   // InpGapCancel — cancel a waiting setup across the daily close / weekend
input int    InpHtfMin      = 0;      // InpHtfMin — higher-timeframe trend filter: 0 off · 15 / 30 / 60 / 240 minutes (trade only with that timeframe's trend)
input int    InpHtfEma      = 90;     // InpHtfEma — the HTF trend EMA (LONG: HTF close above it and it is rising; SHORT the opposite)
input bool   InpTrendAlign  = false;  // InpTrendAlign — LONG only if EMA9 > EMA50, SHORT only if EMA9 < EMA50
input bool   InpPriceSide   = false;  // InpPriceSide — LONG only if the close is above the 50 EMA, SHORT below
input double InpSlopePips   = 0;      // InpSlopePips — the 50 EMA must move this many pips the trade's way...
input int    InpSlopeLook   = 5;      // InpSlopeLook — ...over this many candles (0 pips = off)
input double InpEmaGapPips  = 0;      // InpEmaGapPips — skip if the 9 and 50 EMA are closer than this (0 = off)
input double InpMaxSpreadPts = 0;     // InpMaxSpreadPts — skip an entry while the spread is wider (0 = off)
input int    InpSkipDow     = -1;     // InpSkipDow — no new setups on this weekday (0 Sun .. 6 Sat; -1 none)

//--- v4.01 tuning: geometry
input double InpLockAtUsd   = 0;      // InpLockAtUsd — once price moved this $ the trade's way... (0 = off; VSISA's one-lock ratchet)
input double InpLockUsd     = 0;      // InpLockUsd — ...lock the stop this $ beyond the entry
input double InpFixTpPips   = 0;      // InpFixTpPips — fixed take profit for both sides, no ride (0 = the rules' targets)
input int    InpMaxBars     = 0;      // InpMaxBars — close a trade still open after this many candles (0 = off)
input int    InpCoolBars    = 0;      // InpCoolBars — after a losing trade, no new setups for this many candles (0 = off)

//--- tuning: more trades / daily guard
input int    InpMaxPos      = 1;      // InpMaxPos — positions open at the same time
input bool   InpReplace     = false;  // InpReplace — a newer setup replaces the one waiting for its break
input int    InpExtraDir    = 0;      // InpExtraDir — extra positions (InpMaxPos > 1): 0 any side · 1 only the SAME side as the open one · 2 only the OPPOSITE side
input double InpDayLossUsd  = 0;      // InpDayLossUsd — no new trades today once the day lost this $ (0 = off)
input double InpDayTargetUsd = 0;     // InpDayTargetUsd — no new trades today once the day made this $ (0 = off) [v4.02: 0->150 at 0.10 lots] [M15: 150->0]

//--- v1.12 variants (all off = v1.11 behaviour)
input int    InpEntryMode   = 0;      // InpEntryMode — 0 market on the break · 1 after the break wait for a dip (retest) · 2 liquidity sweep of the candle's low/high, then enter
input double InpRetestFrac  = 0.5;    // InpRetestFrac — mode 1: dip to this share back into the setup candle (0 = retest of the broken high/low, 0.5 = its middle, 1 = its far end)
input int    InpRetestBars  = 2;      // InpRetestBars — mode 1: candles to wait for the dip after the break
input double InpSweepPips   = 0;      // InpSweepPips — mode 2: price must trade this far beyond the setup candle's low (LONG) / high (SHORT)
input int    InpSweepBars   = 3;      // InpSweepBars — mode 2: candles allowed for the sweep and the entry
input int    InpSweepEntry  = 0;      // InpSweepEntry — mode 2: 0 enter when price reclaims the candle's low/high · 1 enter on the break of the candle's far end after the sweep
input double InpSweepSlPips = 10;     // InpSweepSlPips — mode 2: stop this many pips beyond the sweep's extreme
input int    InpSlMode      = 1;      // InpSlMode — 0 InpSlPips beyond the setup candle · 1 InpSlAtrMult x ATR from the entry · 2 InpSlUsd from the entry
input double InpSlAtrMult   = 1.6;    // InpSlAtrMult — stop mode 1
input double InpSlUsd       = 5.0;    // InpSlUsd — stop mode 2, $ of price
input double InpPartialPct  = 0.5;    // InpPartialPct — close this share of the position at TP1 (0 = off) [v1.16: 0 -> 0.5, Zee's rule]
input bool   InpTp1Be       = true;   // InpTp1Be — at TP1 the rest of the position's stop is never worse than the entry (breakeven) [v1.16, Zee's rule]
input double InpRiskPct     = 0;      // InpRiskPct — size each trade to risk this % of equity (0 = fixed InpLots)
input double InpMinLotRiskPct = 0;    // InpMinLotRiskPct — with InpRiskPct: skip a trade when even the minimum lot would risk more than this % of equity (0 = take it at the minimum lot)
input double InpMaxLots     = 50;     // InpMaxLots — upper limit for InpRiskPct sizing
input int    InpModBackoffSec = 3;   // InpModBackoffSec — after the broker refuses a stop change, wait this many seconds before trying again (60 s when the market is closed)
input double InpDayLossPct  = 0;      // InpDayLossPct — no new trades today after losing this % of the day's starting equity (0 = off)

//--- Dexter's Lab experiments (all off = existing strategy behaviour)
input bool   InpDexRiskSizing = false; // InpDexRiskSizing — size by OrderCalcProfit loss at the initial stop; skip if broker volume cannot respect the budget
input double InpDexRiskPct    = 0.5;   // InpDexRiskPct — maximum initial-stop risk as a percentage of current equity
input int    InpDexStopMethod = 0;     // InpDexStopMethod — 0 existing stop · 1 signal-candle (pin-bar) extreme · 2 ATR(14) on the last closed M15 candle
input double InpDexPinBuffer  = 0.5;   // InpDexPinBuffer — price units beyond the signal candle's low/high
input double InpDexAtrMult    = 1.7;   // InpDexAtrMult — M15 ATR(14) stop-distance multiplier

//--- trading
input double InpLots        = 2;   // InpLots — lot size [v1.17: 0.10 -> 1, Zee]
input bool   InpBuys        = true;   // InpBuys — allow longs
input bool   InpSells       = true;   // InpSells — allow shorts
input int    InpPipPts      = 10;     // InpPipPts — points per pip (gold 10)
input int    InpMagicNumber = 88316;  // InpMagicNumber — Saad_strategy [M15 variant: own magic, can run beside the M5 EA]
input bool   InpVerbose     = false;  // InpVerbose — print every decision
input bool   InpDraw        = true;   // InpDraw — labels on the chart (visual tester + live): setups, entries, stop moves, exits
input bool   InpLog         = true;   // InpLog — print every trade event to the Experts tab (live + visual tester)
input bool   InpLogCsv      = true;   // InpLogCsv — one CSV row per closed trade in Common\Files (live + visual tester)
input bool   InpSkipLog     = false;  // InpSkipLog — v1.40: every skipped entry becomes a VIRTUAL trade (same entry, stop, TP) resolved on live ticks -> Common\Files Saad15_skips_<symbol>_<magic>.csv (Zee: "we wanna know whether we're skipping any genuinely profitable setups")
input color  InpLongColor   = clrGreen; // InpLongColor — chart text/marks for LONG setups and trades (Zee: dark green)
input color  InpShortColor  = clrRed;   // InpShortColor — chart text/marks for SHORT setups and trades
input color  InpSetupTextColor = clrBlack; // InpSetupTextColor — the "SETUP LONG/SHORT: ..." label text (Zee: black); its box and break line keep the side colour
input color  InpTpTextColor = clrBlue;   // InpTpTextColor — the TP1 labels ("TP1: touch of the 50 EMA", "TP ... (last support)", "TP1 ... (next resistance)"; Zee: blue)
input color  InpExitTextColor = clrBlack; // InpExitTextColor — the "EXIT #n ... $" label (Zee: black; was green/red by profit)
input color  InpSlTextColor = clrBlack; // InpSlTextColor — stop-loss TEXT (the "SL price" label and stop-move notes; Zee: black). Lines stay red
input bool   InpDrawSkips   = false;   // InpDrawSkips — also label setups that were skipped (no break, risk, no support, choppy)
// v1.24 (from Saad_strategy_1min v1.39) - all OFF by default
input int    InpAdxPeriod   = 14;     // InpAdxPeriod — ADX length for InpAdxMin
input double InpAdxMin      = 30;      // InpAdxMin — trade only when ADX (last closed candle) is at least this (0 = off; 20-25 = trending)
input double InpAtrMinUsd   = 0;      // InpAtrMinUsd — volatility gate: trade only when ATR(14) of the last closed candle is at least $X (0 = off)
input double InpAtrMaxUsd   = 0;      // InpAtrMaxUsd — ...and at most $X (0 = off)
input int    InpOptScore    = 0;      // InpOptScore — tester only, MT5 optimizer score (OptimizationCriterion 6): 0 net / max drawdown · 2 win rate of whole trades · 3 worst month · 4 win rate always · 5 profit factor
input int    InpOptMinTrades = 100;   // InpOptMinTrades — tester only: fewer whole trades than this scores below every real result (score 5: 0)
// v1.25 (Zee 2026-10-19: "ok test it" - the indicator's TP1 METHOD "Next EMA beyond the entry", which lifted every month on the chart)
// chart-test: the indicator's TOP / BOTTOM FILTER (range boxes)
input int    InpRangeLook   = 7;      // InpRangeLook - BUY: range of the last N closed candles (low = 0%, high = 100%)
input int    InpRangeLookS  = 7;      // InpRangeLookS - SELL: range of the last N closed candles (high = 0%, low = 100%)
input string InpBandsB      = "111110010100001010111"; // InpBandsB - BUY boxes 0-5% ... 95-100%, over 100% (1 = trade, 0 = unticked)
input string InpBandsS      = "111111100010001001110"; // InpBandsS - SELL boxes
input int    InpBandOff     = 1;      // InpBandOff - an entry in an unticked box: 0 skip it (take the next setup) · 1 STAND ASIDE while it would have run (ghost trade)
input int    InpExitMode    = 1;      // InpExitMode — 0 the v1.23 exits (TP1 = EMA / support, partial, trail) · 1 NEXT EMA BEYOND THE ENTRY: close ALL when price touches the nearer EMA beyond the entry (picked at entry from the live EMAs; none beyond -> out after a candle closes back across the fast EMA) · 2 no target: out after a candle CLOSES back across the slow EMA. Modes 1-2: no partial, no breakeven, no trailing - the first stop stays
//--- VIEWER: the export for the web chart (trading is untouched)
input bool   InpExport      = true;    // InpExport - write every closed candle and every decision to Common\Files\saadview_<InpExportTag>_bars.csv / _events.csv
input string InpExportTag   = "view";  // InpExportTag - the run's name in those file names
input bool   InpExportM1    = false;   // InpExportM1 - also every closed 1-minute candle with its spread (the fast optimizer's data, ~350k lines a year)
//--- Exit Lab (v1.30): extra exits on top of exit modes 1-2, all off by default. R = |entry - first stop|.
input int    InpXTgt        = 0;      // InpXTgt — target: 0 the mode's own, 1 none, 2 R multiple, 3 ATR multiple, 4 $ distance
input double InpXTgtK       = 2;      // InpXTgtK — the target's k (R / x ATR / $)
input int    InpXFb         = 0;      // InpXFb — no EMA beyond the entry (mode 1): 0 close back across the fast EMA, 1 across the slow, 2 nothing
input double InpXFbBuf      = 0;      // InpXFbBuf — that close must clear the EMA by this x ATR
input int    InpXFbN        = 1;      // InpXFbN — closes in a row needed
input int    InpXCx         = 0;      // InpXCx — close-based exit: 0 off, 1 across the fast EMA, 2 across the slow, 3 EMA cross, 4 opposite signal, 5 engulfing, 6 N candles against
input double InpXCxBuf      = 0;      // InpXCxBuf — its buffer (x ATR)
input int    InpXCxN        = 1;      // InpXCxN — candles in a row
input int    InpXCxWhen     = 0;      // InpXCxWhen — 0 always, 1 only in profit, 2 only in loss
input int    InpXCxAfter    = 0;      // InpXCxAfter — ignore the first N candles
input double InpXP1R        = 0;      // InpXP1R — partial close at +R (0 = off)
input double InpXP1Frac     = 0.5;    // InpXP1Frac — share of the trade closed there
input bool   InpXP1Be       = false;  // InpXP1Be — then the stop to breakeven
input double InpXP2R        = 0;      // InpXP2R — second partial at +R (0 = off)
input double InpXP2Frac     = 0.25;   // InpXP2Frac — its share
input double InpXBeR        = 0;      // InpXBeR — breakeven at +R (0 = off)
input double InpXBeOff      = 0;      // InpXBeOff — the stop at entry + this R
input double InpXLockR      = 0;      // InpXLockR — lock ladder every R (0 = off)
input int    InpXTr         = 0;      // InpXTr — trail: 0 off, 1 $ from the best, 2 ATR from the best, 3 keep k% of the best profit, 4 fast EMA, 5 slow EMA, 6 previous candle, 7 N candles, 8 last swing
input double InpXTrK        = 2;      // InpXTrK — the trail's k ($ / x ATR / % / N candles)
input double InpXTrAct      = 0;      // InpXTrAct — the trail starts at +R
input double InpXTrBuf      = 0;      // InpXTrBuf — $ buffer beyond the EMA / candle / swing
input int    InpXMaxBars    = 0;      // InpXMaxBars — close after N candles (0 = off)
input int    InpXStaleBars  = 0;      // InpXStaleBars — no progress after N candles: out (0 = off)
input double InpXStaleR     = 0.5;    // InpXStaleR — ... meaning less than +R
input double InpXAdxExit    = 0;      // InpXAdxExit — close when ADX falls below (0 = off)
input int    InpXFriHour    = 0;      // InpXFriHour — Friday close at this server hour (0 = off)
input double InpXLossCap    = 0;      // InpXLossCap — v1.31: the stop never further than this $ of price from the entry (0 = off)
input double InpXLpR        = 0;      // InpXLpR — v1.31: close part of the trade when it is this R in loss (0 = off)
input double InpXLpFrac     = 0.5;    // InpXLpFrac — v1.31: ... the share of the trade closed there
input int    InpXDecayBars  = 0;      // InpXDecayBars — v1.31: after this many candles the stop tightens (0 = off)
input bool   InpXEntryWait  = false;  // InpXEntryWait — v1.34: the next-EMA target waits out the entry minute (as the Turtle TV Tester)
input double InpXDecayR     = -0.5;   // InpXDecayR — v1.31: ... to the entry + this R (negative = still in loss, 0 = breakeven)
input group "Probe entry (v1.36, Zee 2026-10-27)"
input int    InpProbeMode   = 0;      // InpProbeMode — v1.36: 0 off · 1 open InpProbeLots, add the rest of the lots once price moves InpProbeUsd our way · 2 add once it dipped InpProbeDipUsd against and came back to InpProbeUsd
input double InpProbeLots   = 0.01;   // InpProbeLots — v1.36: the probe's size (the rest of the trade's lots wait for confirmation)
input double InpProbeUsd    = 0.5;    // InpProbeUsd — v1.36: confirmation: $ of price in our favour from the probe's entry (0 = back at the entry)
input double InpProbeDipUsd = 2;      // InpProbeDipUsd — v1.36: mode 2: the dip ($ of price against) that must come first
input group "ER sizing (v1.37, Dexter's Lab cure hunt 2026-10-28)"
input bool   InpErSize      = false;  // InpErSize — v1.37: size by the efficiency ratio of the last InpErSizeLook closed candles (with fixed InpLots only)
input int    InpErSizeLook  = 16;     // InpErSizeLook — v1.37: efficiency ratio length
input double InpErLo        = 0.12;   // InpErLo — v1.37: ER at or below this = a choppy setup...
input double InpErLotsLo    = 3;      // InpErLotsLo — v1.37: ...traded with this many lots
input double InpErHi        = 0.21;   // InpErHi — v1.37: ER at or above this = a clean setup...
input double InpErLotsHi    = 0.5;    // InpErLotsHi — v1.37: ...traded with this many lots (between the two: InpLots)
input group "Session hours (v1.37, Zee 2026-10-28)"
input string InpHours       = "111111111111111111111111"; // InpHours — v1.37: broker hours 0-23 of the ENTRY, 1 = trade, 0 = skip (Turtle TV range-boxes page)
input group "Microstructure gates (v1.38, Zee 2026-10-28) - models trained in Python (research/micro.py), files in Common Files"
input bool   InpMicroDtw    = false;  // InpMicroDtw — v1.38: DTW - skip when the 15-min tick path before the entry looks like past LOSERS
input double InpDtwThresh   = 0.2;    // InpDtwThresh — v1.38: ...skip when at least this share of the InpDtwK nearest training paths lost
input int    InpDtwK        = 20;     // InpDtwK — v1.38: nearest training paths compared
input string InpDtwFile     = "saad_dtw_paths.csv"; // InpDtwFile — v1.38: training paths (label, 32 points per row)
input bool   InpMicroVpin   = false;  // InpMicroVpin — v1.38: synthetic VPIN - skip when flow toxicity is high AND the tick flow runs against the trade
input double InpVpinMin     = 0.1;    // InpVpinMin — v1.38: VPIN (mean |up-down|/500 over 50 buckets of 500 ticks) at or above this...
input double InpVpinFlow    = 0.05;   // InpVpinFlow — v1.38: ...and the last 10 buckets' flow at least this much against the trade
input bool   InpMicroHmm    = false;  // InpMicroHmm — v1.38: Gaussian HMM regime - skip when P(toxic state) is above InpHmmThresh
input double InpHmmThresh   = 0.75;   // InpHmmThresh — v1.38: probability of the toxic state that blocks an entry
input string InpHmmFile     = "saad_hmm.csv"; // InpHmmFile — v1.38: the trained HMM (states, toxic state, scaling, pi, A, means, variances)
input bool   InpMicroLog    = false;  // InpMicroLog — v1.38: write every entry's DTW / VPIN / HMM scores to Common Files saad_micro_log.csv
input group "Range-box families (v1.38) - the Turtle TV range-boxes page; mask char 0 = skip entries in that box (never leave empty: the tester then reuses the last run's value)"
input string TvBox_kelt_B   = "111111111111";     // TvBox_kelt_B — v1.38: BUY, Keltner EMA20 +- 2 ATR boxes: below, 0-10% ... 90-100%, above
input string TvBox_kelt_S   = "111111111111";     // TvBox_kelt_S — v1.38: SELL, same boxes
input string TvBox_va_B     = "1111111";     // TvBox_va_B — v1.38: BUY, value area of the last 40 M15 candles around its POC: below, low edge, low inside, AT POC, high inside, high edge, above
input string TvBox_va_S     = "1111111";     // TvBox_va_S — v1.38: SELL, same boxes
input string TvBox_vwap_B   = "11111111";     // TvBox_vwap_B — v1.38: BUY, daily VWAP bands: < -3 SD, -3..-2, -2..-1, -1..0, 0..1, 1..2, 2..3, > 3
input string TvBox_vwap_S   = "11111111";     // TvBox_vwap_S — v1.38: SELL, same boxes
input string TvBox_asia_B   = "11111111";     // TvBox_asia_B — v1.38: BUY, Asian range 00-08 server: far below, sweep below, low edge, middle, high edge, sweep above, far above, still forming
input string TvBox_asia_S   = "11111111";     // TvBox_asia_S — v1.38: SELL, same boxes
input string TvBox_ib_B     = "111111111";     // TvBox_ib_B — v1.38: BUY, Initial Balance (London 10:00 / NY 15:00 server, first hour): far below, just below, 0-25%, 25-50%, 50-75%, 75-100%, just above, far above, no IB yet
input string TvBox_ib_S     = "111111111";     // TvBox_ib_S — v1.38: SELL, same boxes
input string TvBox_prem_B   = "1111";     // TvBox_prem_B — v1.43: BUY, premium / discount of the last 50 M15 candles' range: discount 0-25%, 25-50%, premium 50-75%, 75-100%
input string TvBox_prem_S   = "1111";     // TvBox_prem_S — v1.43: SELL, same boxes
input string TvBox_expn_B   = "1111111";     // TvBox_expn_B — v1.43: BUY, last 10 candles' range / the 10 before: < 0.5, 0.5-0.75, 0.75-1, 1-1.5, 1.5-2, 2-3, > 3
input string TvBox_expn_S   = "1111111";     // TvBox_expn_S — v1.43: SELL, same boxes
input string TvBox_h1_B     = "111111";     // TvBox_h1_B — v1.43: BUY, developing H1 candle: below its low, bottom third, middle third, top third, above its high, no H1 range yet
input string TvBox_h1_S     = "111111";     // TvBox_h1_S — v1.43: SELL, same boxes
input string TvBox_fvg_B    = "111111";     // TvBox_fvg_B — v1.43: BUY, newest fair value gap of the last 20 candles: far below, just below, inside, just above, far above, no gap
input string TvBox_fvg_S    = "111111";     // TvBox_fvg_S — v1.43: SELL, same boxes
input string TvBox_disp_B   = "11111";     // TvBox_disp_B — v1.43: BUY, (fast EMA - slow EMA) / ATR: < -2, -2..-0.5, entwined +-0.5, 0.5..2, > 2
input string TvBox_disp_S   = "11111";     // TvBox_disp_S — v1.43: SELL, same boxes
input group "ML gate (v1.39, 2026-11-01) - the triple-barrier stacked model of monitor/saad_view/mlx; model folder under MQL5/Files (Common Files as the fallback)"
input bool   InpMlFilter    = false;  // InpMlFilter — v1.39: ONNX gate: a BUY needs P(upper barrier) > InpMlThresh, a SELL P(lower barrier) > InpMlThresh
input double InpMlThresh    = 0.75;   // InpMlThresh — v1.39: the probability an entry must clear
input string InpMlDir       = "MLX";  // InpMlDir — v1.39: folder with meta.json, base_1.onnx, base_2.onnx (MQL5/Files first, then Common Files)
input bool   InpMlLog       = false;  // InpMlLog — v1.39: one row per M15 candle with P(down) / P(none) / P(up) to Common Files mlx_probs_<symbol>.csv (parity)

CTrade   trade;
int      hAdxX = INVALID_HANDLE;   // VIEWER: ADX for the export (the EA's own formula: MT5's iADX on its candles)
int      hFast = INVALID_HANDLE, hSlow = INVALID_HANDLE, hAtr = INVALID_HANDLE, hHtf = INVALID_HANDLE, hAdx = INVALID_HANDLE;
int      hDexAtr = INVALID_HANDLE;
int      g_skipAdx = 0, g_skipVol = 0;   // v1.24
// chart-test: the ghost trade of "stand aside"
int      g_ck = -1;   // range bucket of this entry (0-20, BUY; +21 SELL) for the trade comment
int      g_gSide = 0, g_gNxE = 0, g_gExitE = 50, g_ghosts = 0, g_bandSkips = 0;
double   g_gEntry = 0, g_gSl = 0, g_gTp = 0;
bool     g_gNoTp = false;
datetime g_gTime = 0;
ENUM_TIMEFRAMES g_htf = PERIOD_CURRENT;
datetime g_lastBar = 0;

// the setup waiting for its break
int      g_pSide = 0;
double   g_pHigh = 0, g_pLow = 0;
int      g_pLeft = 0;
int      g_pExit = 50;           // long: which EMA is its exit
// v1.12: entry armed after the break (mode 1) / sweep tracking (mode 2)
int      g_aSide = 0;            // mode 1: waiting for the dip
double   g_aLevel = 0, g_aHigh = 0, g_aLow = 0;
int      g_aLeft = 0, g_aExit = 50;
bool     g_swept = false;        // mode 2: the setup candle's low/high has been swept
double   g_sweepExt = 0;
double   g_dayStartEq = 0; int g_dayKey = -1;
datetime g_modBlockUntil = 0; int g_modFails = 0;
int      g_skipDip = 0, g_skipSweep = 0, g_skipMinLot = 0, g_dayLossStop = 0, g_partials = 0;

// per-position state
struct PosState { ulong ticket; int side; double entry; double tp; int exitE; bool noTp; bool ride; datetime entryTime; double best; bool usdTrail; double tpNext; int tpStage; bool resTp1;
                  string setup; double sl0; double risk; string tp1; datetime tp1At; string tps; datetime ctcAt; int moves; double mfe;
                  int num; double slNow; datetime slFrom; string why; int nxE;
                  double xr0; double xltp; double xorl; bool xp1; bool xp2; int xcxn; int xfbn; bool xlp; double pAdd; double pEn0; bool pDip; };   // v1.30 Exit Lab: risk R, lab target, original lots, partials, counters (v1.31 xlp: the loss cut done)   // v1.25 nxE: 9 / 50 the EMA to touch, -1 none beyond (close back across the fast), -2 close back across the slow, 0 v1.23 exits
PosState g_pos[];

int g_ctc = 0, g_skipClose = 0, g_closeLoss = 0;
int g_setups = 0, g_entries = 0, g_skipBreak = 0, g_skipGap = 0, g_skipRisk = 0, g_skipSup = 0, g_chop = 0,
    g_busy = 0, g_rides = 0, g_lockFail = 0, g_dayStop = 0, g_filtered = 0;

double Pip() { return InpPipPts * _Point; }
double Buf(int h, int s) { double v[1]; return CopyBuffer(h, 0, s, 1, v) == 1 ? v[0] : 0.0; }


// ---------------------------------------------------------------- v1.38 range-box families (same definitions as monitor/saad_view/rbox.py)
// Judged at the entry against the last closed M15 candle. Box = how many of the family's edges the entry is at or above; mask char '0' = skip.
double RbEdgesKelt[] = {0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0};
double RbEdgesVa[]   = {-1, -0.5, -0.1, 0.1, 0.5, 1};
double RbEdgesVwap[] = {-3, -2, -1, 0, 1, 2, 3};
double RbEdgesAsia[] = {-0.5, 0, 0.25, 0.75, 1, 1.5};
double RbEdgesIb[]   = {-1, 0, 0.25, 0.5, 0.75, 1, 2};
double RbEdgesPrem[] = {0.25, 0.5, 0.75};                    // v1.43
double RbEdgesExpn[] = {0.5, 0.75, 1, 1.5, 2, 3};
double RbEdgesH1[]   = {0, 1.0 / 3.0, 2.0 / 3.0, 1};
double RbEdgesFvg[]  = {-1, 0, 1, 2};
double RbEdgesDisp[] = {-2, -0.5, 0.5, 2};
int    g_rbEma = INVALID_HANDLE, g_rbAtr = INVALID_HANDLE;
int    g_skipRb = 0;

int RbBox(const double &edges[], double c, double s, double e)
{
   if (s == 0) return ArraySize(edges) + 1;                 // no data
   double u = (e - c) / s; int b = 0;
   for (int q = 0; q < ArraySize(edges); q++) if (u >= edges[q]) b = q + 1;
   return b;
}

bool RbMasked(string mask, int box) { return box < StringLen(mask) && StringGetCharacter(mask, box) == '0'; }
// any box unticked? (checked character by character: StringFind on an empty input string does not answer -1 in the tester)
bool RbOn(string mask) { for (int i = 0; i < StringLen(mask); i++) if (StringGetCharacter(mask, i) == '0') return true; return false; }

// ticks per minute for the minutes [from, to) (at least 1 each, as rbox.py)
void RbMinuteTicks(datetime from, datetime to, double &w[])
{
   int nm = (int)((to - from) / 60); ArrayResize(w, MathMax(nm, 0)); ArrayInitialize(w, 0);
   MqlTick tk[]; int n = CopyTicksRange(_Symbol, tk, COPY_TICKS_ALL, (ulong)from * 1000, (ulong)to * 1000 - 1);
   for (int i = 0; i < n; i++) { int m = (int)((tk[i].time - from) / 60); if (m >= 0 && m < nm) w[m]++; }
   for (int m = 0; m < nm; m++) if (w[m] < 1) w[m] = 1;
}

// the M1 candles in [from, to): typical price, low, high, tick weight (minutes without a candle are left out)
int RbMinutes(datetime from, datetime to, double &tp[], double &lo[], double &hi[], double &wt[])
{
   MqlRates r[]; int n = CopyRates(_Symbol, PERIOD_M1, from, to - 1, r);
   double w[]; RbMinuteTicks(from, to, w);
   ArrayResize(tp, 0); ArrayResize(lo, 0); ArrayResize(hi, 0); ArrayResize(wt, 0);
   int k = 0;
   for (int i = 0; i < n; i++) {
      if (r[i].time < from || r[i].time >= to) continue;
      ArrayResize(tp, k + 1); ArrayResize(lo, k + 1); ArrayResize(hi, k + 1); ArrayResize(wt, k + 1);
      tp[k] = (r[i].high + r[i].low + r[i].close) / 3.0; lo[k] = r[i].low; hi[k] = r[i].high;
      int m = (int)((r[i].time - from) / 60); wt[k] = (m >= 0 && m < ArraySize(w)) ? w[m] : 1; k++;
   }
   return k;
}

// the family's (c, s) for the last closed M15 candle; s = 0 = no data
void RbKelt(double &c, double &s)
{
   if (g_rbEma == INVALID_HANDLE) { g_rbEma = iMA(_Symbol, PERIOD_M15, 20, 0, MODE_EMA, PRICE_CLOSE); g_rbAtr = iATR(_Symbol, PERIOD_M15, 14); }
   double em = Buf(g_rbEma, 1), at = Buf(g_rbAtr, 1);
   c = em - 2 * at; s = at > 0 ? 4 * at : 0;
}

void RbAsia(double &c, double &s)
{
   c = 0; s = 0;
   datetime tj = iTime(_Symbol, PERIOD_M15, 1); MqlDateTime d; TimeToStruct(tj, d);
   if (d.hour < 8) return;
   datetime d0 = tj - tj % 86400; double hi = -1e18, lo = 1e18;
   for (int q = 1; q < 200; q++) {
      datetime t = iTime(_Symbol, PERIOD_M15, q); if (t < d0 || t == 0) break;
      if (t < d0 + 8 * 3600) { hi = MathMax(hi, iHigh(_Symbol, PERIOD_M15, q)); lo = MathMin(lo, iLow(_Symbol, PERIOD_M15, q)); }
   }
   if (hi > lo) { c = lo; s = hi - lo; }
}

void RbIb(double &c, double &s)
{
   c = 0; s = 0;
   datetime tj = iTime(_Symbol, PERIOD_M15, 1); MqlDateTime d; TimeToStruct(tj, d);
   datetime d0 = tj - tj % 86400, st = 0;
   if (d.hour >= 16) st = d0 + 15 * 3600; else if (d.hour >= 11) st = d0 + 10 * 3600; else return;
   double hi = -1e18, lo = 1e18;
   for (int q = 1; q < 200; q++) {
      datetime t = iTime(_Symbol, PERIOD_M15, q); if (t < st || t == 0) break;
      if (t < st + 3600) { hi = MathMax(hi, iHigh(_Symbol, PERIOD_M15, q)); lo = MathMin(lo, iLow(_Symbol, PERIOD_M15, q)); }
   }
   if (hi > lo) { c = lo; s = hi - lo; }
}

void RbVwap(double &c, double &s)
{
   c = 0; s = 0;
   datetime tj = iTime(_Symbol, PERIOD_M15, 1), d0 = tj - tj % 86400;
   double tp[], lo[], hi[], wt[]; int n = RbMinutes(d0, tj + 900, tp, lo, hi, wt);
   double sw = 0, swp = 0, swp2 = 0;
   for (int i = 0; i < n; i++) { sw += wt[i]; swp += wt[i] * tp[i]; swp2 += wt[i] * tp[i] * tp[i]; }
   if (sw <= 0) return;
   double v = swp / sw, var = MathMax(swp2 / sw - v * v, 0.0);
   c = v; s = var > 1e-12 ? MathSqrt(var) : 0;
}

void RbVa(double &c, double &s)
{
   c = 0; s = 0;
   datetime tj = iTime(_Symbol, PERIOD_M15, 1), t40 = iTime(_Symbol, PERIOD_M15, 40);
   if (t40 == 0) return;
   double tp[], lo[], hi[], wt[]; int n = RbMinutes(t40, tj + 900, tp, lo, hi, wt);
   if (n < 31) return;
   double L = 1e18, H = -1e18;
   for (int i = 0; i < n; i++) { L = MathMin(L, lo[i]); H = MathMax(H, hi[i]); }
   int nb = (int)((H - L) / 0.1) + 1;
   if (nb < 3 || nb > 20000) return;
   double hist[]; ArrayResize(hist, nb); ArrayInitialize(hist, 0); double tot = 0;
   for (int i = 0; i < n; i++) { int b = (int)((tp[i] - L) / 0.1); if (b >= 0 && b < nb) { hist[b] += wt[i]; tot += wt[i]; } }
   int poc = 0; for (int b = 0; b < nb; b++) if (hist[b] > hist[poc]) poc = b;
   int lb = poc, hb = poc; double acc = hist[poc];
   while (acc < 0.7 * tot && (lb > 0 || hb < nb - 1)) {
      double up = hb < nb - 1 ? hist[hb + 1] : -1.0, dn = lb > 0 ? hist[lb - 1] : -1.0;
      if (up >= dn) { hb++; acc += up; } else { lb--; acc += dn; }
   }
   double half = (hb - lb + 1) * 0.1 / 2.0;
   if (half > 0) { c = L + (poc + 0.5) * 0.1; s = half; }
}

// v1.43: premium / discount = where the entry sits in the last 50 closed candles' range
void RbPrem(double &c, double &s)
{
   c = 0; s = 0; double hi = -1e18, lo = 1e18;
   for (int q = 1; q <= 50; q++) { if (iTime(_Symbol, PERIOD_M15, q) == 0) return; hi = MathMax(hi, iHigh(_Symbol, PERIOD_M15, q)); lo = MathMin(lo, iLow(_Symbol, PERIOD_M15, q)); }
   if (hi > lo) { c = lo; s = hi - lo; }
}

// v1.43: expansion = the last 10 candles' range / the 10 before (rbox.py stores the ratio as -ratio x 1e9 over 1e9: the entry price adds e / 1e9)
void RbExpn(double &c, double &s)
{
   c = 0; s = 0; double hi = -1e18, lo = 1e18, hi2 = -1e18, lo2 = 1e18;
   for (int q = 1; q <= 20; q++) {
      if (iTime(_Symbol, PERIOD_M15, q) == 0) return;
      double h = iHigh(_Symbol, PERIOD_M15, q), l = iLow(_Symbol, PERIOD_M15, q);
      if (q <= 10) { hi = MathMax(hi, h); lo = MathMin(lo, l); } else { hi2 = MathMax(hi2, h); lo2 = MathMin(lo2, l); }
   }
   if (hi2 > lo2) { c = -(hi - lo) / (hi2 - lo2) * 1e9; s = 1e9; }
}

// v1.43: the developing H1 candle = the closed M15 candles of the hour the last closed candle ends in (at the top of the hour: the hour that just closed)
void RbH1(double &c, double &s)
{
   c = 0; s = 0;
   datetime tj = iTime(_Symbol, PERIOD_M15, 1); if (tj == 0) return;
   datetime hs = (tj + 900) - (tj + 900) % 3600; if (hs > tj) hs -= 3600;
   double hi = -1e18, lo = 1e18;
   for (int q = 1; q < 10; q++) {
      datetime t = iTime(_Symbol, PERIOD_M15, q); if (t < hs || t == 0) break;
      hi = MathMax(hi, iHigh(_Symbol, PERIOD_M15, q)); lo = MathMin(lo, iLow(_Symbol, PERIOD_M15, q));
   }
   if (hi > lo) { c = lo; s = hi - lo; }
}

// v1.43: the newest fair value gap among the last 18 closed candles (a gap = candle q's low above candle q-2's high, or its high below q-2's low)
void RbFvg(double &c, double &s)
{
   c = 0; s = 0;
   for (int q = 1; q <= 18; q++) {
      if (iTime(_Symbol, PERIOD_M15, q + 2) == 0) return;
      double lq = iLow(_Symbol, PERIOD_M15, q), hq = iHigh(_Symbol, PERIOD_M15, q), h2 = iHigh(_Symbol, PERIOD_M15, q + 2), l2 = iLow(_Symbol, PERIOD_M15, q + 2);
      if (lq > h2) { c = h2; s = lq - h2; return; }
      if (hq < l2) { c = hq; s = l2 - hq; return; }
   }
}

// v1.43: EMA dispersion = (fast EMA - slow EMA) / ATR(14) on the last closed candle (the EA's own lines; ratio stored as for expansion)
void RbDisp(double &c, double &s)
{
   c = 0; s = 0;
   double ef = Buf(hFast, 1), es = Buf(hSlow, 1), at = Buf(hAtr, 1);
   if (at > 0) { c = -(ef - es) / at * 1e9; s = 1e9; }
}

// true = an unticked box of one of the ten families holds this entry
bool RbSkip(int side, double en, string &why)
{
   string mk = side > 0 ? TvBox_kelt_B : TvBox_kelt_S, mv = side > 0 ? TvBox_va_B : TvBox_va_S;
   string mw = side > 0 ? TvBox_vwap_B : TvBox_vwap_S, ma = side > 0 ? TvBox_asia_B : TvBox_asia_S;
   double c, s; int b;
   if (RbOn(mk)) { RbKelt(c, s); b = RbBox(RbEdgesKelt, c, s, en); if (RbMasked(mk, b)) { why = StringFormat("Keltner box %d unticked", b); return true; } }
   if (RbOn(mv)) { RbVa(c, s);   b = RbBox(RbEdgesVa, c, s, en);   if (RbMasked(mv, b)) { why = StringFormat("value-area box %d unticked", b); return true; } }
   if (RbOn(mw)) { RbVwap(c, s); b = RbBox(RbEdgesVwap, c, s, en); if (RbMasked(mw, b)) { why = StringFormat("VWAP box %d unticked", b); return true; } }
   string mi = side > 0 ? TvBox_ib_B : TvBox_ib_S;
   if (RbOn(mi)) { RbIb(c, s);   b = RbBox(RbEdgesIb, c, s, en);   if (RbMasked(mi, b)) { why = StringFormat("Initial-Balance box %d unticked", b); return true; } }
   if (RbOn(ma)) { RbAsia(c, s); b = RbBox(RbEdgesAsia, c, s, en); if (RbMasked(ma, b)) { why = StringFormat("Asian-range box %d unticked", b); return true; } }
   string mp = side > 0 ? TvBox_prem_B : TvBox_prem_S, me = side > 0 ? TvBox_expn_B : TvBox_expn_S, mh = side > 0 ? TvBox_h1_B : TvBox_h1_S;
   string mf = side > 0 ? TvBox_fvg_B : TvBox_fvg_S, md = side > 0 ? TvBox_disp_B : TvBox_disp_S;
   if (RbOn(mp)) { RbPrem(c, s); b = RbBox(RbEdgesPrem, c, s, en); if (RbMasked(mp, b)) { why = StringFormat("premium/discount box %d unticked", b); return true; } }
   if (RbOn(me)) { RbExpn(c, s); b = RbBox(RbEdgesExpn, c, s, en); if (RbMasked(me, b)) { why = StringFormat("expansion box %d unticked", b); return true; } }
   if (RbOn(mh)) { RbH1(c, s);   b = RbBox(RbEdgesH1, c, s, en);   if (RbMasked(mh, b)) { why = StringFormat("H1-candle box %d unticked", b); return true; } }
   if (RbOn(mf)) { RbFvg(c, s);  b = RbBox(RbEdgesFvg, c, s, en);  if (RbMasked(mf, b)) { why = StringFormat("fair-value-gap box %d unticked", b); return true; } }
   if (RbOn(md)) { RbDisp(c, s); b = RbBox(RbEdgesDisp, c, s, en); if (RbMasked(md, b)) { why = StringFormat("EMA-dispersion box %d unticked", b); return true; } }
   return false;
}

// ---------------------------------------------------------------- v1.38 microstructure gates (same definitions as research/micro.py)
double g_dtwP[][32]; double g_dtwL[]; int g_dtwN = -1;
int    g_hS = 0, g_hTox = 0; double g_hMu0[3], g_hSd0[3], g_hPi[], g_hA[], g_hMu[], g_hVar[], g_hAl[]; datetime g_hLast = 0; bool g_hOk = false;
int    g_skipDtw = 0, g_skipVpin = 0, g_skipHmm = 0;
int    g_hF = INVALID_HANDLE, g_hSl = INVALID_HANDLE, g_hAt = INVALID_HANDLE;   // the HMM always reads M15 candles (it was trained on them), whatever the chart

bool DtwLoad()
{
   if (g_dtwN >= 0) return g_dtwN > 0;
   g_dtwN = 0;
   int h = FileOpen(InpDtwFile, FILE_READ | FILE_CSV | FILE_COMMON | FILE_ANSI, ',');
   if (h == INVALID_HANDLE) { PrintFormat("[MICRO] DTW file %s not found in Common Files - gate off", InpDtwFile); return false; }
   while (!FileIsEnding(h)) {
      double lab = FileReadNumber(h);
      if (FileIsEnding(h)) break;
      ArrayResize(g_dtwP, g_dtwN + 1, 4096); ArrayResize(g_dtwL, g_dtwN + 1, 4096);
      g_dtwL[g_dtwN] = lab;
      for (int i = 0; i < 32; i++) g_dtwP[g_dtwN][i] = FileReadNumber(h);
      g_dtwN++;
   }
   FileClose(h);
   PrintFormat("[MICRO] DTW: %d training paths loaded", g_dtwN);
   return g_dtwN > 0;
}

// mid-price path of the 15 minutes before now, 32 steps, turned the trade's way, scaled to its range
bool MicroPath(int side, double &x[])
{
   MqlTick last; long now = (long)TimeCurrent() * 1000;
   if (SymbolInfoTick(_Symbol, last)) now = (long)last.time_msc;
   long from = now - 900000;
   MqlTick tk[];
   int n = CopyTicksRange(_Symbol, tk, COPY_TICKS_ALL, (ulong)(from + 1), (ulong)now);
   if (n < 2) return false;
   ArrayResize(x, 32); int k = 0; double m0 = 0;
   for (int i = 0; i < 32; i++) {
      long g = from + (long)(900000.0 * (i + 1) / 32.0);
      while (k + 1 < n && (long)tk[k + 1].time_msc <= g) k++;
      double m = (tk[k].bid + tk[k].ask) / 2.0;
      if (i == 0) m0 = m;
      x[i] = side * (m - m0);
   }
   double mx = x[ArrayMaximum(x)], mn = x[ArrayMinimum(x)], r = mx - mn;
   for (int i = 0; i < 32; i++) x[i] = r > 0 ? x[i] / r : 0.0;
   return true;
}

double Dtw(const double &a[], int row)
{
   double D[33][33];
   for (int i = 0; i <= 32; i++) for (int j = 0; j <= 32; j++) D[i][j] = 1e18;
   D[0][0] = 0;
   for (int i = 1; i <= 32; i++)
      for (int j = MathMax(1, i - 4); j <= MathMin(32, i + 4); j++)
         D[i][j] = MathAbs(a[i - 1] - g_dtwP[row][j - 1]) + MathMin(D[i - 1][j], MathMin(D[i][j - 1], D[i - 1][j - 1]));
   return D[32][32];
}

// share of losers among the InpDtwK nearest training paths (-1 = no data)
double DtwScore(int side)
{
   if (!DtwLoad()) return -1;
   double x[]; if (!MicroPath(side, x)) return -1;
   double d[]; int ix[]; ArrayResize(d, g_dtwN); ArrayResize(ix, g_dtwN);
   for (int i = 0; i < g_dtwN; i++) { d[i] = Dtw(x, i); ix[i] = i; }
   int k = MathMin(InpDtwK, g_dtwN); double bad = 0;
   for (int q = 0; q < k; q++) {                       // partial selection of the k smallest
      int b = q;
      for (int i = q + 1; i < g_dtwN; i++) if (d[i] < d[b]) b = i;
      double t = d[q]; d[q] = d[b]; d[b] = t; int ti = ix[q]; ix[q] = ix[b]; ix[b] = ti;
      bad += g_dtwL[ix[q]];
   }
   return bad / k;
}

// synthetic VPIN on the last 25,000 ticks: vpin = mean |up-down|/500 of 50 buckets, flow = last 10 buckets' (up-down)/(up+down) the trade's way
bool Vpin(int side, double &v, double &f)
{
   MqlTick tk[]; int n = CopyTicks(_Symbol, tk, COPY_TICKS_ALL, 0, 500 * 50 + 1);
   if (n < 500 * 50 + 1) return false;
   int prev = 0; double sumImb = 0; long upL = 0, dnL = 0;
   for (int b = 0; b < 50; b++) {
      int up = 0, dn = 0;
      for (int i = 0; i < 500; i++) {
         int k = 1 + b * 500 + i;
         double d = (tk[k].bid + tk[k].ask) - (tk[k - 1].bid + tk[k - 1].ask);
         int sg = d > 0 ? 1 : d < 0 ? -1 : prev;
         prev = sg;
         if (sg > 0) up++; else if (sg < 0) dn++;
      }
      sumImb += MathAbs(up - dn) / 500.0;
      if (b >= 40) { upL += up; dnL += dn; }
   }
   v = sumImb / 50.0;
   f = side * (double)(upL - dnL) / MathMax(1.0, (double)(upL + dnL));
   return true;
}

bool HmmLoad()
{
   if (g_hS != 0) return g_hS > 0;
   int h = FileOpen(InpHmmFile, FILE_READ | FILE_CSV | FILE_COMMON | FILE_ANSI, ',');
   if (h == INVALID_HANDLE) { PrintFormat("[MICRO] HMM file %s not found in Common Files - gate off", InpHmmFile); g_hS = -1; return false; }
   int S = (int)FileReadNumber(h); g_hTox = (int)FileReadNumber(h);
   for (int i = 0; i < 3; i++) g_hMu0[i] = FileReadNumber(h);
   for (int i = 0; i < 3; i++) g_hSd0[i] = FileReadNumber(h);
   ArrayResize(g_hPi, S); ArrayResize(g_hA, S * S); ArrayResize(g_hMu, S * 3); ArrayResize(g_hVar, S * 3); ArrayResize(g_hAl, S);
   for (int i = 0; i < S; i++) g_hPi[i] = FileReadNumber(h);
   for (int i = 0; i < S * S; i++) g_hA[i] = FileReadNumber(h);
   for (int i = 0; i < S * 3; i++) g_hMu[i] = FileReadNumber(h);
   for (int i = 0; i < S * 3; i++) g_hVar[i] = FileReadNumber(h);
   FileClose(h);
   g_hS = S;
   PrintFormat("[MICRO] HMM: %d states, toxic state %d", S, g_hTox);
   return true;
}

// features of the closed M15 candle at shift s: log return, log std of tick-to-tick mid changes, (fast-slow EMA)/ATR - scaled like the training
bool HmmFeat(int s, double &z[])
{
   if (g_hF == INVALID_HANDLE) {
      g_hF = iMA(_Symbol, PERIOD_M15, InpEmaFast, 0, MODE_EMA, PRICE_CLOSE); g_hSl = iMA(_Symbol, PERIOD_M15, InpEmaSlow, 0, MODE_EMA, PRICE_CLOSE);
      g_hAt = iATR(_Symbol, PERIOD_M15, 14);
   }
   datetime t0 = iTime(_Symbol, PERIOD_M15, s); if (t0 == 0) return false;
   double c = iClose(_Symbol, PERIOD_M15, s), c1 = iClose(_Symbol, PERIOD_M15, s + 1);
   if (c <= 0 || c1 <= 0) return false;
   MqlTick tk[]; int n = CopyTicksRange(_Symbol, tk, COPY_TICKS_ALL, (ulong)t0 * 1000, (ulong)(t0 + 900) * 1000 - 1);
   double sm = 0, s2 = 0; int cnt = 0;
   for (int i = 1; i < n; i++) { double d = (tk[i].bid + tk[i].ask - tk[i - 1].bid - tk[i - 1].ask) / 2.0; sm += d; s2 += d * d; cnt++; }
   double sdv = cnt > 1 ? MathSqrt(MathMax(s2 / cnt - (sm / cnt) * (sm / cnt), 0.0)) : 0.0;
   double atr = Buf(g_hAt, s), ef = Buf(g_hF, s), es = Buf(g_hSl, s);
   if (atr <= 0 || ef <= 0 || es <= 0) return false;
   double x[3]; x[0] = MathLog(c / c1); x[1] = MathLog(sdv + 1e-4); x[2] = (ef - es) / atr;
   ArrayResize(z, 3);
   for (int i = 0; i < 3; i++) z[i] = (x[i] - g_hMu0[i]) / g_hSd0[i];
   return true;
}

void HmmStep(const double &z[])
{
   int S = g_hS; double e[], a[]; ArrayResize(e, S); ArrayResize(a, S);
   double mx = -1e300;
   for (int k = 0; k < S; k++) {
      double le = 0;
      for (int i = 0; i < 3; i++) { double v = g_hVar[k * 3 + i], d = z[i] - g_hMu[k * 3 + i]; le += -0.5 * (MathLog(2 * M_PI * v) + d * d / v); }
      e[k] = le; mx = MathMax(mx, le);
   }
   double sum = 0;
   for (int k = 0; k < S; k++) {
      double pr = 0;
      if (!g_hOk) pr = g_hPi[k]; else for (int q = 0; q < S; q++) pr += g_hAl[q] * g_hA[q * S + k];
      a[k] = pr * MathExp(e[k] - mx); sum += a[k];
   }
   for (int k = 0; k < S; k++) g_hAl[k] = sum > 0 ? a[k] / sum : 1.0 / S;
   g_hOk = true;
}

// P(toxic state) after the last closed candle (-1 = no model); the filter catches up from the last candle it saw (300 candles warm-up)
double HmmToxic()
{
   if (!HmmLoad()) return -1;
   datetime last = iTime(_Symbol, PERIOD_M15, 1);
   if (last != g_hLast) {
      int from = g_hLast == 0 ? 300 : MathMin(300, iBarShift(_Symbol, PERIOD_M15, g_hLast) - 1);
      for (int s = from; s >= 1; s--) { double z[]; if (HmmFeat(s, z)) HmmStep(z); }
      g_hLast = last;
   }
   return g_hAl[g_hTox];
}
// ---------------------------------------------------------------- v1.39 ML gate: the triple-barrier stacked model (monitor/saad_view/mlx), features = MlxFeatures.mqh
// MQL5\Files\<InpMlDir> (Common Files as the fallback - the tester's agent sees only those): meta.json = the kept feature names (-> columns BY
// NAME), the StandardScaler, the LogisticRegression meta-learner (meta_coef 3 x 3n, meta_intercept 3, classes [-1, 0, 1]); base_<k>.onnx = the
// base classifiers exported with zipmap OFF (output 0 the label, output 1 the class probabilities [1,3] in the order of "classes"). At every
// M15 bar close: f = the features of the last closed candle -> keep + scale -> OnnxRun each base -> stacked in base order ->
// softmax(meta_coef * p + meta_intercept) = P(down), P(none), P(up). A BUY needs P(up) > InpMlThresh, a SELL P(down) > InpMlThresh.
int      g_mlKeep[]; double g_mlMean[], g_mlScale[], g_mlCoef[], g_mlB[];
int      g_mlNk = 0, g_mlNb = 0, g_mlIdxDn = -1, g_mlIdxUp = -1;
long     g_mlH[]; int g_mlOut[];           // per base model: the ONNX handle and its output form (2 label + [1,3] · 1 label + [3] · 3 [1,3] only · 4 [3] only)
datetime g_mlBarT = 0; bool g_mlOk = false; double g_mlUp = 0, g_mlDn = 0, g_mlNone = 0, g_mlBase[];
int      g_skipMl = 0, g_mlNoP = 0;

// a file of the model folder: MQL5\Files first, then Common Files
bool MlRead(const string rel, uchar &bytes[], string &where)
{
   for (int c = 0; c < 2; c++) {
      int common = c == 1 ? FILE_COMMON : 0;
      if (!FileIsExist(rel, common)) continue;
      int h = FileOpen(rel, FILE_READ | FILE_BIN | FILE_SHARE_READ | common);
      if (h == INVALID_HANDLE) continue;
      ArrayResize(bytes, (int)FileSize(h));
      FileReadArray(h, bytes, 0, ArraySize(bytes));
      FileClose(h);
      where = c == 1 ? "Common Files" : "MQL5 Files";
      if (ArraySize(bytes) > 0) return true;
   }
   return false;
}

// the text inside the JSON array that follows "key": [ ... ] (nested arrays included); "" when the key is missing
string MlJsonArr(const string js, const string key)
{
   int p = StringFind(js, "\"" + key + "\"");
   if (p < 0) return "";
   int a = StringFind(js, "[", p), depth = 0;
   if (a < 0) return "";
   for (int q = a; q < StringLen(js); q++) {
      ushort ch = StringGetCharacter(js, q);
      if (ch == '[') depth++;
      else if (ch == ']') { depth--; if (depth == 0) return StringSubstr(js, a + 1, q - a - 1); }
   }
   return "";
}

string MlTrim(string s) { StringTrimLeft(s); StringTrimRight(s); return s; }

// a JSON number, the exponent form included (json.dumps writes 1e-05)
double MlNum(const string s)
{
   int e = StringFind(s, "e"); if (e < 0) e = StringFind(s, "E");
   if (e < 0) return StringToDouble(s);
   return StringToDouble(StringSubstr(s, 0, e)) * MathPow(10.0, (double)StringToInteger(StringSubstr(s, e + 1)));
}

// a flat JSON array body -> numbers (count)
int MlJsonNums(const string body, double &out[])
{
   string parts[]; int n = StringSplit(body, ',', parts), k = 0;
   ArrayResize(out, 0);
   for (int i = 0; i < n; i++) { string s = MlTrim(parts[i]); if (s == "") continue; ArrayResize(out, k + 1); out[k++] = MlNum(s); }
   return k;
}

// a flat JSON array body of strings -> the names without their quotes (count)
int MlJsonStrs(const string body, string &out[])
{
   string parts[]; int n = StringSplit(body, ',', parts), k = 0;
   ArrayResize(out, 0);
   for (int i = 0; i < n; i++) {
      string s = MlTrim(parts[i]);
      if (s == "") continue;
      if (StringLen(s) >= 2 && StringGetCharacter(s, 0) == '"') s = StringSubstr(s, 1, StringLen(s) - 2);
      ArrayResize(out, k + 1); out[k++] = s;
   }
   return k;
}

// a JSON array of arrays -> one flat row-major array; returns the rows, ncol the columns (0 when ragged)
int MlJsonRows(const string body, double &flat[], int &ncol)
{
   ArrayResize(flat, 0); ncol = 0;
   int rows = 0, p = 0;
   while (true) {
      int a = StringFind(body, "[", p); if (a < 0) break;
      int b = StringFind(body, "]", a); if (b < 0) break;
      double v[]; int n = MlJsonNums(StringSubstr(body, a + 1, b - a - 1), v);
      if (rows == 0) ncol = n; else if (n != ncol) { ncol = 0; return rows; }
      int o = ArraySize(flat); ArrayResize(flat, o + n);
      for (int i = 0; i < n; i++) flat[o + i] = v[i];
      rows++; p = b + 1;
   }
   return rows;
}

// run base model b on the scaled features; p = its 3 class probabilities
bool MlRunBase(int b, const vectorf &xin, double &p[])
{
   matrixf x(1, (ulong)g_mlNk); x.Row(xin, 0);
   long lab[]; ArrayResize(lab, 1);
   matrixf p2(1, 3); vectorf p1(3);
   int form = g_mlOut[b]; bool ok = false;
   ArrayResize(p, 3);
   if (form == 2 || form == 3) {
      ok = form == 2 ? OnnxRun(g_mlH[b], ONNX_DEFAULT, x, lab, p2) : OnnxRun(g_mlH[b], ONNX_DEFAULT, x, p2);
      if (ok) for (int k = 0; k < 3; k++) p[k] = p2[0][k];
   } else {
      ok = form == 1 ? OnnxRun(g_mlH[b], ONNX_DEFAULT, x, lab, p1) : OnnxRun(g_mlH[b], ONNX_DEFAULT, x, p1);
      if (ok) for (int k = 0; k < 3; k++) p[k] = p1[k];
   }
   return ok;
}

// which output form base model b answers to (a zero vector is run through each form); 0 = none worked
int MlProbe(int b)
{
   int nout = (int)OnnxGetOutputCount(g_mlH[b]);
   vectorf x((ulong)g_mlNk); x.Fill(0);
   double p[];
   ulong s1[] = {1};
   ulong s13[] = {1, 3};
   ulong s3[] = {3};
   int forms[4], nf = 0;
   if (nout == 2) { forms[nf++] = 2; forms[nf++] = 1; } else if (nout == 1) { forms[nf++] = 3; forms[nf++] = 4; } else return 0;
   for (int q = 0; q < nf; q++) {
      int form = forms[q], pi = nout == 2 ? 1 : 0;
      if (nout == 2) OnnxSetOutputShape(g_mlH[b], 0, s1);
      if (form == 2 || form == 3) OnnxSetOutputShape(g_mlH[b], pi, s13); else OnnxSetOutputShape(g_mlH[b], pi, s3);
      ResetLastError();
      g_mlOut[b] = form;
      if (MlRunBase(b, x, p)) return form;
      PrintFormat("[ML] base_%d: output form %d refused (error %d)", b + 1, form, GetLastError());
   }
   return 0;
}

// load meta.json and the base models; false = something is missing (OnInit fails loudly)
bool MlInit()
{
   uchar js[]; string where = "";
   if (!MlRead(InpMlDir + "\\meta.json", js, where)) { PrintFormat("[ML] %s\\meta.json: not in MQL5\\Files nor in Common Files", InpMlDir); return false; }
   string j = CharArrayToString(js, 0, WHOLE_ARRAY, CP_UTF8);
   string kept[]; g_mlNk = MlJsonStrs(MlJsonArr(j, "kept"), kept);
   if (g_mlNk <= 0) { Print("[ML] meta.json: no \"kept\" feature list"); return false; }
   ArrayResize(g_mlKeep, g_mlNk);
   for (int k = 0; k < g_mlNk; k++) { g_mlKeep[k] = MlxIndex(kept[k]); if (g_mlKeep[k] < 0) { PrintFormat("[ML] meta.json: unknown feature \"%s\"", kept[k]); return false; } }
   if (MlJsonNums(MlJsonArr(j, "mean"), g_mlMean) != g_mlNk || MlJsonNums(MlJsonArr(j, "scale"), g_mlScale) != g_mlNk) { Print("[ML] meta.json: scaler mean / scale do not match the kept features"); return false; }
   string bn[]; g_mlNb = MlJsonStrs(MlJsonArr(j, "base_names"), bn);
   int ncol = 0, nrow = MlJsonRows(MlJsonArr(j, "meta_coef"), g_mlCoef, ncol), nb_ = MlJsonNums(MlJsonArr(j, "meta_intercept"), g_mlB);
   if (g_mlNb <= 0 || nrow != 3 || ncol != 3 * g_mlNb || nb_ != 3) { PrintFormat("[ML] meta.json: meta_coef %d x %d, meta_intercept %d, base models %d - expected 3 x %d and 3", nrow, ncol, nb_, g_mlNb, 3 * g_mlNb); return false; }
   double cls[]; int nc = MlJsonNums(MlJsonArr(j, "classes"), cls);
   g_mlIdxDn = -1; g_mlIdxUp = -1;
   if (nc == 3) for (int k = 0; k < 3; k++) { if (cls[k] == -1) g_mlIdxDn = k; if (cls[k] == 1) g_mlIdxUp = k; }
   if (g_mlIdxDn < 0 || g_mlIdxUp < 0) { Print("[ML] meta.json: classes must be [-1, 0, 1]"); return false; }
   ArrayResize(g_mlH, g_mlNb); ArrayResize(g_mlOut, g_mlNb); ArrayResize(g_mlBase, 3 * g_mlNb);
   for (int b = 0; b < g_mlNb; b++) g_mlH[b] = INVALID_HANDLE;
   for (int b = 0; b < g_mlNb; b++) {
      string fn = StringFormat("%s\\base_%d.onnx", InpMlDir, b + 1);
      uchar bytes[];
      if (!MlRead(fn, bytes, where)) { PrintFormat("[ML] %s: not found", fn); return false; }
      g_mlH[b] = OnnxCreateFromBuffer(bytes, ONNX_DEFAULT);
      if (g_mlH[b] == INVALID_HANDLE) { PrintFormat("[ML] %s: OnnxCreateFromBuffer failed (error %d)", fn, GetLastError()); return false; }
      ulong shp[] = {1, 1}; shp[1] = (ulong)g_mlNk;
      if (!OnnxSetInputShape(g_mlH[b], 0, shp)) { PrintFormat("[ML] %s: OnnxSetInputShape [1,%d] failed (error %d)", fn, g_mlNk, GetLastError()); return false; }
      g_mlOut[b] = MlProbe(b);
      if (g_mlOut[b] == 0) { PrintFormat("[ML] %s: no usable output form - export it with zipmap off (label + probabilities [1,3])", fn); return false; }
      PrintFormat("[ML] %s = %s (%s, %d bytes): %d inputs, %d outputs, form %d", fn, bn[b], where, ArraySize(bytes), (int)OnnxGetInputCount(g_mlH[b]), (int)OnnxGetOutputCount(g_mlH[b]), g_mlOut[b]);
   }
   if (!MlxHandles(_Symbol)) { Print("[ML] MlxFeatures: the indicator handles could not be created"); return false; }
   PrintFormat("[ML] v1.39 gate %s: %d of %d features kept, %d base models, threshold %.2f, model folder %s (%s)", InpMlFilter ? "ON" : "logging only", g_mlNk, MLX_N, g_mlNb, InpMlThresh, InpMlDir, where);
   return true;
}

void MlRelease()
{
   for (int b = 0; b < ArraySize(g_mlH); b++) if (g_mlH[b] != INVALID_HANDLE) { OnnxRelease(g_mlH[b]); g_mlH[b] = INVALID_HANDLE; }
   MlxRelease();
}

// the model's verdict for the last closed M15 candle (cached per candle): g_mlUp / g_mlDn / g_mlNone. false = no features yet or a model failed
bool MlBar()
{
   datetime t1 = iTime(_Symbol, PERIOD_M15, 1);
   if (t1 == 0) return false;
   if (t1 == g_mlBarT) return g_mlOk;
   double f[];
   if (MlxFeatures(_Symbol, 1, f, (int)SymbolInfoInteger(_Symbol, SYMBOL_SPREAD)) != MLX_N) return false;   // not ready: again on the next tick
   g_mlBarT = t1; g_mlOk = false;
   vectorf x((ulong)g_mlNk);
   for (int k = 0; k < g_mlNk; k++) {                            // sklearn StandardScaler on float32 rows: two float32 roundings, not one double step
      float xs = (float)((double)(float)f[g_mlKeep[k]] - g_mlMean[k]);
      x[k] = (float)((double)xs / (g_mlScale[k] != 0 ? g_mlScale[k] : 1.0));
   }
   double p[];
   for (int b = 0; b < g_mlNb; b++) {
      if (!MlRunBase(b, x, p)) { PrintFormat("[ML] base_%d: OnnxRun failed (error %d)", b + 1, GetLastError()); return false; }
      for (int k = 0; k < 3; k++) g_mlBase[3 * b + k] = p[k];
   }
   double z[3], pr[3], mx = -DBL_MAX, sum = 0; int nf = 3 * g_mlNb;
   for (int c = 0; c < 3; c++) { z[c] = g_mlB[c]; for (int q = 0; q < nf; q++) z[c] += g_mlCoef[c * nf + q] * g_mlBase[q]; mx = MathMax(mx, z[c]); }
   for (int c = 0; c < 3; c++) { pr[c] = MathExp(z[c] - mx); sum += pr[c]; }
   for (int c = 0; c < 3; c++) pr[c] /= sum;
   g_mlDn = pr[g_mlIdxDn]; g_mlUp = pr[g_mlIdxUp]; g_mlNone = 1.0 - g_mlDn - g_mlUp; g_mlOk = true;
   if (InpMlLog) {                                             // the parity row: Common Files mlx_probs_<symbol>.csv
      int h = FileOpen("mlx_probs_" + _Symbol + ".csv", FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON | FILE_SHARE_READ);
      if (h != INVALID_HANDLE) {
         if (FileSize(h) == 0) {
            string head = "time,bar,p_down,p_none,p_up";
            for (int b = 0; b < g_mlNb; b++) head += StringFormat(",b%d_c0,b%d_c1,b%d_c2", b + 1, b + 1, b + 1);
            FileWriteString(h, head + "\r\n");
         }
         FileSeek(h, 0, SEEK_END);
         string row = StringFormat("%s,%s,%.6f,%.6f,%.6f", IntegerToString((long)t1), TimeToString(t1, TIME_DATE | TIME_MINUTES), g_mlDn, g_mlNone, g_mlUp);
         for (int q = 0; q < nf; q++) row += StringFormat(",%.6f", g_mlBase[q]);
         FileWriteString(h, row + "\r\n");
         FileClose(h);
      }
   }
   return true;
}
double Ema(int which, int s) { return Buf(which == 9 ? hFast : hSlow, s); }
bool   TrailOn(int side) { return InpTrail && (InpTrailSide == 2 || (side > 0 && InpTrailSide == 0) || (side < 0 && InpTrailSide == 1)); }

int g_hEmas = INVALID_HANDLE;
void EmasShow()   // v1.22: same candles and periods the EA trades on, so the lines are exactly its lines
{
   if (!InpShowEmas || (MQLInfoInteger(MQL_TESTER) && !MQLInfoInteger(MQL_VISUAL_MODE))) return;
   if (ChartIndicatorGet(0, 0, "SaadEMAs") != INVALID_HANDLE) return;   // already on the chart
   g_hEmas = iCustom(_Symbol, PERIOD_CURRENT, "::Indicators\\SaadEMAs.ex5", PERIOD_CURRENT, InpEmaFast, InpEmaSlow);
   if (g_hEmas == INVALID_HANDLE || !ChartIndicatorAdd(0, 0, g_hEmas)) PrintFormat("[SAAD] could not draw the EMAs (error %d)", GetLastError());
}

int OnInit()
{
   EmasShow();
   hFast = iMA(_Symbol, PERIOD_CURRENT, InpEmaFast, 0, MODE_EMA, PRICE_CLOSE);
   hSlow = iMA(_Symbol, PERIOD_CURRENT, InpEmaSlow, 0, MODE_EMA, PRICE_CLOSE);
   hAtr  = iATR(_Symbol, PERIOD_CURRENT, 14);
   if (InpExport) hAdxX = iADX(_Symbol, PERIOD_CURRENT, InpAdxPeriod);
   if (InpDexStopMethod == 2) {
      hDexAtr = iATR(_Symbol, PERIOD_M15, 14);
      if (hDexAtr == INVALID_HANDLE) return INIT_FAILED;
   }
   if (InpAdxMin > 0 || InpXAdxExit > 0) { hAdx = iADX(_Symbol, PERIOD_CURRENT, InpAdxPeriod); if (hAdx == INVALID_HANDLE) return INIT_FAILED; }   // v1.24
   if (InpHtfMin > 0) {
      g_htf = InpHtfMin == 15 ? PERIOD_M15 : InpHtfMin == 30 ? PERIOD_M30 : InpHtfMin == 60 ? PERIOD_H1 : InpHtfMin == 240 ? PERIOD_H4 : PERIOD_M15;
      hHtf = iMA(_Symbol, g_htf, InpHtfEma, 0, MODE_EMA, PRICE_CLOSE);
      if (hHtf == INVALID_HANDLE) return INIT_FAILED;
   }
   if (hFast == INVALID_HANDLE || hSlow == INVALID_HANDLE || hAtr == INVALID_HANDLE) return INIT_FAILED;
   if ((InpMlFilter || InpMlLog) && !MlInit()) { Print("[ML] v1.39: the ML gate could not start - fix the model folder or switch InpMlFilter / InpMlLog off"); return INIT_FAILED; }
   trade.SetExpertMagicNumber(InpMagicNumber);
   if (MQLInfoInteger(MQL_TESTER) && !MQLInfoInteger(MQL_VISUAL_MODE)) trade.LogLevel(LOG_LEVEL_ERRORS);   // v1.12: agent logs were 381-866 MB
   PrintFormat("[SAAD-15min] v1.27 %s | stops level %d pts, freeze %d pts, spread now %d pts | SL %.0f pips, max risk $%.2f, ER %.2f/%d, hours %d-%d, trail %s N%d ride %s, maxPos %d",
               _Symbol, (int)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL), (int)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_FREEZE_LEVEL),
               (int)SymbolInfoInteger(_Symbol, SYMBOL_SPREAD), InpSlPips, InpMaxRiskUsd, InpChopEr, InpChopErLook, InpSessFrom, InpSessTo,
               InpTrail ? "on" : "off", InpTrailN, InpRide ? "on" : "off", InpMaxPos);
   datetime e = SessionEnd(TimeCurrent());
   PrintFormat("[SAAD] day close for %s: %s (no new trades %d min before; losers shut %d min before)", _Symbol,
               e == 0 ? "none found (no daily break)" : TimeToString(e), InpNoNewMins, InpCloseLossMins);
   return INIT_SUCCEEDED;
}

// v1.24: the optimizer's score (OptimizationCriterion 6 = "Custom max"), as in Saad_strategy_1min. Tester only - never runs live.
int g_posN = 0, g_posW = 0;
void PositionStats()                      // whole trades: a position's TP1 partial + its rest = one trade
{
   g_posN = 0; g_posW = 0;
   if (!HistorySelect(0, TimeCurrent() + 86400)) return;
   ulong ids[]; double pn[];
   int nd = HistoryDealsTotal();
   for (int d = 0; d < nd; d++) {
      ulong tk = HistoryDealGetTicket(d);
      if (HistoryDealGetInteger(tk, DEAL_MAGIC) != InpMagicNumber) continue;
      ulong pid = (ulong)HistoryDealGetInteger(tk, DEAL_POSITION_ID);
      double v = HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_COMMISSION) + HistoryDealGetDouble(tk, DEAL_SWAP);
      int k = -1;
      for (int j = ArraySize(ids) - 1; j >= 0; j--) if (ids[j] == pid) { k = j; break; }
      if (k < 0) { k = ArraySize(ids); ArrayResize(ids, k + 1); ArrayResize(pn, k + 1); ids[k] = pid; pn[k] = 0; }
      pn[k] += v;
   }
   g_posN = ArraySize(ids);
   for (int j = 0; j < g_posN; j++) if (pn[j] > 0) g_posW++;
}

double WorstMonth()                       // the worst calendar month's net (a month without trades = 0)
{
   if (!HistorySelect(0, TimeCurrent() + 86400)) return 0;
   double m[]; int k0 = -1;
   int nd = HistoryDealsTotal();
   for (int d = 0; d < nd; d++) {
      ulong tk = HistoryDealGetTicket(d);
      if (HistoryDealGetInteger(tk, DEAL_MAGIC) != InpMagicNumber) continue;
      MqlDateTime t; TimeToStruct((datetime)HistoryDealGetInteger(tk, DEAL_TIME), t);
      int k = t.year * 12 + t.mon;
      if (k0 < 0) k0 = k;
      int i = k - k0;
      if (i < 0) continue;
      if (i >= ArraySize(m)) { int o = ArraySize(m); ArrayResize(m, i + 1); for (int j = o; j <= i; j++) m[j] = 0; }
      m[i] += HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_COMMISSION) + HistoryDealGetDouble(tk, DEAL_SWAP);
   }
   if (ArraySize(m) == 0) return -1e9;
   double w = m[0];
   for (int i = 1; i < ArraySize(m); i++) w = MathMin(w, m[i]);
   return w;
}

double OnTester()
{
   double net = TesterStatistics(STAT_PROFIT), dd = TesterStatistics(STAT_EQUITY_DD), n = TesterStatistics(STAT_TRADES);
   if (InpOptScore == 4) { PositionStats(); return g_posN > 0 ? 100.0 * g_posW / g_posN : 0; }
   if (InpOptScore == 5) { PositionStats(); return g_posN < InpOptMinTrades ? 0 : TesterStatistics(STAT_PROFIT_FACTOR); }
   if (InpOptScore == 3) {
      if (n < InpOptMinTrades) return -1e9 + n;
      return WorstMonth() + 0.05 * net;
   }
   if (InpOptScore == 2) {
      PositionStats();
      if (g_posN < InpOptMinTrades) return -1e9 + g_posN;
      if (net <= 0) return net / 1000.0 - 100.0;
      return 100.0 * g_posW / g_posN;
   }
   if (n < InpOptMinTrades) return -1e9 + n;
   if (net <= 0) return net / 1000.0;
   return net / MathMax(dd, 1.0);
}

void OnDeinit(const int reason)
{
   ExClose();
   if (reason != REASON_CHARTCHANGE && reason != REASON_PARAMETERS) ChartIndicatorDelete(0, 0, "SaadEMAs");
   if (hDexAtr != INVALID_HANDLE) IndicatorRelease(hDexAtr);
   MlRelease();   // v1.39
   if (InpMlFilter) PrintFormat("[SAAD] v1.39 ML gate: %d entries skipped (P not above %.2f), %d without a probability", g_skipMl, InpMlThresh, g_mlNoP);
   if (InpAdxMin > 0 || InpAtrMinUsd > 0 || InpAtrMaxUsd > 0) PrintFormat("[SAAD] v1.24 gates: ADX %d, volatility %d", g_skipAdx, g_skipVol);
   PrintFormat("[SAAD] chart-test: stand-aside ghosts %d, unticked-box skips %d", g_ghosts, g_bandSkips);
   PrintFormat("[SAAD] v1.12: refused stop changes %d | no dip %d, no sweep %d, min-lot too risky %d, day loss stops %d, partial closes %d", g_modFails, g_skipDip, g_skipSweep, g_skipMinLot, g_dayLossStop, g_partials);
   PrintFormat("[SAAD] CTC breakevens %d | day close: setups dropped %d, losing trades shut %d", g_ctc, g_skipClose, g_closeLoss);
   PrintFormat("[SAAD] setups %d, entries %d | skipped: no break %d, gap %d, risk %d, no support %d, choppy %d, filters %d, busy %d, day guard %d | rides %d, lock refused %d",
               g_setups, g_entries, g_skipBreak, g_skipGap, g_skipRisk, g_skipSup, g_chop, g_filtered, g_busy, g_dayStop, g_rides, g_lockFail);
}

//--- ① shape of closed bar s: +1 bullish, -1 bearish, 2 pin whose side the EMA decides, 0 none
int g_kind = 0;   // 1 pin, 2 hammer/star, 3 marubozu
int Shape(int s)
{
   g_kind = 0;
   double o = iOpen(_Symbol, PERIOD_CURRENT, s), c = iClose(_Symbol, PERIOD_CURRENT, s);
   double h = iHigh(_Symbol, PERIOD_CURRENT, s), l = iLow(_Symbol, PERIOD_CURRENT, s);
   double rng = h - l;
   if (rng <= 0) return 0;
   if (InpMinRangeAtr > 0 && rng < InpMinRangeAtr * Buf(hAtr, s)) return 0;
   double body = MathAbs(c - o), up = h - MathMax(o, c), lo = MathMin(o, c) - l;
   bool pinBull = body <= InpBodyMax * rng && lo >= InpWickMin * rng && up <= InpNoseMax * rng;
   bool pinBear = body <= InpBodyMax * rng && up >= InpWickMin * rng && lo <= InpNoseMax * rng;
   bool isPin = pinBull || pinBear;
   bool hamBull = !isPin && lo >= InpHamRatio * body && lo > 0 && up <= InpHamNose * rng;
   bool hamBear = !isPin && up >= InpHamRatio * body && up > 0 && lo <= InpHamNose * rng;
   bool maru = !isPin && !hamBull && !hamBear && body >= InpMaruBody * rng;
   if (isPin) {
      if (!InpUsePin) return 0;
      g_kind = 1;
      if (!InpPinDir) return 2;
      if (InpPinColor && (pinBull ? c < o : c > o)) return 0;   // body against the trade's direction
      return pinBull ? +1 : -1;
   }
   if (hamBull) { if (!InpHammer) return 0; g_kind = 2; return +1; }
   if (hamBear) { if (!InpStar)   return 0; g_kind = 2; return -1; }
   if (maru)    { if (!InpMarubozu) return 0; g_kind = 3; return c > o ? +1 : -1; }
   return 0;
}

bool OnLine(int s, double e, int side)
{
   double o = iOpen(_Symbol, PERIOD_CURRENT, s), c = iClose(_Symbol, PERIOD_CURRENT, s);
   double h = iHigh(_Symbol, PERIOD_CURRENT, s), l = iLow(_Symbol, PERIOD_CURRENT, s);
   double tol = InpTouchPips * Pip();
   if (e <= 0) return false;
   if (InpTouchMode == 0) return l - tol <= e && h + tol >= e;
   return side > 0 ? (l - tol <= e && MathMin(o, c) >= e) : (h + tol >= e && MathMax(o, c) <= e);
}

// the most recent confirmed swing low below `below`
double LastSupport(double below)
{
   int p = InpSwingPivot;
   for (int i = 1 + p; i < 1 + p + InpSwingLook; i++) {
      double l = iLow(_Symbol, PERIOD_CURRENT, i);
      if (l <= 0) break;
      if (l >= below) continue;
      bool piv = true;
      for (int k = 1; k <= p && piv; k++)
         if (iLow(_Symbol, PERIOD_CURRENT, i - k) <= l || iLow(_Symbol, PERIOD_CURRENT, i + k) < l) piv = false;
      if (piv) return l;
   }
   return 0.0;
}

// the most recent confirmed swing high above `above` (the "next liquidity" for a LONG)
double LastResistance(double above)
{
   int p = InpSwingPivot;
   for (int i = 1 + p; i < 1 + p + InpSwingLook; i++) {
      double h = iHigh(_Symbol, PERIOD_CURRENT, i);
      if (h <= 0) break;
      if (h <= above) continue;
      bool piv = true;
      for (int k = 1; k <= p && piv; k++)
         if (iHigh(_Symbol, PERIOD_CURRENT, i - k) >= h || iHigh(_Symbol, PERIOD_CURRENT, i + k) > h) piv = false;
      if (piv) return h;
   }
   return 0.0;
}

// v1.37: efficiency ratio of the last n closed candles (the same formula as Choppy)
double ErNow(int n)
{
   double net = MathAbs(iClose(_Symbol, PERIOD_CURRENT, 1) - iClose(_Symbol, PERIOD_CURRENT, n + 1));
   double path = 0;
   for (int i = 1; i <= n; i++)
      path += MathAbs(iClose(_Symbol, PERIOD_CURRENT, i) - iClose(_Symbol, PERIOD_CURRENT, i + 1));
   return path > 0 ? net / path : 0;
}

bool Choppy()
{
   if (InpChopEr <= 0) return false;
   double net = MathAbs(iClose(_Symbol, PERIOD_CURRENT, 1) - iClose(_Symbol, PERIOD_CURRENT, InpChopErLook + 1));
   double path = 0;
   for (int i = 1; i <= InpChopErLook; i++)
      path += MathAbs(iClose(_Symbol, PERIOD_CURRENT, i) - iClose(_Symbol, PERIOD_CURRENT, i + 1));
   return path <= 0 || net / path < InpChopEr;
}


//--- the day's close, from the broker's trading sessions for this symbol (covers the Friday close too)
datetime SessionEnd(datetime now)
{
   MqlDateTime d; TimeToStruct(now, d);
   long sec = d.hour * 3600 + d.min * 60 + d.sec;
   datetime day0 = now - (datetime)sec;
   datetime from, to;
   for (uint k = 0; k < 10; k++) {
      if (!SymbolInfoSessionTrade(_Symbol, (ENUM_DAY_OF_WEEK)d.day_of_week, k, from, to)) break;
      long f = (long)from % 86400, t = (long)to; if (t > 86400) t = t % 86400; if (t == 0) t = 86400;
      if (sec >= f && sec < t) {
         // a session running to 24:00 that the next day continues at 00:00 is not a close
         if (t == 86400) {
            datetime f2, t2; MqlDateTime n; TimeToStruct(day0 + 86400, n);
            if (SymbolInfoSessionTrade(_Symbol, (ENUM_DAY_OF_WEEK)n.day_of_week, 0, f2, t2) && (long)f2 % 86400 == 0) return 0;
         }
         return day0 + (datetime)t;
      }
   }
   return 0;
}
int MinsToClose() { datetime e = SessionEnd(TimeCurrent()); return e == 0 ? 100000 : (int)((e - TimeCurrent()) / 60); }

//--- chart labels (like the TradingView indicator). Plain text: MT5 shows no emoji.
int      g_obj = 0, g_num = 0;
string   g_pDesc = "";            // the waiting setup, for its labels
datetime g_pTime = 0;
bool Drawing() { return InpDraw && (!MQLInfoInteger(MQL_TESTER) || MQLInfoInteger(MQL_VISUAL_MODE)); }
string ObjName() { return StringFormat("SAAD_%d", g_obj++); }
bool LogOn() { return InpLog && (!MQLInfoInteger(MQL_TESTER) || MQLInfoInteger(MQL_VISUAL_MODE) || InpVerbose); }
void Log(string msg) { if (LogOn()) Print("[SAAD-15min] ", msg); }
string Ts(datetime t) { return t == 0 ? "" : TimeToString(t, TIME_DATE | TIME_SECONDS); }
string Px(double v) { return v == 0 ? "" : DoubleToString(v, _Digits); }
//--- VIEWER: the export (one line per closed candle; one line per decision). Tab-separated, server time.
int g_exB = INVALID_HANDLE, g_exE = INVALID_HANDLE;
void ExOpen()
{
   if (!InpExport || g_exB != INVALID_HANDLE) return;
   g_exB = FileOpen(StringFormat("saadview_%s_bars.csv", InpExportTag), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   g_exE = FileOpen(StringFormat("saadview_%s_events.csv", InpExportTag), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if (g_exB != INVALID_HANDLE) FileWriteString(g_exB, "time\topen\thigh\tlow\tclose\tema_fast\tema_slow\tadx\tatr\r\n");
   if (g_exE != INVALID_HANDLE) FileWriteString(g_exE, "type\ttime\tside\tprice\tsl\tv1\tv2\tref\tnum\ttext\r\n");
}
void ExBar()
{
   if (!InpExport) return;
   ExOpen();
   if (g_exB == INVALID_HANDLE) return;
   double a[1]; double adx = hAdxX != INVALID_HANDLE && CopyBuffer(hAdxX, 0, 1, 1, a) == 1 ? a[0] : 0;
   FileWriteString(g_exB, StringFormat("%s\t%s\t%s\t%s\t%s\t%.3f\t%.3f\t%.2f\t%.3f\r\n", TimeToString(iTime(_Symbol, PERIOD_CURRENT, 1), TIME_DATE | TIME_MINUTES),
                   Px(iOpen(_Symbol, PERIOD_CURRENT, 1)), Px(iHigh(_Symbol, PERIOD_CURRENT, 1)), Px(iLow(_Symbol, PERIOD_CURRENT, 1)), Px(iClose(_Symbol, PERIOD_CURRENT, 1)),
                   Buf(hFast, 1), Buf(hSlow, 1), adx, Buf(hAtr, 1)));
}
void EV(string type, datetime tm, int side, double price, double sl, double v1, double v2, datetime ref, int num, string txt)
{
   if (!InpExport) return;
   ExOpen();
   if (g_exE == INVALID_HANDLE) return;
   StringReplace(txt, "\t", " "); StringReplace(txt, "\r", " "); StringReplace(txt, "\n", " ");
   FileWriteString(g_exE, StringFormat("%s\t%s\t%d\t%s\t%s\t%.4f\t%.4f\t%s\t%d\t%s\r\n", type, TimeToString(tm, TIME_DATE | TIME_SECONDS), side, Px(price), Px(sl),
                   v1, v2, ref > 0 ? TimeToString(ref, TIME_DATE | TIME_MINUTES) : "", num, txt));
}
int g_exM = INVALID_HANDLE;
datetime g_exMLast = 0;
int g_exMSpr = 0;
// every closed 1-minute candle (bid OHLC) + the spread at its first tick and the bar's own spread (points)
void ExM1()
{
   if (!InpExport || !InpExportM1) return;
   datetime m = iTime(_Symbol, PERIOD_M1, 0);
   if (m == g_exMLast) return;
   if (g_exM == INVALID_HANDLE) {
      g_exM = FileOpen(StringFormat("saadview_%s_m1.csv", InpExportTag), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
      if (g_exM != INVALID_HANDLE) FileWriteString(g_exM, "time\topen\thigh\tlow\tclose\tspread_open\tspread_bar\r\n");
   }
   if (g_exMLast > 0 && g_exM != INVALID_HANDLE)
      FileWriteString(g_exM, StringFormat("%s\t%s\t%s\t%s\t%s\t%d\t%d\r\n", TimeToString(iTime(_Symbol, PERIOD_M1, 1), TIME_DATE | TIME_MINUTES),
                      Px(iOpen(_Symbol, PERIOD_M1, 1)), Px(iHigh(_Symbol, PERIOD_M1, 1)), Px(iLow(_Symbol, PERIOD_M1, 1)), Px(iClose(_Symbol, PERIOD_M1, 1)),
                      g_exMSpr, (int)iSpread(_Symbol, PERIOD_M1, 1)));
   g_exMLast = m;
   g_exMSpr = (int)MathRound((SymbolInfoDouble(_Symbol, SYMBOL_ASK) - SymbolInfoDouble(_Symbol, SYMBOL_BID)) / _Point);
}
void ExClose()
{
   if (g_exB != INVALID_HANDLE) { FileClose(g_exB); g_exB = INVALID_HANDLE; }
   if (g_exE != INVALID_HANDLE) { FileClose(g_exE); g_exE = INVALID_HANDLE; }
   if (g_exM != INVALID_HANDLE) { FileClose(g_exM); g_exM = INVALID_HANDLE; }
}
// one row per closed trade: Common\Files\Saad15_trades_<symbol>_<magic>[_tester].csv
void CsvRow(string row)
{
   if (!InpLogCsv || (MQLInfoInteger(MQL_TESTER) && !MQLInfoInteger(MQL_VISUAL_MODE))) return;
   string fn = StringFormat("Saad15_trades_%s_%d%s.csv", _Symbol, InpMagicNumber, MQLInfoInteger(MQL_TESTER) ? "_tester" : "");
   int h = FileOpen(fn, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON | FILE_SHARE_READ);
   if (h == INVALID_HANDLE) { Print("[SAAD-15min] cannot write ", fn, " error ", GetLastError()); return; }
   if (FileSize(h) == 0)
      FileWriteString(h, "num,symbol,side,setup,entry_time,entry,sl_initial,risk_usd,tp1_rule,tp1_time,tp_levels,ctc_time,"
                         "sl_moves,best_price,sl_final,exit_time,exit,exit_reason,profit,commission,swap,net\r\n");
   FileSeek(h, 0, SEEK_END);
   FileWriteString(h, row + "\r\n");
   FileClose(h);
}
void DText(datetime t, double price, string txt, color c, int size = 8, ENUM_ANCHOR_POINT anc = ANCHOR_LEFT_LOWER, string tip = "")
{
   if (!Drawing()) return;
   string n = ObjName();
   ObjectCreate(0, n, OBJ_TEXT, 0, t, price);
   ObjectSetString(0, n, OBJPROP_TEXT, txt);
   ObjectSetString(0, n, OBJPROP_FONT, "Arial");
   ObjectSetInteger(0, n, OBJPROP_FONTSIZE, size);
   ObjectSetInteger(0, n, OBJPROP_COLOR, c);
   ObjectSetInteger(0, n, OBJPROP_ANCHOR, anc);
   ObjectSetString(0, n, OBJPROP_TOOLTIP, tip == "" ? txt : tip);
   ObjectSetInteger(0, n, OBJPROP_SELECTABLE, false);
}
void DLine(datetime t1, double p1, datetime t2, double p2, color c, ENUM_LINE_STYLE st = STYLE_SOLID, int w = 1, string tip = "")
{
   if (!Drawing()) return;
   string n = ObjName();
   ObjectCreate(0, n, OBJ_TREND, 0, t1, p1, t2, p2);
   ObjectSetInteger(0, n, OBJPROP_COLOR, c);
   ObjectSetInteger(0, n, OBJPROP_STYLE, st);
   ObjectSetInteger(0, n, OBJPROP_WIDTH, w);
   ObjectSetInteger(0, n, OBJPROP_RAY_RIGHT, false);
   ObjectSetInteger(0, n, OBJPROP_SELECTABLE, false);
   if (tip != "") ObjectSetString(0, n, OBJPROP_TOOLTIP, tip);
}
void DBox(datetime t1, double p1, datetime t2, double p2, color c)
{
   if (!Drawing()) return;
   string n = ObjName();
   ObjectCreate(0, n, OBJ_RECTANGLE, 0, t1, p1, t2, p2);
   ObjectSetInteger(0, n, OBJPROP_COLOR, c);
   ObjectSetInteger(0, n, OBJPROP_FILL, false);
   ObjectSetInteger(0, n, OBJPROP_WIDTH, 2);
   ObjectSetInteger(0, n, OBJPROP_BACK, true);
   ObjectSetInteger(0, n, OBJPROP_SELECTABLE, false);
}
void DArrow(datetime t, double price, int side)
{
   if (!Drawing()) return;
   string n = ObjName();
   ObjectCreate(0, n, side > 0 ? OBJ_ARROW_BUY : OBJ_ARROW_SELL, 0, t, price);
   ObjectSetInteger(0, n, OBJPROP_COLOR, side > 0 ? InpLongColor : InpShortColor);
   ObjectSetInteger(0, n, OBJPROP_WIDTH, 2);
   ObjectSetInteger(0, n, OBJPROP_SELECTABLE, false);
}
// a label placed `lvl` x ATR away from the candle (above when up=true) with an arrow pointing back to (t, price)
void Callout(datetime t, double price, bool up, double lvl, string txt, color c, int size = 9, string tip = "")
{
   if (!Drawing()) return;
   double a = Buf(hAtr, 1); if (a <= 0) a = 10 * Pip();
   double ty = up ? price + lvl * a : price - lvl * a;
   string n = ObjName();
   ObjectCreate(0, n, OBJ_ARROWED_LINE, 0, t, ty, t, price);
   ObjectSetInteger(0, n, OBJPROP_COLOR, c);
   ObjectSetInteger(0, n, OBJPROP_WIDTH, 1);
   ObjectSetInteger(0, n, OBJPROP_SELECTABLE, false);
   ObjectSetInteger(0, n, OBJPROP_BACK, true);
   DText(t, ty, txt, c, size, up ? ANCHOR_LOWER : ANCHOR_UPPER, tip);
}
// a skipped setup: grey note under (long) / over (short) its candle
// ---- v1.40 skip log: a skipped entry is followed as a virtual trade (its entry price, stop and TP at the moment of the skip) until TP, stop or 72 h,
// then one CSV row says what the filter cost or saved. Setup-level skips (no entry price yet) are written at once with outcome "setup never triggered".
struct Virt { datetime t; int side; double en, sl, tp, best, worst; string why; };
Virt     g_virt[];
double   g_vEn = 0, g_vSl = 0, g_vTp = 0;    // the entry DoEntry is deciding about (set at its start, cleared when an order is sent)
string SkipFile() { return StringFormat("Saad15_skips_%s_%d%s.csv", _Symbol, InpMagicNumber, MQLInfoInteger(MQL_TESTER) ? "_tester" : ""); }
void SkipRow(string row)
{
   if (!InpSkipLog || (MQLInfoInteger(MQL_TESTER) && !MQLInfoInteger(MQL_VISUAL_MODE))) return;
   int h = FileOpen(SkipFile(), FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON | FILE_SHARE_READ);
   if (h == INVALID_HANDLE) { Print("[SAAD-15min] cannot write ", SkipFile(), " error ", GetLastError()); return; }
   if (FileSize(h) == 0)
      FileWriteString(h, "skip_time,side,reason,setup,entry,sl,tp,outcome,exit_time,exit,pnl_usd,hold_min,best_usd,worst_usd,lots\r\n");
   FileSeek(h, 0, SEEK_END);
   FileWriteString(h, row + "\r\n");
   FileClose(h);
}
string SkipCsv(string s) { StringReplace(s, ",", ";"); StringReplace(s, "\"", "'"); return s; }
void VirtOpen(int side, string why)
{
   if (!InpSkipLog) return;
   if (g_vEn <= 0) {                                        // a setup that never produced an entry (not broken, too close to the close, market closed)
      SkipRow(StringFormat("%s,%s,%s,%s,,,,setup never triggered,,,,,,,%.2f", Ts(TimeCurrent()), side > 0 ? "BUY" : "SELL", SkipCsv(why), SkipCsv(g_pDesc), InpLots));
      return;
   }
   int n = ArraySize(g_virt); ArrayResize(g_virt, n + 1);
   g_virt[n].t = TimeCurrent(); g_virt[n].side = side; g_virt[n].en = g_vEn; g_virt[n].sl = g_vSl; g_virt[n].tp = g_vTp; g_virt[n].best = g_vEn; g_virt[n].worst = g_vEn; g_virt[n].why = why + " | " + g_pDesc;
}
void VirtClose(int i, string outcome, double px)
{
   double mult = InpLots * SymbolInfoDouble(_Symbol, SYMBOL_TRADE_CONTRACT_SIZE);
   double pnl = (px - g_virt[i].en) * g_virt[i].side * mult;
   SkipRow(StringFormat("%s,%s,%s,,%s,%s,%s,%s,%s,%s,%.2f,%d,%.2f,%.2f,%.2f", Ts(g_virt[i].t), g_virt[i].side > 0 ? "BUY" : "SELL", SkipCsv(g_virt[i].why), Px(g_virt[i].en), Px(g_virt[i].sl), Px(g_virt[i].tp),
                        outcome, Ts(TimeCurrent()), Px(px), pnl, (int)((TimeCurrent() - g_virt[i].t) / 60), (g_virt[i].best - g_virt[i].en) * g_virt[i].side * mult, (g_virt[i].worst - g_virt[i].en) * g_virt[i].side * mult, InpLots));
   for (int k = i; k < ArraySize(g_virt) - 1; k++) g_virt[k] = g_virt[k + 1];
   ArrayResize(g_virt, ArraySize(g_virt) - 1);
}
void VirtTick()
{
   if (!InpSkipLog || ArraySize(g_virt) == 0) return;
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   for (int i = ArraySize(g_virt) - 1; i >= 0; i--) {
      double px = g_virt[i].side > 0 ? bid : ask;            // a long exits on the bid, a short on the ask - like the real trade
      if ((px - g_virt[i].en) * g_virt[i].side > (g_virt[i].best - g_virt[i].en) * g_virt[i].side) g_virt[i].best = px;
      if ((px - g_virt[i].en) * g_virt[i].side < (g_virt[i].worst - g_virt[i].en) * g_virt[i].side) g_virt[i].worst = px;
      if (g_virt[i].sl > 0 && (g_virt[i].side > 0 ? px <= g_virt[i].sl : px >= g_virt[i].sl)) { VirtClose(i, "stop", g_virt[i].sl); continue; }
      if (g_virt[i].tp > 0 && (g_virt[i].side > 0 ? px >= g_virt[i].tp : px <= g_virt[i].tp)) { VirtClose(i, "take profit", g_virt[i].tp); continue; }
      if (TimeCurrent() - g_virt[i].t > 72 * 3600) VirtClose(i, "72h timeout", px);
   }
}
void DSkip(int side, string why)
{
   Log("SKIP: " + why + " | " + g_pDesc);
   EV("skip", TimeCurrent(), side, g_pHigh, g_pLow, 0, 0, g_pTime, 0, why);
   VirtOpen(side, why);
   if (!InpDrawSkips || g_pTime == 0) return;
   double off = 2 * Pip();
   Callout(g_pTime, side > 0 ? g_pLow - off : g_pHigh + off, side < 0, 1.0, "skip: " + why, clrGray, 7, "skipped: " + why + " | " + g_pDesc);
}
// the stop moved: end the old segment, start a new one
void SlMoved(int i, double newSl, string note)
{
   g_pos[i].moves++;
   if (note != "" && StringFind(note, "trail") != 0) Log(StringFormat("#%d SL %s -> %s (%s)", g_pos[i].num, Px(g_pos[i].slNow), Px(newSl), note));
   if (!Drawing()) { g_pos[i].slNow = newSl; return; }
   datetime now = TimeCurrent();
   DLine(g_pos[i].slFrom, g_pos[i].slNow, now, g_pos[i].slNow, g_pos[i].ride ? clrOrange : clrRed, STYLE_DASH, 2);
   g_pos[i].slNow = newSl; g_pos[i].slFrom = now;
   if (note != "") DText(now, newSl, note, InpSlTextColor, 7, g_pos[i].side > 0 ? ANCHOR_LEFT_UPPER : ANCHOR_LEFT_LOWER);
}
// the position is gone: label its exit from the closing deal
void DrawExit(PosState &p)
{
   if (!(Drawing() || LogOn() || InpLogCsv || InpExport) || !HistorySelectByPosition(p.ticket)) return;
   double px = 0, pnl = 0, prof = 0, comm = 0, swp = 0; datetime t = 0; long reason = -1;
   for (int k = HistoryDealsTotal() - 1; k >= 0; k--) {
      ulong d = HistoryDealGetTicket(k);
      comm += HistoryDealGetDouble(d, DEAL_COMMISSION);          // entry + exit commission
      if (HistoryDealGetInteger(d, DEAL_ENTRY) != DEAL_ENTRY_OUT) continue;
      px = HistoryDealGetDouble(d, DEAL_PRICE); t = (datetime)HistoryDealGetInteger(d, DEAL_TIME);
      prof += HistoryDealGetDouble(d, DEAL_PROFIT); swp += HistoryDealGetDouble(d, DEAL_SWAP);
      reason = HistoryDealGetInteger(d, DEAL_REASON);
   }
   if (t == 0) return;
   pnl = prof + comm + swp;
   string why = p.why;
   if (reason == DEAL_REASON_SL)
      why = p.usdTrail ? StringFormat("trailing stop ($%.0f) after TP%d", p.side > 0 ? InpLongTrailUsd : InpShortTrailUsd, p.tpStage - 1) : MathAbs(p.slNow - p.entry) < _Point ? "breakeven (CTC)"
          : (p.ride || (p.side > 0 ? p.slNow > p.entry : p.slNow < p.entry)) ? "trailing stop" : "stop loss";
   else if (reason == DEAL_REASON_TP) why = p.side > 0 ? "TP (last resistance)" : "TP (last support)";
   else if (why == "") why = "closed";
   EV("exit", t, p.side, px, p.sl0, pnl, swp, p.entryTime, p.num, why);
   Log(StringFormat("EXIT #%d %s %s @ %s | entry %s | %s | best %s | SL moves %d | net %s%.2f (profit %.2f, commission %.2f, swap %.2f)",
                    p.num, p.side > 0 ? "BUY" : "SELL", Ts(t), Px(px), Px(p.entry), why, Px(p.mfe), p.moves,
                    pnl >= 0 ? "+" : "-", MathAbs(pnl), prof, comm, swp));
   string setupCsv = p.setup; StringReplace(setupCsv, ",", ";");
   string tp1Csv = p.tp1; StringReplace(tp1Csv, ",", ";");
   CsvRow(StringFormat("%d,%s,%s,%s,%s,%s,%s,%.2f,%s,%s,%s,%s,%d,%s,%s,%s,%s,%s,%.2f,%.2f,%.2f,%.2f",
                       p.num, _Symbol, p.side > 0 ? "BUY" : "SELL", setupCsv, Ts(p.entryTime), Px(p.entry), Px(p.sl0), p.risk,
                       tp1Csv, Ts(p.tp1At), p.tps, Ts(p.ctcAt), p.moves, Px(p.mfe), Px(p.slNow), Ts(t), Px(px), why,
                       prof, comm, swp, pnl));
   DLine(p.slFrom, p.slNow, t, p.slNow, p.ride ? clrOrange : clrRed, STYLE_DASH, 2);
   DLine(p.entryTime, p.entry, t, px, pnl >= 0 ? clrLime : clrRed, STYLE_DOT, 1);
   color c = InpExitTextColor;
   string txt = StringFormat("EXIT #%d %s %s$%.2f", p.num, why, pnl >= 0 ? "+" : "-", MathAbs(pnl));
   Callout(t, px, p.side > 0, 4.0, txt, c, 10,
         StringFormat("#%d %s  entry %.2f -> exit %.2f  (%s)  %s$%.2f", p.num, p.side > 0 ? "BUY" : "SELL", p.entry, px, why,
                      pnl >= 0 ? "+" : "-", MathAbs(pnl)));
}

//--- positions
int FindPos(ulong t) { for (int i = 0; i < ArraySize(g_pos); i++) if (g_pos[i].ticket == t) return i; return -1; }

void SyncPos()
{
   for (int i = ArraySize(g_pos) - 1; i >= 0; i--)
      if (!PositionSelectByTicket(g_pos[i].ticket)) {
         DrawExit(g_pos[i]);
         for (int j = i; j < ArraySize(g_pos) - 1; j++) g_pos[j] = g_pos[j + 1];
         ArrayResize(g_pos, ArraySize(g_pos) - 1);
      }
   // positions opened before a restart: adopt with default state
   for (int i = PositionsTotal() - 1; i >= 0; i--) {
      ulong t = PositionGetTicket(i);
      if (t == 0 || PositionGetString(POSITION_SYMBOL) != _Symbol || PositionGetInteger(POSITION_MAGIC) != InpMagicNumber) continue;
      if (FindPos(t) >= 0) continue;
      PosState p;
      p.ticket = t; p.side = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
      p.entry = PositionGetDouble(POSITION_PRICE_OPEN); p.tp = PositionGetDouble(POSITION_TP);
      p.exitE = 50; p.noTp = p.side > 0; p.ride = TrailOn(p.side); p.entryTime = (datetime)PositionGetInteger(POSITION_TIME); p.best = p.entry;
      p.num = ++g_num; p.slNow = PositionGetDouble(POSITION_SL); p.slFrom = p.entryTime; p.why = ""; p.usdTrail = false; p.tpNext = 0; p.tpStage = 1; p.resTp1 = false; p.setup = ""; p.sl0 = p.slNow; p.risk = 0; p.tp1 = ""; p.tp1At = 0; p.tps = ""; p.ctcAt = 0; p.moves = 0; p.mfe = 0;
      p.nxE = InpExitMode == 2 ? -2 : 0;
      if (InpExitMode == 1) {                       // v1.30: adopted after a restart in exit mode 1 - the next EMA beyond the entry (it got the v1.23 exits)
         double l9 = Ema(9, 0), l50 = Ema(50, 0);
         bool b9 = p.side > 0 ? l9 > p.entry : l9 < p.entry, b50 = p.side > 0 ? l50 > p.entry : l50 < p.entry;
         p.nxE = b9 && b50 ? (MathAbs(l9 - p.entry) <= MathAbs(l50 - p.entry) ? 9 : 50) : b9 ? 9 : b50 ? 50 : -1;
      }
      p.mfe = p.entry; p.xr0 = MathAbs(p.entry - p.slNow); p.xorl = PositionGetDouble(POSITION_VOLUME); p.xp1 = false; p.xp2 = false; p.xcxn = 0; p.xfbn = 0; p.xltp = 0; p.xlp = false; p.pAdd = 0; p.pEn0 = 0; p.pDip = false;
      int n = ArraySize(g_pos); ArrayResize(g_pos, n + 1); g_pos[n] = p;
   }
}

// v1.36 probe entry: the probe is confirmed -> the waiting lots join it. Netting: one more order on the same position.
// Hedging: the probe is swapped for one position of the full size (same stop / TP), so every exit still manages ONE ticket.
void ProbeTick()
{
   if (InpProbeMode <= 0) return;
   for (int i = 0; i < ArraySize(g_pos); i++) {
      if (g_pos[i].pAdd <= 0 || !PositionSelectByTicket(g_pos[i].ticket)) continue;
      int sd = g_pos[i].side;
      double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      double fav = ((sd > 0 ? bid : ask) - g_pos[i].pEn0) * sd;
      if (fav <= -InpProbeDipUsd) g_pos[i].pDip = true;
      if (fav < InpProbeUsd || (InpProbeMode == 2 && !g_pos[i].pDip)) continue;
      double sl = PositionGetDouble(POSITION_SL), tp = PositionGetDouble(POSITION_TP), vol = PositionGetDouble(POSITION_VOLUME);
      double add = g_pos[i].pAdd;
      g_pos[i].pAdd = 0;                                   // one attempt: a refused add leaves the probe running alone
      bool netting = (ENUM_ACCOUNT_MARGIN_MODE)AccountInfoInteger(ACCOUNT_MARGIN_MODE) != ACCOUNT_MARGIN_MODE_RETAIL_HEDGING;
      double size = netting ? add : NormalizeDouble(vol + add, 2);
      bool ok = sd > 0 ? trade.Buy(size, _Symbol, 0, sl, tp, EA_COMMENT + " BUY+") : trade.Sell(size, _Symbol, 0, sl, tp, EA_COMMENT + " SELL+");
      if (!ok) { PrintFormat("[PROBE ADD REJECTED] %.2f lots | Retcode: %d | %s", size, trade.ResultRetcode(), trade.ResultComment()); continue; }
      if (!netting) {
         ulong old = g_pos[i].ticket, t = trade.ResultOrder(), deal = trade.ResultDeal();
         if (deal > 0 && HistoryDealSelect(deal)) t = (ulong)HistoryDealGetInteger(deal, DEAL_POSITION_ID);
         g_pos[i].ticket = t;
         if (trade.ResultPrice() > 0) g_pos[i].entry = trade.ResultPrice();
         trade.PositionClose(old);
      }
      g_pos[i].xorl = vol + add;
      PrintFormat("[PROBE] confirmed at %+.2f: %.2f lots added", fav, add);
   }
}

// v1.30 Exit Lab
bool XOn() { return InpXTgt != 0 || InpXFb != 0 || InpXFbBuf > 0 || InpXFbN > 1 || InpXCx != 0 || InpXP1R > 0 || InpXP2R > 0 || InpXBeR > 0 || InpXLockR > 0 || InpXTr != 0
                   || InpXMaxBars > 0 || InpXStaleBars > 0 || InpXAdxExit > 0 || InpXFriHour > 0 || InpXLossCap > 0 || InpXLpR > 0 || InpXDecayBars > 0; }
double XSwing(int side, double ref)                 // the last confirmed swing low below ref (BUY) / high above (SELL): pivot 2, 60 candles (as the tester)
{
   for (int s = 3; s < 63; s++) {
      double v = side > 0 ? iLow(_Symbol, PERIOD_CURRENT, s) : iHigh(_Symbol, PERIOD_CURRENT, s);
      if (side > 0 ? v >= ref : v <= ref) continue;
      bool piv = true;
      for (int k = 1; k <= 2 && piv; k++) {
         double a = side > 0 ? iLow(_Symbol, PERIOD_CURRENT, s - k) : iHigh(_Symbol, PERIOD_CURRENT, s - k);
         double b = side > 0 ? iLow(_Symbol, PERIOD_CURRENT, s + k) : iHigh(_Symbol, PERIOD_CURRENT, s + k);
         if (side > 0 ? (a <= v || b < v) : (a >= v || b > v)) piv = false;
      }
      if (piv) return v;
   }
   return 0;
}
bool XBetter(int side, double lvl, double cur) { return side > 0 ? lvl > cur + 0.005 : (cur == 0 || lvl < cur - 0.005); }
void XClose(int i, string why) { g_pos[i].why = why; trade.PositionClose(g_pos[i].ticket); }

// the Exit Lab, tick by tick: partials, the lab target, breakeven / lock, $ / ATR / keep-% trails (returns true when the position is gone)
bool XTick(int i, double bid, double ask)
{
   ulong tk = g_pos[i].ticket;
   if (!PositionSelectByTicket(tk)) return true;
   if (TimeCurrent() / 60 <= g_pos[i].entryTime / 60) return false;          // the entry minute: targets wait (as the tester)
   int sd = g_pos[i].side;
   double en = g_pos[i].entry, r0 = g_pos[i].xr0, s_ = PositionGetDouble(POSITION_SL);
   double fav = sd > 0 ? bid - en : en - ask, best = sd > 0 ? g_pos[i].mfe - en : en - g_pos[i].mfe;
   if (InpXLpR > 0 && !g_pos[i].xlp && r0 > 0 && fav <= -InpXLpR * r0) {          // v1.31 loss cut: a share closed at -InpXLpR R (where that comes before the stop)
      double lv = en - sd * InpXLpR * r0;
      if (sd > 0 ? lv > s_ + 0.005 : (s_ == 0 || lv < s_ - 0.005)) {
         g_pos[i].xlp = true;
         double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP), vmin = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
         double cl = MathFloor(g_pos[i].xorl * InpXLpFrac / step + 0.5) * step, vol = PositionGetDouble(POSITION_VOLUME);
         if (cl >= vmin) {
            if (cl >= vol - step / 2) { XClose(i, "lab loss cut (all)"); return true; }
            trade.PositionClosePartial(tk, NormalizeDouble(cl, 2));
            g_partials++;
            if (!PositionSelectByTicket(tk)) return true;
         }
      }
   }
   for (int pp = 0; pp < 2; pp++) {
      double pr = pp == 0 ? InpXP1R : InpXP2R;
      bool done = pp == 0 ? g_pos[i].xp1 : g_pos[i].xp2;
      if (pr <= 0 || done || r0 <= 0 || fav < pr * r0) continue;
      if (pp == 0) g_pos[i].xp1 = true; else g_pos[i].xp2 = true;
      double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP), vmin = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
      double cl = MathFloor(g_pos[i].xorl * (pp == 0 ? InpXP1Frac : InpXP2Frac) / step + 0.5) * step;
      double vol = PositionGetDouble(POSITION_VOLUME);
      if (cl < vmin) continue;
      if (cl >= vol - step / 2) { XClose(i, StringFormat("lab target (partial %d took the rest)", pp + 1)); return true; }
      trade.PositionClosePartial(tk, NormalizeDouble(cl, 2));
      g_partials++;
      if (pp == 0 && InpXP1Be && (sd > 0 ? en > s_ + 0.005 && en < bid : (s_ == 0 || en < s_ - 0.005) && en > ask) && ModifySl(tk, en)) { SlMoved(i, en, "breakeven after the partial"); s_ = en; }
      if (!PositionSelectByTicket(tk)) return true;
   }
   double lt = g_pos[i].xltp;
   if (lt > 0 && (sd > 0 ? bid >= lt : ask <= lt)) { XClose(i, "lab target"); return true; }
   if (r0 <= 0) return false;
   double want = 0;
   if (InpXBeR > 0 && best >= InpXBeR * r0) want = en + sd * InpXBeOff * r0;
   if (InpXLockR > 0) {
      double nst = MathFloor(best / (InpXLockR * r0));
      if (nst >= 1) { double lk = en + sd * (nst - 1) * InpXLockR * r0; if (want == 0 || (sd > 0 ? lk > want : lk < want)) want = lk; }
   }
   if (want > 0 && XBetter(sd, want, s_) && (sd > 0 ? want < bid : want > ask) && ModifySl(tk, want)) { SlMoved(i, want, "lab breakeven / lock"); s_ = want; }
   if (InpXTr >= 1 && InpXTr <= 3 && best > 0 && best >= InpXTrAct * r0) {
      double lvl = InpXTr == 1 ? g_pos[i].mfe - sd * InpXTrK : InpXTr == 2 ? g_pos[i].mfe - sd * InpXTrK * Buf(hAtr, 1) : en + sd * best * InpXTrK / 100.0;
      if (lvl > 0 && XBetter(sd, lvl, s_) && (sd > 0 ? lvl < bid : lvl > ask) && ModifySl(tk, lvl)) SlMoved(i, lvl, "lab trail");
   }
   return false;
}

// the Exit Lab at the candle close (never on the entry candle's own close). Returns true when it closed the position.
bool XBar(int i, double c1)
{
   ulong tk = g_pos[i].ticket;
   if (!PositionSelectByTicket(tk)) return true;
   datetime t1 = iTime(_Symbol, PERIOD_CURRENT, 1);
   if (g_pos[i].entryTime >= t1 + PeriodSeconds()) return false;
   if (g_pos[i].entryTime >= t1) return false;
   int sd = g_pos[i].side, nx = g_pos[i].nxE;
   double en = g_pos[i].entry, r0 = g_pos[i].xr0, a1 = Buf(hAtr, 1), s_ = PositionGetDouble(POSITION_SL);
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   double best = sd > 0 ? g_pos[i].mfe - en : en - g_pos[i].mfe;
   int held = iBarShift(_Symbol, PERIOD_CURRENT, g_pos[i].entryTime) - 1;
   if (nx == -2) { if (sd > 0 ? c1 < Ema(50, 1) : c1 > Ema(50, 1)) { XClose(i, StringFormat("closed back across the %d EMA", InpEmaSlow)); return true; } }
   else if (nx == -1 && InpXTgt == 0 && InpXFb < 2) {
      double e = Ema(InpXFb == 0 ? 9 : 50, 1), b = InpXFbBuf * a1;
      g_pos[i].xfbn = (sd > 0 ? c1 < e - b : c1 > e + b) ? g_pos[i].xfbn + 1 : 0;
      if (g_pos[i].xfbn >= MathMax(1, InpXFbN)) { XClose(i, StringFormat("closed back across the %d EMA (lab fallback)", InpXFb == 0 ? InpEmaFast : InpEmaSlow)); return true; }
   }
   if (InpXCx > 0 && held > InpXCxAfter) {
      bool hit = false;
      double o1 = iOpen(_Symbol, PERIOD_CURRENT, 1), o2 = iOpen(_Symbol, PERIOD_CURRENT, 2), c2 = iClose(_Symbol, PERIOD_CURRENT, 2), cb = InpXCxBuf * a1;
      if (InpXCx == 1 || InpXCx == 2) { double e = Ema(InpXCx == 1 ? 9 : 50, 1); hit = sd > 0 ? c1 < e - cb : c1 > e + cb; }
      else if (InpXCx == 3) hit = sd > 0 ? Ema(9, 1) < Ema(50, 1) - cb : Ema(9, 1) > Ema(50, 1) + cb;
      else if (InpXCx == 4) { int s = Shape(1); hit = sd > 0 ? (s == -1 || (s == 2 && c1 < o1)) : (s == 1 || (s == 2 && c1 > o1)); }
      else if (InpXCx == 5) hit = sd > 0 ? (c1 < o1 && c2 > o2 && o1 >= c2 && c1 <= o2) : (c1 > o1 && c2 < o2 && o1 <= c2 && c1 >= o2);
      else if (InpXCx == 6) hit = sd > 0 ? c1 < o1 : c1 > o1;
      g_pos[i].xcxn = hit ? g_pos[i].xcxn + 1 : 0;
      if (g_pos[i].xcxn >= MathMax(1, InpXCxN)) {
         double pnow = sd > 0 ? bid - en : en - ask;
         if (InpXCxWhen == 0 || (InpXCxWhen == 1 && pnow > 0) || (InpXCxWhen == 2 && pnow <= 0)) { XClose(i, "lab close-based exit"); return true; }
      }
   }
   if (InpXTr >= 4 && r0 > 0 && best >= InpXTrAct * r0 && (InpXTrAct <= 0 || best > 0)) {
      double lvl = 0, b = InpXTrBuf;
      if (InpXTr == 4) lvl = Ema(9, 1) - sd * b;
      else if (InpXTr == 5) lvl = Ema(50, 1) - sd * b;
      else if (InpXTr == 6) lvl = sd > 0 ? iLow(_Symbol, PERIOD_CURRENT, 1) - b : iHigh(_Symbol, PERIOD_CURRENT, 1) + b;
      else if (InpXTr == 7) { int nb = (int)MathMax(1, InpXTrK); lvl = sd > 0 ? iLow(_Symbol, PERIOD_CURRENT, iLowest(_Symbol, PERIOD_CURRENT, MODE_LOW, nb, 1)) - b
                                                                                : iHigh(_Symbol, PERIOD_CURRENT, iHighest(_Symbol, PERIOD_CURRENT, MODE_HIGH, nb, 1)) + b; }
      else if (InpXTr == 8) { double sw = XSwing(sd, sd > 0 ? bid : ask); if (sw > 0) lvl = sw - sd * b; }
      if (lvl > 0 && XBetter(sd, lvl, s_)) {
         if (sd > 0 ? lvl < bid : lvl > ask) { if (ModifySl(tk, lvl)) SlMoved(i, lvl, "lab trail"); }
         else { XClose(i, "lab trail (the close is beyond it)"); return true; }
      }
   }
   if (InpXMaxBars > 0 && held >= InpXMaxBars) { XClose(i, "lab time exit"); return true; }
   if (InpXStaleBars > 0 && held >= InpXStaleBars && r0 > 0 && (c1 - en) * sd < InpXStaleR * r0) { XClose(i, "lab: no progress"); return true; }
   if (InpXDecayBars > 0 && held >= InpXDecayBars && r0 > 0) {                        // v1.31 decay stop: after N candles, the stop to entry + InpXDecayR R
      double lvl = en + sd * InpXDecayR * r0;
      if (XBetter(sd, lvl, s_)) {
         if (sd > 0 ? lvl < bid : lvl > ask) { if (ModifySl(tk, lvl)) SlMoved(i, lvl, "lab decay stop"); }
         else { XClose(i, "lab decay stop (the price is beyond it)"); return true; }
      }
   }
   if (InpXAdxExit > 0 && hAdx != INVALID_HANDLE && Buf(hAdx, 1) < InpXAdxExit) { XClose(i, "lab: ADX faded"); return true; }
   if (InpXFriHour > 0) { MqlDateTime d; TimeToStruct(TimeCurrent(), d); if (d.day_of_week == 5 && d.hour >= InpXFriHour) { XClose(i, "lab Friday close"); return true; } }
   return false;
}

bool ModifySl(ulong t, double sl)
{
   if (!PositionSelectByTicket(t)) return false;
   bool buy = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY;
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   double lvl = MathMax((double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL), (double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_FREEZE_LEVEL)) * _Point;
   sl = NormalizeDouble(sl, _Digits);
   if (buy ? sl >= bid - lvl : sl <= ask + lvl) return false;     // too close: the broker would refuse it
   if (TimeCurrent() < g_modBlockUntil) return false;             // v1.12: backing off after a refused modify
   if (trade.PositionModify(t, sl, PositionGetDouble(POSITION_TP))) return true;
   uint rc = trade.ResultRetcode();
   // market closed / trade disabled: wait a minute; anything else (invalid stops, requote...): wait a few seconds
   g_modBlockUntil = TimeCurrent() + ((rc == TRADE_RETCODE_MARKET_CLOSED || rc == TRADE_RETCODE_TRADE_DISABLED) ? 60 : InpModBackoffSec);
   g_modFails++;
   return false;
}

// TP reached: ride (lock + trail) or close. Returns true when the position was closed.
bool TpReached(int i, double tpLv)
{
   if (TrailOn(g_pos[i].side) && InpRide) {
      g_pos[i].ride = true; g_rides++;
      string note = "TP reached -> trailing";
      if (InpRideLock != 2 && PositionSelectByTicket(g_pos[i].ticket)) {
         double cur = PositionGetDouble(POSITION_SL);
         double lock = InpRideLock == 0 ? (g_pos[i].side > 0 ? tpLv - InpLockPips * Pip() : tpLv + InpLockPips * Pip()) : g_pos[i].entry;
         bool better = g_pos[i].side > 0 ? lock > cur : (cur == 0 || lock < cur);
         if (better) {
            if (ModifySl(g_pos[i].ticket, lock)) { SlMoved(i, lock, ""); note += StringFormat(", SL locked %.2f", lock); }
            else { g_lockFail++; note += " (lock refused: too close)"; }
         }
      }
      Callout(TimeCurrent(), tpLv, g_pos[i].side > 0, 1.5, note, g_pos[i].side > 0 ? InpLongColor : InpShortColor, 8);
      return false;
   }
   g_pos[i].why = g_pos[i].side > 0 ? StringFormat("%d EMA (TP)", g_pos[i].exitE) : "TP (last support)";
   return trade.PositionClose(g_pos[i].ticket);
}

// v1.12: bank part of the position at TP1
void PartialAtTp1(int i)
{
   if (InpPartialPct <= 0 || !PositionSelectByTicket(g_pos[i].ticket)) return;
   double vol = PositionGetDouble(POSITION_VOLUME), step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP), mn = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double part = MathFloor(vol * InpPartialPct / step) * step;
   if (part >= mn && vol - part >= mn - 1e-9 && trade.PositionClosePartial(g_pos[i].ticket, NormalizeDouble(part, 2))) {
      g_partials++;
      Log(StringFormat("#%d TP1: closed %.2f of %.2f lots", g_pos[i].num, part, vol));
   }
}

// LONG: a candle touched the exit EMA -> trail $X below the market and aim for the last resistance
void LongTouched(int i, double bid)
{
   PartialAtTp1(i);
   g_pos[i].ride = true; g_pos[i].usdTrail = true; g_rides++;
   if (!PositionSelectByTicket(g_pos[i].ticket)) return;
   double cur = PositionGetDouble(POSITION_SL);
   double sl = NormalizeDouble(MathMax(cur, bid - InpLongTrailUsd), _Digits);
   if (InpTp1Be && g_pos[i].entry < bid) sl = NormalizeDouble(MathMax(sl, g_pos[i].entry), _Digits);
   double res = InpLongResTp ? LastResistance(bid + InpMinTpPips * Pip()) : 0;
   double lvl = MathMax((double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL), (double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_FREEZE_LEVEL)) * _Point;
   if (sl >= bid - lvl) sl = cur;
   if (sl != cur && ModifySl(g_pos[i].ticket, sl)) SlMoved(i, sl, "");
   g_pos[i].tpNext = res; g_pos[i].tpStage = 2; g_pos[i].tp1At = TimeCurrent();
   g_pos[i].tps = res > 0 ? "TP2 " + Px(res) : "TP2 none";
   Log(StringFormat("#%d TP1: %s @ %s (entry %s, +$%.2f) | SL -> %s ($%.2f trail) | TP2 %s",
                    g_pos[i].num, g_pos[i].resTp1 ? "resistance " + Px(g_pos[i].tp) + " reached" : StringFormat("%d EMA touched", g_pos[i].exitE), Px(bid), Px(g_pos[i].entry), bid - g_pos[i].entry, Px(sl), InpLongTrailUsd,
                    res > 0 ? Px(res) + " (last resistance)" : "none above"));
   string note = StringFormat("TP1: %s -> trail $%.2f below%s", g_pos[i].resTp1 ? "resistance reached" : StringFormat("%d EMA touched", g_pos[i].exitE), InpLongTrailUsd,
                              res > 0 ? StringFormat(", TP2 %.2f (last resistance)", res) : ", no resistance above");
   Callout(TimeCurrent(), bid, true, 1.5, note, InpLongColor, 8);
   if (res > 0) DLine(TimeCurrent(), res, TimeCurrent() + 8 * PeriodSeconds(), res, clrLime, STYLE_DASH, 1, "TP2: last resistance");
}

// SHORT: the support (TP1) reached -> trail $X above the market, aim for the next support (TP2)
void ShortTouched(int i, double bid)
{
   PartialAtTp1(i);
   g_pos[i].ride = true; g_pos[i].usdTrail = true; g_rides++;
   if (!PositionSelectByTicket(g_pos[i].ticket)) return;
   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   double cur = PositionGetDouble(POSITION_SL);
   double sl = NormalizeDouble(cur > 0 ? MathMin(cur, ask + InpShortTrailUsd) : ask + InpShortTrailUsd, _Digits);
   if (InpTp1Be && g_pos[i].entry > ask) sl = NormalizeDouble(MathMin(sl, g_pos[i].entry), _Digits);
   double lvl = MathMax((double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL), (double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_FREEZE_LEVEL)) * _Point;
   if (sl <= ask + lvl) sl = cur;
   if (sl != cur && ModifySl(g_pos[i].ticket, sl)) SlMoved(i, sl, "");
   double sup = LastSupport(bid - InpMinTpPips * Pip());
   g_pos[i].tpNext = sup; g_pos[i].tpStage = 2; g_pos[i].tp1At = TimeCurrent();
   g_pos[i].tps = sup > 0 ? "TP2 " + Px(sup) : "TP2 none";
   Log(StringFormat("#%d TP1: support reached @ %s (entry %s, +$%.2f) | SL -> %s ($%.2f trail) | TP2 %s",
                    g_pos[i].num, Px(bid), Px(g_pos[i].entry), g_pos[i].entry - bid, Px(sl), InpShortTrailUsd,
                    sup > 0 ? Px(sup) + " (next support)" : "none below"));
   string note = StringFormat("TP1: support reached -> trail $%.2f above%s", InpShortTrailUsd,
                              sup > 0 ? StringFormat(", TP2 %.2f (next support)", sup) : ", no support below");
   Callout(TimeCurrent(), bid, false, 1.5, note, InpShortColor, 8);
   if (sup > 0) DLine(TimeCurrent(), sup, TimeCurrent() + 8 * PeriodSeconds(), sup, clrLime, STYLE_DASH, 1, "TP2: next support");
}

// TPn reached: label it and draw the next target
void NextTpLabel(int i, double was)
{
   int sd = g_pos[i].side;
   double nx = g_pos[i].tpNext;
   g_pos[i].tps += StringFormat(" > TP%d %s", g_pos[i].tpStage, nx > 0 ? Px(nx) : "none");
   Log(StringFormat("#%d TP%d %s reached -> TP%d %s", g_pos[i].num, g_pos[i].tpStage - 1, Px(was), g_pos[i].tpStage,
                    nx > 0 ? Px(nx) : "none (riding the trailing stop)"));
   string note = StringFormat("TP%d %.2f reached -> %s", g_pos[i].tpStage - 1, was,
                              nx > 0 ? StringFormat("TP%d %.2f (%s)", g_pos[i].tpStage, nx, sd > 0 ? "next resistance" : "next support")
                                     : "no further level: riding the trailing stop");
   Callout(TimeCurrent(), was, sd > 0, 1.5, note, sd > 0 ? InpLongColor : InpShortColor, 8);
   if (nx > 0) DLine(TimeCurrent(), nx, TimeCurrent() + 8 * PeriodSeconds(), nx, clrLime, STYLE_DASH, 1, StringFormat("TP%d", g_pos[i].tpStage));
}

// tick by tick: target touches
void ManageTick()
{
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double ask0 = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   for (int i = ArraySize(g_pos) - 1; i >= 0; i--) {
      g_pos[i].mfe = g_pos[i].side > 0 ? MathMax(g_pos[i].mfe, bid) : (g_pos[i].mfe == 0 ? ask0 : MathMin(g_pos[i].mfe, ask0));
      if (g_pos[i].nxE != 0) {             // v1.25 exit modes: no lock, breakeven, partial or trail (v1.30: unless the Exit Lab is on)
         if (XOn() && XTick(i, bid, ask0)) continue;
         if (g_pos[i].nxE > 0 && InpXTgt == 0 && !(InpXEntryWait && TimeCurrent() / 60 <= g_pos[i].entryTime / 60)) {
            double e = Ema(g_pos[i].nxE, 0);
            if (g_pos[i].side > 0 ? bid >= e : ask0 <= e) {
               g_pos[i].why = StringFormat("%d EMA touched (next EMA beyond the entry)", g_pos[i].nxE == 9 ? InpEmaFast : InpEmaSlow);
               trade.PositionClose(g_pos[i].ticket);
            }
         }
         continue;
      }
      if (InpLockAtUsd > 0 && PositionSelectByTicket(g_pos[i].ticket)) {
         double moved = g_pos[i].side > 0 ? bid - g_pos[i].entry : g_pos[i].entry - ask0;
         double want = g_pos[i].entry + g_pos[i].side * InpLockUsd, cur = PositionGetDouble(POSITION_SL);
         if (moved >= InpLockAtUsd && (g_pos[i].side > 0 ? want > cur + _Point : (cur == 0 || want < cur - _Point)) && ModifySl(g_pos[i].ticket, want)) SlMoved(i, want, "lock");
      }
      if (InpMaxBars > 0 && TimeCurrent() - g_pos[i].entryTime >= InpMaxBars * PeriodSeconds()) { g_pos[i].why = "time exit"; trade.PositionClose(g_pos[i].ticket); continue; }
      if (InpBeTpPct > 0 && !g_pos[i].ride && PositionSelectByTicket(g_pos[i].ticket)) {
         // the TP this trade is heading for: the support (SHORT), the exit EMA now (LONG), or a fixed TP
         double tpRef = g_pos[i].side < 0 || InpFixTpPips > 0 ? g_pos[i].tp
                      : (g_pos[i].noTp ? 0 : g_pos[i].resTp1 ? g_pos[i].tp : Ema(g_pos[i].exitE, 0) - InpLongTpPips * Pip());
         double dist = g_pos[i].side > 0 ? tpRef - g_pos[i].entry : g_pos[i].entry - tpRef;
         double cur = PositionGetDouble(POSITION_SL);
         bool atEntry = g_pos[i].side > 0 ? cur >= g_pos[i].entry : (cur > 0 && cur <= g_pos[i].entry);
         if (tpRef > 0 && dist > 0 && !atEntry) {
            double moved = g_pos[i].side > 0 ? bid - g_pos[i].entry : g_pos[i].entry - ask0;
            if (moved >= InpBeTpPct * dist && ModifySl(g_pos[i].ticket, g_pos[i].entry)) {
               g_ctc++; g_pos[i].ctcAt = TimeCurrent();
               SlMoved(i, g_pos[i].entry, StringFormat("CTC: %d%% of TP -> SL to entry", (int)MathRound(InpBeTpPct * 100)));
            }
         }
      }
      if (InpFixTpPips > 0) continue;
      if (g_pos[i].usdTrail && PositionSelectByTicket(g_pos[i].ticket)) {
         // after TP1: the stop follows the market $X away, never back
         int sd = g_pos[i].side;
         double dist = (sd > 0 ? InpLongTrailUsd : InpShortTrailUsd) + InpTrailStepUsd * MathMax(0, g_pos[i].tpStage - 2);
         double want = NormalizeDouble(sd > 0 ? bid - dist : ask0 + dist, _Digits), cur = PositionGetDouble(POSITION_SL);
         if ((sd > 0 ? want >= cur + 10 * _Point : (cur == 0 || want <= cur - 10 * _Point)) && ModifySl(g_pos[i].ticket, want)) {
            g_pos[i].slNow = want;      // drawn as one line at the exit, not a step per tick
            g_pos[i].moves++;
         }
         // the next liquidity reached: aim for the one beyond (TP2 -> TP3 -> ...)
         if (g_pos[i].tpNext > 0 && (sd > 0 ? bid >= g_pos[i].tpNext : bid <= g_pos[i].tpNext)) {
            double was = g_pos[i].tpNext;
            g_pos[i].tpStage++;
            g_pos[i].tpNext = sd > 0 ? LastResistance(was + InpMinTpPips * Pip()) : LastSupport(was - InpMinTpPips * Pip());
            NextTpLabel(i, was);
         }
         continue;
      }
      if (InpLongTouch == 1 && g_pos[i].side > 0 && (!g_pos[i].ride || g_pos[i].resTp1) && !g_pos[i].noTp) {
         double tgt = g_pos[i].resTp1 ? g_pos[i].tp : Ema(g_pos[i].exitE, 0) - InpLongTpPips * Pip();
         if (tgt > g_pos[i].entry && bid >= tgt) { LongTouched(i, bid); continue; }
      }
      if (g_pos[i].ride) continue;
      if (g_pos[i].side < 0) {
         // SHORT that will ride: no TP at the broker, so watch the support here (chart price = bid)
         if (g_pos[i].tp > 0 && InpShortTouch == 1 && bid <= g_pos[i].tp) { ShortTouched(i, bid); continue; }
         if (g_pos[i].tp > 0 && TrailOn(-1) && InpRide && bid <= g_pos[i].tp) TpReached(i, g_pos[i].tp);
      } else if (!g_pos[i].noTp && InpLongExit == 0) {
         double tgt = Ema(g_pos[i].exitE, 0) - InpLongTpPips * Pip();
         if (tgt > g_pos[i].entry && bid >= tgt) TpReached(i, tgt);
      }
   }
}

// candle close: close-mode exits, trailing, breakeven
void ManageBar()
{
   double c1 = iClose(_Symbol, PERIOD_CURRENT, 1), h1 = iHigh(_Symbol, PERIOD_CURRENT, 1), l1 = iLow(_Symbol, PERIOD_CURRENT, 1);
   datetime t1 = iTime(_Symbol, PERIOD_CURRENT, 1);
   for (int i = ArraySize(g_pos) - 1; i >= 0; i--) {
      ulong t = g_pos[i].ticket;
      if (!PositionSelectByTicket(t)) continue;
      int side = g_pos[i].side;
      double sl = PositionGetDouble(POSITION_SL);
      if (g_pos[i].nxE != 0) {                      // v1.25: -1 close back across the fast EMA, -2 across the slow
         if (XOn()) { XBar(i, c1); continue; }         // v1.30: the Exit Lab's candle-close rules (they include the close-back)
         int ce = g_pos[i].nxE == -1 ? 9 : g_pos[i].nxE == -2 ? 50 : 0;
         if (ce > 0 && g_pos[i].entryTime < t1 && (side > 0 ? c1 < Ema(ce, 1) : c1 > Ema(ce, 1))) {   // chart-test: not on the entry candle's own close (indicator)
            g_pos[i].why = StringFormat("closed back across the %d EMA", ce == 9 ? InpEmaFast : InpEmaSlow);
            trade.PositionClose(t);
         }
         continue;
      }
      if (g_pos[i].usdTrail) continue;              // LONG after the touch: trailed tick by tick
      if (side > 0 && !g_pos[i].ride && InpFixTpPips <= 0 && InpLongTouch == 0) {
         double tgt = Ema(g_pos[i].exitE, 1) - InpLongTpPips * Pip();
         if (!g_pos[i].noTp && InpLongExit == 1 && tgt > g_pos[i].entry && c1 >= tgt) {
            if (TpReached(i, tgt) || !PositionSelectByTicket(t)) continue;
            sl = PositionGetDouble(POSITION_SL);        // locked; the trail may tighten it on this same candle
         }
         if (g_pos[i].noTp && !TrailOn(1) && c1 < Ema(g_pos[i].exitE, 1)) { g_pos[i].why = StringFormat("closed below %d EMA", g_pos[i].exitE); trade.PositionClose(t); continue; }
      }
      bool afterEntryBar = g_pos[i].entryTime < t1;
      if (TrailOn(side) && afterEntryBar) {
         g_pos[i].best = side > 0 ? MathMax(g_pos[i].best, h1) : MathMin(g_pos[i].best, l1);
         bool started = InpRide ? g_pos[i].ride : (side > 0 ? g_pos[i].best - g_pos[i].entry : g_pos[i].entry - g_pos[i].best) >= InpTrailStart * Pip();
         if (started) {
            double lvl;
            if (InpTrailMode == 0) {
               lvl = side > 0 ? DBL_MAX : 0;
               for (int k = 1; k <= InpTrailN; k++)
                  lvl = side > 0 ? MathMin(lvl, iLow(_Symbol, PERIOD_CURRENT, k)) : MathMax(lvl, iHigh(_Symbol, PERIOD_CURRENT, k));
            } else if (InpTrailMode == 1) lvl = side > 0 ? g_pos[i].best - InpTrailPips * Pip() : g_pos[i].best + InpTrailPips * Pip();
            else lvl = side > 0 ? g_pos[i].best - InpTrailAtr * Buf(hAtr, 1) : g_pos[i].best + InpTrailAtr * Buf(hAtr, 1);
            bool better = side > 0 ? (lvl > sl + _Point && lvl < c1) : ((sl == 0 || lvl < sl - _Point) && lvl > c1);
            if (better && ModifySl(t, lvl)) { SlMoved(i, lvl, StringFormat("trail %.2f", lvl)); sl = lvl; }
         }
      }
      if (InpBeUsd > 0 && afterEntryBar) {
         double best = side > 0 ? h1 - g_pos[i].entry : g_pos[i].entry - l1;
         bool done = side > 0 ? sl >= g_pos[i].entry : (sl > 0 && sl <= g_pos[i].entry);
         if (!done && best > InpBeUsd && ModifySl(t, g_pos[i].entry)) SlMoved(i, g_pos[i].entry, "BE");
      }
   }
}

double DayPnl()
{
   MqlDateTime d; TimeToStruct(TimeCurrent(), d); d.hour = 0; d.min = 0; d.sec = 0;
   if (!HistorySelect(StructToTime(d), TimeCurrent() + 60)) return 0;
   double s = 0;
   for (int i = HistoryDealsTotal() - 1; i >= 0; i--) {
      ulong k = HistoryDealGetTicket(i);
      if (HistoryDealGetInteger(k, DEAL_MAGIC) != InpMagicNumber) continue;
      s += HistoryDealGetDouble(k, DEAL_PROFIT) + HistoryDealGetDouble(k, DEAL_COMMISSION) + HistoryDealGetDouble(k, DEAL_SWAP);
   }
   return s;
}

void TryEntry()
{
   if (g_pSide == 0 || ArraySize(g_pos) >= InpMaxPos || g_gSide != 0) return;
   if (InpNoNewMins > 0 && MinsToClose() <= InpNoNewMins) { g_skipClose++; DSkip(g_pSide, "too close to the day's close"); g_pSide = 0; return; }
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   double pip = Pip();
   int side = g_pSide;
   if (InpEntryMode == 2) {
      // liquidity sweep: price first runs the stops beyond the setup candle, then comes back
      double far = side > 0 ? g_pLow - InpSweepPips * pip : g_pHigh + InpSweepPips * pip;
      if (!g_swept && (side > 0 ? bid < far : ask > far)) { g_swept = true; g_sweepExt = side > 0 ? bid : ask; Log(StringFormat("SWEEP of the setup candle's %s at %s", side > 0 ? "low" : "high", Px(g_sweepExt))); }
      if (g_swept) g_sweepExt = side > 0 ? MathMin(g_sweepExt, bid) : MathMax(g_sweepExt, ask);
      if (!g_swept) return;
      bool go = InpSweepEntry == 0 ? (side > 0 ? bid > g_pLow : ask < g_pHigh)
                                   : (side > 0 ? bid > g_pHigh + InpBreakPips * pip : bid < g_pLow - InpBreakPips * pip);
      if (!go) return;
      if (InpMaxSpreadPts > 0 && (ask - bid) / _Point > InpMaxSpreadPts) return;
      g_pSide = 0; g_swept = false;
      DoEntry(side, side > 0 ? g_sweepExt - InpSweepSlPips * pip : g_sweepExt + InpSweepSlPips * pip);
      return;
   }
   bool hit = side > 0 ? (InpTrigBid ? bid : ask) > g_pHigh + InpBreakPips * pip : bid < g_pLow - InpBreakPips * pip;
   if (!hit) return;
   if (InpMaxSpreadPts > 0 && (ask - bid) / _Point > InpMaxSpreadPts) return;    // wait for a normal spread
   g_pSide = 0;
   if (InpEntryMode == 1) {
      // the break happened: now wait for the dip back into the setup candle
      g_aSide = side; g_aHigh = g_pHigh; g_aLow = g_pLow; g_aExit = g_pExit; g_aLeft = InpRetestBars;
      g_aLevel = side > 0 ? g_pHigh - InpRetestFrac * (g_pHigh - g_pLow) : g_pLow + InpRetestFrac * (g_pHigh - g_pLow);
      Log(StringFormat("BREAK %s -> waiting %d candle(s) for a dip to %s", side > 0 ? "up" : "down", InpRetestBars, Px(g_aLevel)));
      return;
   }
   // chart-test: the indicator's TOP / BOTTOM FILTER - where the entry sits in the last N CLOSED candles, judged at the break level
   string bands = side > 0 ? InpBandsB : InpBandsS;
   bool off = false;
   g_ck = -1;
   if (true) {
      int look = side > 0 ? InpRangeLook : InpRangeLookS;
      double hi = 0, lo = DBL_MAX;
      for (int k = 1; k <= look; k++) { hi = MathMax(hi, iHigh(_Symbol, PERIOD_CURRENT, k)); lo = MathMin(lo, iLow(_Symbol, PERIOD_CURRENT, k)); }
      double lvl = side > 0 ? g_pHigh + InpBreakPips * pip : g_pLow - InpBreakPips * pip, o0 = iOpen(_Symbol, PERIOD_CURRENT, 0);
      double px = side > 0 ? MathMax(lvl + 0.01, o0) : MathMin(lvl - 0.01, o0);
      double chase = hi > lo ? (side > 0 ? (px - lo) / (hi - lo) : (hi - px) / (hi - lo)) * 100 : 50;
      int bk = chase > 100 ? 20 : chase <= 0 ? 0 : MathMin((int)MathFloor(chase / 5), 19);
      g_ck = bk + (side > 0 ? 0 : 21);
      off = StringLen(bands) > bk && StringGetCharacter(bands, bk) == '0';
      if (off && InpBandOff == 0) { g_bandSkips++; DSkip(side, StringFormat("entry at %.0f%% of the range: unticked box", chase)); return; }
   }
   DoEntry(side, StopFor(side, side > 0 ? ask : bid, g_pHigh, g_pLow), off);
}

// mode 1: the dip after the break
void TryDip()
{
   if (g_aSide == 0 || ArraySize(g_pos) >= InpMaxPos || g_gSide != 0) return;
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   int side = g_aSide;
   if (side > 0 ? ask > g_aLevel : bid < g_aLevel) return;
   double sl = StopFor(side, side > 0 ? ask : bid, g_aHigh, g_aLow);
   g_aSide = 0;
   if (side > 0 ? bid <= sl : ask >= sl) { g_skipDip++; Log("dip went through the stop - skipped"); return; }
   g_pHigh = g_aHigh; g_pLow = g_aLow; g_pExit = g_aExit;
   DoEntry(side, sl);
}

// the stop for an entry at `en` from a setup candle [lo, hi]
double StopFor(int side, double en, double hi, double lo)
{
   double pip = Pip();
   if (InpDexStopMethod == 1) return side > 0 ? lo - InpDexPinBuffer : hi + InpDexPinBuffer;
   if (InpDexStopMethod == 2) {
      double atr = Buf(hDexAtr, 1);
      if (atr <= 0 || InpDexAtrMult <= 0) return 0;
      double distance = atr * InpDexAtrMult;
      return side > 0 ? en - distance : en + distance;
   }
   if (InpSlMode == 1) { double a = Buf(hAtr, 1) * InpSlAtrMult; return side > 0 ? en - a : en + a; }
   if (InpSlMode == 2) return side > 0 ? en - InpSlUsd : en + InpSlUsd;
   return side > 0 ? lo - InpSlPips * pip : hi + InpSlPips * pip;
}

int VolumeDigits(double step)
{
   for (int digits = 0; digits <= 8; digits++)
      if (MathAbs(step - NormalizeDouble(step, digits)) < 1e-10) return digits;
   return 8;
}

double DexterLotsFor(int side, double en, double sl, double &risk)
{
   risk = 0;
   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   double budget = equity * InpDexRiskPct / 100.0;
   double minimum = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double maximum = MathMin(SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX), InpMaxLots);
   double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   ENUM_ORDER_TYPE orderType = side > 0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   double oneLotPnl = 0;
   if (equity <= 0 || budget <= 0 || minimum <= 0 || maximum < minimum || step <= 0 ||
       !OrderCalcProfit(orderType, _Symbol, 1.0, en, sl, oneLotPnl) || oneLotPnl >= 0) {
      PrintFormat("[DEXTER RISK SKIP] invalid risk inputs/calculation | equity %.2f | budget %.2f | entry %.5f | stop %.5f | error %d",
                  equity, budget, en, sl, GetLastError());
      return 0;
   }

   double lots = MathFloor(MathMin(maximum, budget / MathAbs(oneLotPnl)) / step + 1e-10) * step;
   int digits = VolumeDigits(step);
   lots = NormalizeDouble(lots, digits);
   if (lots < minimum) {
      PrintFormat("[DEXTER RISK SKIP] minimum lot %.8f would exceed budget %.2f | minimum-stop loss %.2f",
                  minimum, budget, MathAbs(oneLotPnl) * minimum);
      return 0;
   }

   double margin = 0;
   while (lots >= minimum) {
      double pnl = 0;
      if (!OrderCalcProfit(orderType, _Symbol, lots, en, sl, pnl)) {
         PrintFormat("[DEXTER RISK SKIP] OrderCalcProfit failed for %.8f lots | error %d", lots, GetLastError());
         return 0;
      }
      if (MathAbs(pnl) <= budget + 1e-8 &&
          OrderCalcMargin(orderType, _Symbol, lots, en, margin) &&
          margin <= AccountInfoDouble(ACCOUNT_MARGIN_FREE) * 0.9) {
         risk = MathAbs(pnl);
         return lots;
      }
      lots = NormalizeDouble(lots - step, digits);
   }
   PrintFormat("[DEXTER RISK SKIP] no broker-valid volume fits risk budget %.2f and free margin", budget);
   return 0;
}

// lots for this trade: fixed, or InpRiskPct of equity (0 = skip)
double LotsFor(int side, double en, double sl)
{
   if (InpDexRiskSizing) { double risk = 0; return DexterLotsFor(side, en, sl, risk); }
   if (InpRiskPct <= 0) return InpLots;
   double eq = AccountInfoDouble(ACCOUNT_EQUITY);
   double tv = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE), ts = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP), mn = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   if (tv <= 0 || ts <= 0 || step <= 0) return InpLots;
   double perLot = MathAbs(en - sl) / ts * tv;                  // $ lost per 1 lot at the stop
   if (perLot <= 0) return 0;
   double lots = MathFloor(eq * InpRiskPct / 100.0 / perLot / step) * step;
   if (lots < mn) {
      if (InpMinLotRiskPct > 0 && mn * perLot > eq * InpMinLotRiskPct / 100.0) { g_skipMinLot++; return 0; }
      lots = mn;
   }
   lots = MathMin(lots, InpMaxLots);
   // margin: keep 10% free
   double m = 0;
   while (lots >= mn && OrderCalcMargin(side > 0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, _Symbol, lots, en, m) && m > AccountInfoDouble(ACCOUNT_MARGIN_FREE) * 0.9)
      lots = MathFloor((lots - step) / step) * step;
   if (lots < mn) { g_skipMinLot++; return 0; }
   return NormalizeDouble(lots, 2);
}

void DoEntry(int side, double sl, bool ghost = false)
{
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   double pip = Pip();
   double en = side > 0 ? ask : bid;
   if (InpDexStopMethod > 0) sl = StopFor(side, en, g_pHigh, g_pLow);
   g_vEn = en; g_vSl = sl; g_vTp = InpFixTpPips > 0 ? en + side * InpFixTpPips * pip : 0;   // v1.40: what a skip in this call would have traded
   if (sl <= 0 || (side > 0 ? sl >= en : sl <= en)) {
      DSkip(side, "experiment stop could not be calculated on the correct side of entry");
      g_vEn = 0;
      return;
   }
   if (InpMaxRiskUsd > 0 && MathAbs(en - sl) > InpMaxRiskUsd) { g_skipRisk++; DSkip(side, StringFormat("stop too far ($%.2f > $%.2f)", MathAbs(en - sl), InpMaxRiskUsd)); return; }
   // v1.24 gates: trend strength (ADX) and the volatility band (ATR of the last closed candle)
   if (hAdx != INVALID_HANDLE && Buf(hAdx, 1) < InpAdxMin) { g_skipAdx++; DSkip(side, StringFormat("ADX %.1f below %.1f (ranging)", Buf(hAdx, 1), InpAdxMin)); return; }
   if ((InpAtrMinUsd > 0 && Buf(hAtr, 1) < InpAtrMinUsd) || (InpAtrMaxUsd > 0 && Buf(hAtr, 1) > InpAtrMaxUsd)) { g_skipVol++; DSkip(side, StringFormat("ATR $%.2f outside the band", Buf(hAtr, 1))); return; }
   double tp = 0;
   bool noTp = false, resTp1 = false;
   int nxE = 0;
   if (InpExitMode == 1) {                 // v1.25: the nearer EMA beyond the entry, from the LIVE EMAs (the forming candle)
      double l9 = Ema(9, 0), l50 = Ema(50, 0);
      bool b9 = side > 0 ? l9 > en : l9 < en, b50 = side > 0 ? l50 > en : l50 < en;
      nxE = b9 && b50 ? (MathAbs(l9 - en) <= MathAbs(l50 - en) ? 9 : 50) : b9 ? 9 : b50 ? 50 : -1;
   } else if (InpExitMode == 2) nxE = -2;
   else if (side < 0) {
      double sup = LastSupport(bid - InpMinTpPips * pip);
      if (sup <= 0) { g_skipSup++; DSkip(side, "no support below to target"); return; }
      tp = sup + InpShortTpPips * pip;
      if (InpMaxTpPips > 0 && bid - tp > InpMaxTpPips * pip) { g_skipSup++; DSkip(side, "support too far"); return; }
   } else {
      noTp = Ema(g_pExit, 0) - InpLongTpPips * pip < en + InpMinTpPips * pip;
      if (noTp && InpLongResTp1 && InpLongTouch == 1) {
         double res = LastResistance(en + InpMinTpPips * pip);
         if (res > 0) { tp = res; noTp = false; resTp1 = true; }
      }
   }
   bool rideShort = side < 0 && TrailOn(-1) && InpRide && InpFixTpPips <= 0;
   if (InpFixTpPips > 0) { tp = side > 0 ? en + InpFixTpPips * pip : en - InpFixTpPips * pip; noTp = false; }
   if (XOn() && InpXLossCap > 0 && nxE != 0 && MathAbs(en - sl) > InpXLossCap) sl = side > 0 ? en - InpXLossCap : en + InpXLossCap;   // v1.31: the stop never beyond $X
   { MqlDateTime hd; TimeToStruct(TimeCurrent(), hd);          // v1.37 InpHours: this entry hour is unticked
     if (StringLen(InpHours) >= 24 && StringGetCharacter(InpHours, hd.hour) == '0') { DSkip(side, "entry hour unticked (InpHours)"); return; } }
   { string why = "";                                          // v1.38 range-box families (Turtle TV range-boxes page)
     if (RbSkip(side, en, why)) { g_skipRb++; DSkip(side, why); return; } }
   if (InpMicroLog) {                                         // v1.38: every entry's gate scores, for the Python parity check
      double v = -1, f = 0; Vpin(side, v, f);
      int h = FileOpen("saad_micro_log.csv", FILE_READ | FILE_WRITE | FILE_CSV | FILE_COMMON | FILE_ANSI, ',');
      double c, sc_; RbKelt(c, sc_); int bk = RbBox(RbEdgesKelt, c, sc_, en); RbVa(c, sc_); int bv = RbBox(RbEdgesVa, c, sc_, en);
      RbVwap(c, sc_); int bw = RbBox(RbEdgesVwap, c, sc_, en); RbAsia(c, sc_); int ba = RbBox(RbEdgesAsia, c, sc_, en); RbIb(c, sc_); int bi = RbBox(RbEdgesIb, c, sc_, en);
      if (h != INVALID_HANDLE) { FileSeek(h, 0, SEEK_END); FileWrite(h, (long)TimeCurrent(), side, DtwScore(side), v, f, HmmToxic(), en, bk, bv, bw, ba, bi); FileClose(h); }
   }
   if (InpMicroDtw) {                                         // v1.38 microstructure gates
      double sc = DtwScore(side);
      if (sc >= InpDtwThresh) { g_skipDtw++; DSkip(side, StringFormat("DTW: %.0f%% of the %d nearest past paths lost", 100 * sc, InpDtwK)); return; }
   }
   if (InpMicroVpin) {
      double v = 0, f = 0;
      if (Vpin(side, v, f) && v >= InpVpinMin && f <= -InpVpinFlow) { g_skipVpin++; DSkip(side, StringFormat("VPIN %.3f, flow %.2f against", v, f)); return; }
   }
   if (InpMicroHmm) {
      double pt = HmmToxic();
      if (pt > InpHmmThresh) { g_skipHmm++; DSkip(side, StringFormat("HMM: P(toxic regime) %.2f", pt)); return; }
   }
   if (InpMlFilter) {                                          // v1.39 ML gate: the stacked model's verdict for the last closed M15 candle
      if (!MlBar()) { g_mlNoP++; DSkip(side, "ML: no probability for this candle yet"); return; }
      double pm = side > 0 ? g_mlUp : g_mlDn;
      if (pm <= InpMlThresh) { g_skipMl++; DSkip(side, StringFormat("ML: P(%s) %.3f not above %.2f", side > 0 ? "up" : "down", pm, InpMlThresh)); return; }
   }
   g_vEn = 0;        // from here on this entry is traded (or ghosted), not skipped
   if (ghost) {      // chart-test: stand aside - the trade runs unseen (same stop and exit), no new trade until it ends
      g_gSide = side; g_gEntry = en; g_gSl = sl; g_gNxE = nxE; g_gExitE = g_pExit; g_gTp = tp; g_gNoTp = noTp; g_gTime = TimeCurrent(); g_ghosts++;
      EV("ghost", TimeCurrent(), side, en, sl, nxE, g_ck, g_pTime, 0, g_pDesc);
      return;
   }
   double dexterRisk = 0;
   double lots = InpDexRiskSizing ? DexterLotsFor(side, en, sl, dexterRisk) : LotsFor(side, en, sl);
   if (lots <= 0) { DSkip(side, "even the minimum lot risks too much of this account"); return; }
   if (InpErSize && !InpDexRiskSizing && InpRiskPct <= 0) {   // v1.37 ER sizing: choppy setups bigger, clean ones smaller
      double er = ErNow(InpErSizeLook);
      lots = er <= InpErLo ? InpErLotsLo : er >= InpErHi ? InpErLotsHi : lots;
   }
   if (InpDexRiskSizing)
      PrintFormat("[DEXTER RISK] %s | stop distance %.5f | stop %.5f | lots %.8f | estimated loss %.2f / budget %.2f",
                  side > 0 ? "BUY" : "SELL", MathAbs(en - sl), sl, lots, dexterRisk,
                  AccountInfoDouble(ACCOUNT_EQUITY) * InpDexRiskPct / 100.0);
   double probeAdd = 0;   // v1.36 probe entry: open small, the rest waits for confirmation (ProbeTick)
   if (InpProbeMode > 0 && InpProbeLots > 0 && lots > InpProbeLots + 0.005) { probeAdd = NormalizeDouble(lots - InpProbeLots, 2); lots = InpProbeLots; }
   bool ok = side > 0 ? trade.Buy(lots, _Symbol, 0, NormalizeDouble(sl, _Digits), InpFixTpPips > 0 ? NormalizeDouble(tp, _Digits) : 0, EA_COMMENT + " BUY")
                      : trade.Sell(lots, _Symbol, 0, NormalizeDouble(sl, _Digits), rideShort ? 0 : NormalizeDouble(tp, _Digits), EA_COMMENT + " SELL");
   if (!ok) {        // v1.35: a refused order is never silent (the account ran out of margin in the tester and nothing said so)
      PrintFormat("[ORDER REJECTED] %s %s %.2f lots | Retcode: %d | Comment: %s | Free margin: %.2f",
                  _Symbol, side > 0 ? "BUY" : "SELL", lots, trade.ResultRetcode(), trade.ResultComment(), AccountInfoDouble(ACCOUNT_MARGIN_FREE));
      return;
   }
   ulong t = trade.ResultOrder();
   ulong deal = trade.ResultDeal();
   if (deal > 0 && HistoryDealSelect(deal)) t = (ulong)HistoryDealGetInteger(deal, DEAL_POSITION_ID);
   PosState p;
   p.ticket = t; p.side = side; p.entry = trade.ResultPrice() > 0 ? trade.ResultPrice() : en; p.tp = tp;
   p.nxE = nxE;
   p.exitE = g_pExit; p.noTp = noTp; p.resTp1 = resTp1; p.ride = side > 0 && (noTp || (resTp1 && InpResTp1Ride)) && TrailOn(1) && InpFixTpPips <= 0;
   p.entryTime = TimeCurrent(); p.best = p.entry;
   p.num = ++g_num; p.slNow = NormalizeDouble(sl, _Digits); p.slFrom = p.entryTime; p.why = ""; p.usdTrail = false; p.tpNext = 0; p.tpStage = 1; p.setup = ""; p.sl0 = p.slNow; p.risk = 0; p.tp1 = ""; p.tp1At = 0; p.tps = ""; p.ctcAt = 0; p.moves = 0; p.mfe = 0;
   p.setup = g_pDesc; p.sl0 = p.slNow; p.mfe = p.entry;
   p.xr0 = MathAbs(p.entry - sl); p.xorl = lots; p.xp1 = false; p.xp2 = false; p.xcxn = 0; p.xfbn = 0; p.xltp = 0; p.xlp = false;
   p.pAdd = probeAdd; p.pEn0 = p.entry; p.pDip = false;
   if (InpXTgt >= 2 && nxE != 0) p.xltp = p.entry + side * (InpXTgt == 2 ? InpXTgtK * p.xr0 : InpXTgt == 3 ? InpXTgtK * Buf(hAtr, 1) : InpXTgtK);
   p.risk = MathAbs(p.entry - sl) * lots * SymbolInfoDouble(_Symbol, SYMBOL_TRADE_CONTRACT_SIZE);
   p.tp1 = nxE > 0 ? StringFormat("touch of the %d EMA (now %.2f), all closed", nxE == 9 ? InpEmaFast : InpEmaSlow, Ema(nxE, 0))
         : nxE == -1 ? StringFormat("no EMA beyond the entry: out after a close back across the %d EMA", InpEmaFast)
         : nxE == -2 ? StringFormat("no target: out after a close back across the %d EMA", InpEmaSlow)
         : side > 0 ? (noTp ? "none (exit EMA below entry, no resistance above) - trailing from entry"
                            : resTp1 ? StringFormat("next resistance %.2f (the %d EMA is below the entry)", tp, g_pExit)
                            : StringFormat("touch of the %d EMA (now %.2f)", g_pExit, Ema(g_pExit, 0)))
                    : StringFormat("last support %.2f", tp);
   int n = ArraySize(g_pos); ArrayResize(g_pos, n + 1); g_pos[n] = p;
   g_entries++;
   EV("entry", p.entryTime, side, p.entry, p.sl0, nxE, g_ck, g_pTime, p.num, p.tp1 + " | " + p.setup);
   Log(StringFormat("ENTRY #%d %s %.2f lots @ %s | SL %s (risk $%.2f) | TP1 %s | setup: %s",
                    p.num, side > 0 ? "BUY" : "SELL", lots, Px(p.entry), Px(p.sl0), p.risk, p.tp1, p.setup));
   if (Drawing()) {
      string tpTxt = side > 0 ? (noTp ? "none - trailing from entry" : resTp1 ? StringFormat("%.2f (next resistance)", tp)
                                                                               : StringFormat("touch of the %d EMA", g_pExit))
                              : StringFormat("%.2f (last support)", tp);
      double risk = p.risk;
      DArrow(p.entryTime, p.entry, side);
      Callout(p.entryTime, p.entry, side < 0, 3.0,
            StringFormat("%s #%d @ %.2f", side > 0 ? "BUY" : "SELL", p.num, p.entry), side > 0 ? InpLongColor : InpShortColor, 10,
            StringFormat("%s #%d  entry %.2f | SL %.2f (-$%.2f) | TP %s | %s", side > 0 ? "BUY" : "SELL", p.num, p.entry, sl, risk, tpTxt, g_pDesc));
      DText(p.entryTime, sl, StringFormat("SL %.2f", sl), InpSlTextColor, 7, side > 0 ? ANCHOR_LEFT_UPPER : ANCHOR_LEFT_LOWER);
      if (side < 0) {
         DLine(p.entryTime, tp, p.entryTime + 8 * PeriodSeconds(), tp, clrLime, STYLE_DASH, 1, "TP: last support");
         DText(p.entryTime, tp, StringFormat("TP %.2f (last support)", tp), InpTpTextColor, 7, ANCHOR_LEFT_UPPER);
      } else if (resTp1) {
         DLine(p.entryTime, tp, p.entryTime + 8 * PeriodSeconds(), tp, clrLime, STYLE_DASH, 1, "TP1: next resistance");
         DText(p.entryTime, tp, StringFormat("TP1 %.2f (next resistance)", tp), InpTpTextColor, 7, ANCHOR_LEFT_LOWER);
      } else if (!noTp)
         DText(p.entryTime + PeriodSeconds(), Ema(g_pExit, 0), StringFormat("TP1: touch of the %d EMA", g_pExit), InpTpTextColor, 7, ANCHOR_LEFT_LOWER);
   }
   if (InpVerbose) PrintFormat("[SAAD] %s at %.2f | SL %.2f | TP %s", side > 0 ? "BUY" : "SELL", p.entry, sl,
                               side > 0 ? (noTp ? "none (trail)" : StringFormat("EMA%d", g_pExit)) : DoubleToString(tp, 2));
}

void DayCloseCheck()
{
   if (InpCloseLossMins <= 0 || ArraySize(g_pos) == 0 || MinsToClose() > InpCloseLossMins) return;
   for (int i = ArraySize(g_pos) - 1; i >= 0; i--) {
      if (!PositionSelectByTicket(g_pos[i].ticket)) continue;
      double pl = PositionGetDouble(POSITION_PROFIT) + PositionGetDouble(POSITION_SWAP);
      if (pl < 0) {
         g_pos[i].why = "day close, in loss";
         Log(StringFormat("#%d day close in %d min and the trade is $%.2f down -> shutting it", g_pos[i].num, MinsToClose(), pl));
         if (trade.PositionClose(g_pos[i].ticket)) g_closeLoss++;
      }
   }
}

// chart-test: the ghost's exit, tick by tick (the indicator runs it through the same engine as a real trade)
void GhostTick()
{
   if (g_gSide == 0) return;
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   int s = g_gSide;
   bool end = s > 0 ? bid <= g_gSl : ask >= g_gSl;
   string gwhy = "stop loss";
   if (!end && g_gNxE > 0) { end = s > 0 ? bid >= Ema(g_gNxE, 0) : ask <= Ema(g_gNxE, 0); gwhy = "next EMA touched"; }
   if (!end && g_gNxE == 0) {                    // the v1.23 exits, simplified: TP1 reached ends it
      if (s > 0 && !g_gNoTp) { double tg = Ema(g_gExitE, 0) - InpLongTpPips * Pip(); end = tg > g_gEntry && bid >= tg; }
      if (s < 0 && g_gTp > 0) end = bid <= g_gTp;
   }
   if (!end && InpCloseLossMins > 0 && MinsToClose() <= InpCloseLossMins) { end = s > 0 ? bid < g_gEntry : ask > g_gEntry; gwhy = "day close, in loss"; }
   if (end) { EV("ghost_end", TimeCurrent(), s, s > 0 ? bid : ask, g_gEntry, 0, 0, g_gTime, 0, gwhy); g_gSide = 0; }
}

void GhostBar()
{
   if (g_gSide == 0 || g_gTime >= iTime(_Symbol, PERIOD_CURRENT, 1)) return;     // like the indicator: not on the entry candle's own close
   int ce = g_gNxE == -1 ? 9 : g_gNxE == -2 ? 50 : 0;
   if (ce == 0 && g_gNxE == 0 && g_gSide > 0 && g_gNoTp) ce = g_gExitE;     // v1.29: a no-target LONG ends like the trade (it could last forever)
   double c1 = iClose(_Symbol, PERIOD_CURRENT, 1);
   if (ce > 0 && (g_gSide > 0 ? c1 < Ema(ce, 1) : c1 > Ema(ce, 1))) {
      EV("ghost_end", TimeCurrent(), g_gSide, g_gSide > 0 ? SymbolInfoDouble(_Symbol, SYMBOL_BID) : SymbolInfoDouble(_Symbol, SYMBOL_ASK), g_gEntry, 0, 0, g_gTime, 0,
         StringFormat("closed back across the %d EMA", ce == 9 ? InpEmaFast : InpEmaSlow));
      g_gSide = 0;
   }
}

void OnTick()
{
   ExM1();
   MqlDateTime dn; TimeToStruct(TimeCurrent(), dn);
   if (dn.day_of_year != g_dayKey) { g_dayKey = dn.day_of_year; g_dayStartEq = AccountInfoDouble(ACCOUNT_EQUITY); }
   SyncPos();
   DayCloseCheck();
   SyncPos();
   ProbeTick();
   ManageTick();
   GhostTick();
   VirtTick();
   SyncPos();
   datetime bar = iTime(_Symbol, PERIOD_CURRENT, 0);
   if (bar != g_lastBar) {
      g_lastBar = bar;
      ExBar();
      if (InpMlFilter || InpMlLog) MlBar();   // v1.39: the model's verdict for the candle that just closed (a row per candle when InpMlLog)
      if (Bars(_Symbol, PERIOD_CURRENT) >= InpEmaSlow * 2 + 20) {
         ManageBar();
         GhostBar();
         SyncPos();
         // the waiting setup: a gap in time cancels it, otherwise one fewer candle to break
         if (g_aSide != 0) {
            if (InpGapCancel && iTime(_Symbol, PERIOD_CURRENT, 0) - iTime(_Symbol, PERIOD_CURRENT, 1) > PeriodSeconds() * 3 / 2) { g_aSide = 0; g_skipDip++; }
            else if (--g_aLeft <= 0) { g_aSide = 0; g_skipDip++; Log("no dip within the window - skipped"); }
         }
         if (g_pSide != 0 && InpEntryMode == 2 && g_pLeft <= 1) { if (!g_swept) g_skipSweep++; }
         if (g_pSide != 0) {
            if (InpGapCancel && iTime(_Symbol, PERIOD_CURRENT, 0) - iTime(_Symbol, PERIOD_CURRENT, 1) > PeriodSeconds() * 3 / 2) { g_skipGap++; DSkip(g_pSide, "market closed in between"); g_pSide = 0; }
            else if (--g_pLeft <= 0) { g_skipBreak++; DSkip(g_pSide, StringFormat("%s not broken in %d candle%s", g_pSide > 0 ? "high" : "low", InpBreakBars, InpBreakBars > 1 ? "s" : "")); g_pSide = 0; }
         }
         DetectSetup();
      }
   }
   TryEntry();
   TryDip();
}

// a new setup on the candle that just closed
datetime g_coolUntil = 0;
void CheckCooldown()
{
   static int seen = 0;
   if (InpCoolBars <= 0) return;
   if (!HistorySelect(TimeCurrent() - 86400 * 3, TimeCurrent() + 60)) return;
   int n = HistoryDealsTotal();
   if (n == seen) return;
   seen = n;
   for (int i = n - 1; i >= 0; i--) {
      ulong k = HistoryDealGetTicket(i);
      if (HistoryDealGetInteger(k, DEAL_MAGIC) != InpMagicNumber || HistoryDealGetInteger(k, DEAL_ENTRY) != DEAL_ENTRY_OUT) continue;
      if (HistoryDealGetDouble(k, DEAL_PROFIT) < 0) g_coolUntil = MathMax(g_coolUntil, (datetime)HistoryDealGetInteger(k, DEAL_TIME) + InpCoolBars * PeriodSeconds());
      break;
   }
}

void DetectSetup()
{
   if (InpNoNewMins > 0 && MinsToClose() <= InpNoNewMins) return;   // too close to the day's close
   CheckCooldown();
   if (TimeCurrent() < g_coolUntil) return;
   int shape = Shape(1);
   if (shape == 0) return;
   MqlDateTime dt; TimeToStruct(iTime(_Symbol, PERIOD_CURRENT, 1), dt);
   if (dt.hour < InpSessFrom || dt.hour >= InpSessTo) return;
   if (InpSkipDow >= 0 && dt.day_of_week == InpSkipDow) return;
   double e9 = Buf(hFast, 1), e50 = Buf(hSlow, 1);
   if (e9 <= 0 || e50 <= 0) return;
   double h = iHigh(_Symbol, PERIOD_CURRENT, 1), l = iLow(_Symbol, PERIOD_CURRENT, 1);
   double o = iOpen(_Symbol, PERIOD_CURRENT, 1), c = iClose(_Symbol, PERIOD_CURRENT, 1);

   if (InpSkipBothEma && MathMin(e9, e50) >= l - InpTouchPips * Pip() && MathMax(e9, e50) <= h + InpTouchPips * Pip()) return;   // the candle touches both EMAs
   bool on9L = OnLine(1, e9, 1), on50L = OnLine(1, e50, 1);
   bool rulesOk = InpLongRule != 1 && on9L  && !(InpLongExitAbove && e50 <= h);
   bool invOk   = InpLongRule != 0 && on50L && !(InpLongExitAbove && e9 <= h);
   bool longLine = rulesOk || invOk;
   bool shortLine = InpShortLine == 0 ? OnLine(1, e50, -1) : InpShortLine == 1 ? OnLine(1, e9, -1) : (OnLine(1, e50, -1) || OnLine(1, e9, -1));
   bool longOk  = InpBuys && longLine && (shape == 1 || (shape == 2 && (!shortLine || c >= o)));
   bool shortOk = InpSells && shortLine && (shape == -1 || shape == 2) && !longOk;
   if (!longOk && !shortOk) return;
   if (Choppy()) {
      g_chop++;
      if (InpDrawSkips) Callout(iTime(_Symbol, PERIOD_CURRENT, 1), longOk ? l : h, !longOk, 1.0, "skip: choppy", clrDimGray, 7);
      return;
   }
   int side = longOk ? 1 : -1;

   if (hHtf != INVALID_HANDLE) {
      // the last CLOSED higher-timeframe candle: price on the trade's side of its EMA, and the EMA moving that way
      double hc = iClose(_Symbol, g_htf, 1), he1 = Buf(hHtf, 1), he2 = Buf(hHtf, 2);
      bool ok = side > 0 ? (hc > he1 && he1 > he2) : (hc < he1 && he1 < he2);
      if (he1 <= 0 || he2 <= 0 || !ok) { g_filtered++; return; }
   }
   if ((InpTrendAlign && (side > 0 ? e9 <= e50 : e9 >= e50)) ||
       (InpPriceSide && (side > 0 ? c <= e50 : c >= e50)) ||
       (InpSlopePips > 0 && (Buf(hSlow, 1) - Buf(hSlow, 1 + InpSlopeLook)) * side < InpSlopePips * Pip()) ||
       (InpEmaGapPips > 0 && MathAbs(e9 - e50) < InpEmaGapPips * Pip())) { g_filtered++; return; }

   if (InpDayLossUsd > 0 || InpDayTargetUsd > 0) {
      double d = DayPnl();
      if ((InpDayLossUsd > 0 && d <= -InpDayLossUsd) || (InpDayTargetUsd > 0 && d >= InpDayTargetUsd)) { g_dayStop++; return; }
   }
   if (InpDayLossPct > 0 && AccountInfoDouble(ACCOUNT_EQUITY) <= g_dayStartEq * (1 - InpDayLossPct / 100.0)) { g_dayLossStop++; return; }
   if (ArraySize(g_pos) >= InpMaxPos || g_gSide != 0 || ((g_pSide != 0 || g_aSide != 0) && !InpReplace)) { g_busy++; return; }
   if (ArraySize(g_pos) > 0 && InpExtraDir != 0) {
      bool same = g_pos[0].side == side;
      if ((InpExtraDir == 1 && !same) || (InpExtraDir == 2 && same)) { g_busy++; return; }
   }

   g_pSide = side; g_pHigh = h; g_pLow = l; g_pLeft = InpEntryMode == 2 ? InpSweepBars : InpBreakBars; g_setups++; g_swept = false; g_aSide = 0;
   g_pExit = side > 0 ? (rulesOk ? 50 : 9) : 0;
   string kindTxt = g_kind == 1 ? "PIN BAR" : g_kind == 2 ? (side > 0 ? "HAMMER" : "SHOOTING STAR") : "MARUBOZU";
   string lineTxt = side > 0 ? (rulesOk ? "9 EMA" : "50 EMA") : (OnLine(1, e9, -1) ? "9 EMA" : "50 EMA");
   g_pTime = iTime(_Symbol, PERIOD_CURRENT, 1);
   g_pDesc = StringFormat("%s %s on the %s%s", side > 0 ? "LONG" : "SHORT", kindTxt, lineTxt,
                          side > 0 ? (rulesOk ? " (exit at 50 EMA)" : " (exit at 9 EMA)") : " (TP last support)");
   EV("setup", g_pTime, side, h, l, side > 0 ? h + InpBreakPips * Pip() : l - InpBreakPips * Pip(), g_kind, g_pTime, 0, g_pDesc);
   Log(StringFormat("SETUP %s | candle %s H %s L %s | waiting 1 candle for a break %s %s", g_pDesc, Ts(g_pTime), Px(h), Px(l),
                    side > 0 ? "above" : "below", Px(side > 0 ? h + InpBreakPips * Pip() : l - InpBreakPips * Pip())));
   if (Drawing()) {
      double lvl = side > 0 ? h + InpBreakPips * Pip() : l - InpBreakPips * Pip();
      color sc = side > 0 ? InpLongColor : InpShortColor;
      DBox(g_pTime, h, g_pTime + PeriodSeconds(), l, sc);
      DLine(g_pTime, lvl, g_pTime + (InpBreakBars + 1) * PeriodSeconds(), lvl, sc, STYLE_DOT, 1, "break level");
      Callout(g_pTime + PeriodSeconds() / 2, side > 0 ? h : l, side > 0, 2.5,
              StringFormat("SETUP %s: %s on %s", side > 0 ? "LONG" : "SHORT", kindTxt, lineTxt), InpSetupTextColor, 9,
              StringFormat("%s | wait max %d candle(s) for a break %s %.2f", g_pDesc, InpBreakBars, side > 0 ? "above" : "below", lvl));
   }
   if (InpVerbose) PrintFormat("[SAAD] %s setup (%s) on %s | waiting for %s %.2f", side > 0 ? "LONG" : "SHORT",
                               g_kind == 1 ? "pin" : g_kind == 2 ? "hammer/star" : "marubozu",
                               side > 0 ? (rulesOk ? "9 EMA, exit 50" : "50 EMA, exit 9") : "EMA", side > 0 ? ">" : "<", side > 0 ? h : l);
}
