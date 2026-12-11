https://www.youtube.com/@RileyColeman <- The following is our findings about his strategy: 

Riley Coleman trades an indicator-free, top-down **15-minute to 1-minute price-action reversal strategy** on S&P 500 (**ES/MES**) and Nasdaq (**NQ/MNQ**) futures—primarily around the New York session open—built around his **5-Step Entry Checklist**:

1. **Map 15-Minute Key Levels & Check News:** Mark clean 15-minute support and resistance zones where price has previously reversed aggressively, and check an economic calendar (such as Forex Factory) to avoid entering directly ahead of high-impact news releases.
2. **Wait for an "Unhealthy" (Climactic) Move:** Let price reach a 15-minute level via an overextended, high-velocity push—what he calls an *unhealthy* or *climactic* move—where price stretches too far, too fast (often sweeping stops beyond the zone and leaving a Fair Value Gap). He favors sharp selloffs into support because downside liquidation snaps back fastest.
3. **Drop to the 1-Minute Chart for a Trigger:** Avoid catching a falling knife on the initial touch. Switch to the 1-minute timeframe and wait for one of two specific reversal structures:
* **Failed Breakout (Liquidity Sweep):** Price pushes past the 15-minute boundary, traps late breakout traders, and immediately closes back inside the level.
* **Retest Reversal:** Price rejects the level, shifts minor 1-minute market structure, and pulls back to retest the zone without printing a new extreme.


4. **Confirm Momentum & Filter Out Chop:** Execute only after a decisive 1-minute confirmation candle closes back in the reversal direction, skipping tight, overlapping price action (*excessive chop*) where breakouts and snapbacks lack follow-through.
5. **Anchor Stop Loss & Target 1:2 to 1:3 R:R:** Place the stop loss tightly just past the extreme wick of the sweep or reversal pivot, and aim for **2x to 3x risk** (1:2 to 1:3 risk-to-reward). At a 1:2.5 or 1:3 payoff, the math stays profitable even with a 30–40% win rate.

One caveat if you plan to model or automate it: terms like "unhealthy move" and "excessive chop" rely heavily on subjective visual context—independent mechanical backtests of his 1-minute rules typically land around a 42% win rate, so strict stop placement and letting winners reach at least 2R are what carry the edge.

You can watch him walk through this exact checklist on live futures charts in [Riley Coleman's Live 5-Step Strategy Session](https://www.youtube.com/watch?v=TvozDFj5-qE), which demonstrates how he filters key levels and times 1-minute entries in real time.

-------------------------------

Across the three videos by **Riley Coleman** (executed on **NinjaTrader**), the strategy is a **counter-trend reversal system** traded exclusively at higher-timeframe extremes during the first 30 to 60 minutes after the US market open:

* *How I'd Trade $4 Into $2,000 In Only 5 Days* — [http://www.youtube.com/watch?v=-xuQXmQWMCk](http://www.youtube.com/watch?v=-xuQXmQWMCk)
* *I Turned $50 Into $21,873 In 10 Trades* — [http://www.youtube.com/watch?v=oDK0hbAMWbU](http://www.youtube.com/watch?v=oDK0hbAMWbU)
* *If You Only Have $50, Do This Every Morning* — [http://www.youtube.com/watch?v=ZUZcjU0OTV4](http://www.youtube.com/watch?v=ZUZcjU0OTV4)

---

## 1. Instruments, Timeframes & Session Rules

* **Primary Markets:** S&P 500 Futures (`ES` / Micro `MES`) and NASDAQ-100 Futures (`NQ` / Micro `MNQ`), with secondary application to Gold Futures (`GC` / Micro `MGC`).
* **Directional Bias:** **Reversal trades only** (fading moves into major resistance or support). Continuation and breakout entries are explicitly excluded.
* **Multi-Timeframe Stack:**
* **15-Minute Chart:** Defines overall market regime (sideways/choppy range vs. strong trend) and major Support & Resistance zones.
* **5-Minute Chart:** Identifies overextended moves via price voids/Fair Value Gaps (also used as a slower execution chart).
* **1-Minute Chart:** Primary execution timeframe for structure breaks, candlestick confirmation, and stop-market entries.


* **Trading Window:** Pre-market chart markup begins around **9:15 AM EST** ahead of the **9:30 AM EST** US open. Active execution lasts **30 to 60 minutes**; if the checklist does not trigger, trading stops for the day.

---

## 2. Pre-Market Preparation Rules

### Economic News Filter

1. Open the **Forex Factory** calendar set to **Eastern Standard Time (EST)** and filter to **USD (US-only)** events.
2. Flag **Red (High Impact)** and **Orange (Medium Impact)** releases—especially at **9:45 AM EST** and **10:00 AM EST**, or clusters of simultaneous releases—as volatility catalysts that frequently trigger reversals or rapid spikes into targets.

### 5 Rules for Drawing Valid Support & Resistance Zones (15-Minute Chart)

1. **Higher-Timeframe Only:** Map levels exclusively on the **15-minute chart** (15x the 1-minute execution timeframe), ignoring minor 1-minute swings.
2. **Market Extremes & Round Numbers:** Focus on outer multi-day extremes, overnight highs/lows, pre-market highs/lows, and major psychological round numbers (e.g., `6900` or `7000` on `ES`).
3. **Minimum Two Touches:** Require at least **2 clean prior rejections** to validate a horizontal level or diagonal trendline (including opening wedge boundaries). Single-touch highs/lows are discarded as weak.
4. **Aggressive Rejection Velocity:** Prioritize levels where price previously reversed fast and cleanly rather than grinding sideways.
5. **Draw Zones, Not Single Lines:** Mark rectangular zones spanning from the **extreme wick high/low** to the **candle bodies/closes** where reversals occurred. Price is allowed to briefly pierce a zone (**failed breakout**) without invalidating the setup.

---

## 3. The 5-Step Entry Checklist

Every condition below must align before placing an order:

| Step | Criterion | Exact Rule / Visual Confirmation |
| --- | --- | --- |
| **1. Location** | **15-Minute Extreme Zone** | Price reaches a pre-marked 15-minute support/resistance zone or multi-touch trendline—ideally producing a **failed breakout** (wicking beyond a prior swing high/low and stalling) within a broader sideways/choppy range. |
| **2. Catalyst** | **"Unhealthy" Move** | Price arrives at the zone via a rapid, parabolic spike with little to no pullbacks (covering in minutes what normally takes hours), leaving a low-volume void or **5-minute Fair Value Gap (FVG)** box likely to snap back. |
| **3. Timing** | **Post-Open Reversal Window** | The stall or flush occurs near the **9:45 AM EST** (15 min post-open) or **10:00 AM EST** (30 min post-open) reversal windows. |
| **4. Structure** | **Broken 1-Minute Trend** | On the **1-minute chart**, the trend into the level breaks: price pierces the tight 1-minute trendline, stalls sideways, and shifts swing structure (**lower low + failed lower high** for shorts; **higher low / double bottom / inverse head-and-shoulders** for longs). |
| **5. Trigger** | **Confirmation Candle + Stop Order** | A strong rejection/reversal candle prints in the new direction. Enter via a **Stop Market order (`Sell STP` / `Buy STP`)** placed just beyond the confirmation candle or micro-swing low/high (never a limit order) so entry triggers only on confirmed momentum. *(In choppy conditions, wait for a brief pullback after the initial break before placing the stop order.)* |

---

## 4. Risk, Sizing & Profit Targets

* **Account Scaling:** Begin on a simulator/demo account, then trade **Micro contracts (`MES` / `MNQ`)** risking **$50 or less per trade**, scaling contract quantity gradually only after consistent execution (up to standard `ES` contracts risking ~$1,300–$1,500 per trade).
* **Initial Stop-Loss:** Placed strictly beyond the structural swing extreme that formed the reversal (above the swing high for shorts; below the swing low for longs).
* **Reward-to-Risk Ratio:** Minimum **1-to-2 (2R)** to **1-to-3 (3R)** target, keeping the math profitable at a **30% to 40% win rate**.
* **Primary Structural Target:** The **origin of the unhealthy move** (most commonly the **9:30 AM EST market open** price or the opposite 15-minute range boundary).

---

## 5. Trade Management & Exit Rules

### Fixed Rule (Recommended for Beginners)

* Set a hard **2R or 3R limit take-profit** and move the stop-loss to **breakeven** once price reaches **1R to 1.5R** in profit.

### Fluid Live Management Rules

1. **Breakeven Protection:** Move the stop to breakeven once price moves ~1x–1.5x risk or breaks an intermediate minor support/resistance shelf, preventing range-bound bounces from turning into losses.
2. **Partial Scale-Out:** When trading multi-contract size, close **50% to two-thirds** of the position on a fast initial spike into a minor level and leave the remaining runner at breakeven.
3. **Adaptive Trailing Stop:**
* **Steady, Stair-Stepping Trend:** Trail the stop behind each newly confirmed 1-minute **swing high/low** to survive normal pullbacks.
* **Fast, Parabolic Acceleration:** Once the trade accelerates rapidly (becoming an "unhealthy" move in your favor) and approaches **3R** or a major 15-minute zone, switch to a **candle-by-candle trailing stop** (above the prior 1-minute candle's high for shorts; below the prior candle's low for longs) to lock in gains before a sharp snapback.


4. **Pre-News Limit Orders:** If holding a profitable position into scheduled **10:00 AM EST** news, place a resting **limit order** at the major structural target to capture sudden news spikes while keeping the stop at breakeven.


---------------------------------------------------------


# Implementation Specification: Multi-Timeframe Open Reversal Strategy

Implement a deterministic, rule-based intraday counter-trend reversal trading system based on the following architecture. Design the codebase cleanly with separated modules for **Market Data & Session Alignment**, **Higher-Timeframe Zone Detection**, **Impulse/FVG Detection**, **1-Minute Structure State Machine**, **Risk/Position Sizing**, and **Trade Management**, exposing all thresholds in a central configuration object.

---

## 1. Central Configuration Parameters

Expose all parameters below in a single configuration file/struct so they can be tuned or backtested without modifying core logic:

| Parameter | Default Value | Type | Description |
| --- | --- | --- | --- |
| `Symbol` | `"MES"` / `"MNQ"` | `string` | Primary futures instrument (supports `ES`, `MES`, `NQ`, `MNQ`, `GC`, `MGC`). |
| `Timezone` | `"America/New_York"` | `string` | Reference timezone (EST/EDT) for all session and news calculations. |
| `SessionStart` | `"09:30"` | `time` | US regular cash market open. |
| `EntryWindowStart` | `"09:30"` | `time` | Earliest time a setup can arm/trigger. |
| `EntryWindowEnd` | `"10:30"` | `time` | Cutoff time to cancel pending orders and stop scanning for new entries. |
| `ReversalWindows` | `["09:45", "10:00"]` | `list[time]` | Key post-open inflection timestamps (`±5 min` tolerance band). |
| `MaxTradesPerDay` | `1` | `int` | Maximum executed trades per trading day. |
| `NewsFilterEnabled` | `true` | `bool` | Enable economic calendar integration (High/Medium USD events). |
| `M15_SwingLookback` | `3` | `int` | Bars left/right required to confirm an M15 swing high or swing low. |
| `M15_ZoneLookbackBars` | `192` | `int` | Number of M15 bars (~48 hours) scanned for active S&R zones. |
| `M15_MinTouches` | `2` | `int` | Minimum prior rejections required to validate a horizontal S&R zone. |
| `M15_ClusterToleranceATR` | `0.35` | `float` | Max distance (in M15 ATRs) between swing extremes to merge into one zone. |
| `M15_MaxPierceATR` | `0.50` | `float` | Max distance price may pierce past a zone extreme (failed breakout) before invalidating the zone. |
| `RoundNumberStep` | `50.0` | `float` | Psychological level increment (e.g., `50.0` or `100.0` points on ES/NQ). |
| `ImpulseBarsWindow` | `3` | `int` | Number of M5 bars (or `15` M1 bars) to measure an "unhealthy" parabolic move. |
| `ImpulseMinATRMultiple` | `2.0` | `float` | Minimum price displacement (in M5 ATRs) within `ImpulseBarsWindow` to qualify as an unhealthy move. |
| `FVG_MinSizeATR` | `0.25` | `float` | Minimum 3-candle Fair Value Gap size (in M5 ATRs) required on M5. |
| `M1_SwingLookback` | `2` | `int` | Bars left/right to confirm M1 micro-swings (`HH/HL/LH/LL`). |
| `ConfirmCandleMinBodyRatio` | `0.55` | `float` | Minimum ` |
| `EntryStopOffsetTicks` | `1` | `int` | Ticks beyond the confirmation candle or micro-swing extreme for the `BUY_STOP`/`SELL_STOP` order. |
| `StopLossBufferTicks` | `2` | `int` | Ticks beyond the M1 reversal swing extreme for initial Stop-Loss placement. |
| `MaxDollarRisk` | `50.0` | `float` | Maximum dollar risk per trade (`$50` for micro scaling; configurable up to `$1500+`). |
| `MinRewardRiskRatio` | `2.0` | `float` | Minimum required R:R to the structural target before taking a trade. |
| `ManagementMode` | `"ADAPTIVE"` | `enum` | `"FIXED_RR"` or `"ADAPTIVE"` (breakeven + partial scale-out + dynamic trailing). |
| `FixedTargetRR` | `2.5` | `float` | Hard take-profit multiple when `ManagementMode == "FIXED_RR"`. |
| `BreakevenTriggerRR` | `1.25` | `float` | Unrealized R multiple required to move Stop-Loss to `EntryPrice`. |
| `PartialCloseRatio` | `0.60` | `float` | Fraction of contracts closed at `1.5R` when `Contracts >= 2` (set `0.0` to disable). |
| `ParabolicTrailTriggerRR` | `2.5` | `float` | Unrealized R multiple at which trailing switches from swing-based to M1 candle-by-candle. |

---

## 2. Data Feeds, Time Alignment & News Filter

Build a multi-timeframe bar aggregator from 1-minute (or tick) data synchronized strictly to `America/New_York`:

1. **Synchronized Timeframes:**
* **M1 (Primary Execution):** 1-minute OHLCV bars.
* **M5 (Impulse & FVG Context):** 5-minute OHLCV bars (`09:30, 09:35, ...`).
* **M15 (Macro Bias & Zones):** 15-minute OHLCV bars (`09:30, 09:45, ...`).


2. **Session Anchor Levels (Calculated Daily at `09:30:00` EST):**
* `OvernightHigh` / `OvernightLow`: High and low between `18:00` EST (prior day) and `09:30` EST (current day).
* `MarketOpenPrice`: Open price of the `09:30:00` EST M1 bar.


3. **Economic News Filter Interface:**
* Ingest a structured calendar feed (CSV/JSON with `timestamp_est`, `currency`, `impact`, `event_name`) filtered to `currency == "USD"` and `impact in ["HIGH", "MEDIUM"]`.
* Flag `IsNewsWindow = true` within `±3 minutes` of a scheduled release.
* **Rule:** Do not place new entry orders during the exact release minute (`[T_news - 1m, T_news + 1m]`) to avoid spread blowout; allow entries immediately after (`T_news + 1m`) if a post-news spike hits an M15 zone and triggers the reversal checklist.



---

## 3. Module 1: 15-Minute Support & Resistance Zone Engine

Run this module at `09:15` EST (pre-market) and update on every closed M15 bar.

### Step 3.1: Detect M15 Swing Extremes

* An M15 bar at index `i` is a **Swing High** if `High[i] == max(High[i - M15_SwingLookback : i + M15_SwingLookback])`.
* An M15 bar at index `i` is a **Swing Low** if `Low[i] == min(Low[i - M15_SwingLookback : i + M15_SwingLookback])`.
* Calculate **Rejection Velocity** for each swing: measure the absolute price move over the 2 M15 bars immediately following the swing. Prioritize swings where rejection velocity `>= 1.0 * ATR_M15(14)`.

### Step 3.2: Construct Horizontal Zones (Not Single Lines)

1. Group M15 Swing Highs (and separately Swing Lows) within `M15_ClusterToleranceATR * ATR_M15(14)` of each other.
2. Retain only clusters with `TouchCount >= M15_MinTouches` (or clusters that align with `OvernightHigh`/`OvernightLow` or a `RoundNumberStep` psychological level).
3. Define each zone as a price band `[ZoneLow, ZoneHigh]`:
* **Resistance Zone:** `ZoneHigh = max(wick highs in cluster)`, `ZoneLow = min(max(Open, Close) of cluster bars)`.
* **Support Zone:** `ZoneLow = min(wick lows in cluster)`, `ZoneHigh = max(min(Open, Close) of cluster bars)`.


4. **Zone Invalidation:** If an M15 candle **closes** beyond `ZoneHigh + (M15_MaxPierceATR * ATR_M15)` (for resistance) or below `ZoneLow - (M15_MaxPierceATR * ATR_M15)` (for support), mark the zone as `BROKEN` and remove it from active reversal candidates.

### Step 3.3: Market Regime Check

* Compute M15 range efficiency over the last 24 M15 bars (`6 hours`):

$$\text{EfficiencyRatio} = \frac{|\text{Close}_{\text{now}} - \text{Close}_{24}|}{\sum_{k=1}^{24} |\text{Close}_k - \text{Close}_{k-1}|}$$


* Favor setups when `EfficiencyRatio < 0.35` (choppy/sideways range) or when price is returning to a multi-touch macro extreme.

---

## 4. Module 2: "Unhealthy Move" & 5-Minute FVG Detector

Before evaluating any M1 reversal trigger, confirm that price arrived at the M15 zone via an overextended, low-volume impulse ("unhealthy move"):

1. **Parabolic Velocity Condition (M5):**
* Over the most recent `ImpulseBarsWindow` (default `3`) M5 bars, compute net displacement:

$$\Delta P = \text{Close}_{\text{last}} - \text{Open}_{\text{first}}$$


* For a **Short Setup** (rally into Resistance): require $\Delta P \ge \text{ImpulseMinATRMultiple} \times \text{ATR}_{\text{M5}}(14)$ AND at least `2` of the `3` M5 bars closed bullish with minimal upper/lower overlap.
* For a **Long Setup** (flush into Support): require $\Delta P \le -\text{ImpulseMinATRMultiple} \times \text{ATR}_{\text{M5}}(14)$ AND at least `2` of the `3` M5 bars closed bearish.


2. **5-Minute Fair Value Gap (FVG) Confirmation:**
* Scan the impulse bars for at least one valid 3-candle M5 FVG:
* **Bullish FVG (for Short fades):** `Low[i] - High[i-2] >= FVG_MinSizeATR * ATR_M5(14)`
* **Bearish FVG (for Long fades):** `Low[i-2] - High[i] >= FVG_MinSizeATR * ATR_M5(14)`




3. **Record Impulse Origin (`ImpulseOriginPrice`):**
* Store the starting price of the unhealthy move (or `MarketOpenPrice` at `09:30` EST, whichever is closer to the entry). This level serves as the **Primary Structural Target** (`TP_Target`).



---

## 5. Module 3: 1-Minute Reversal Entry State Machine

Execute this state machine on every closed **M1 bar** between `EntryWindowStart` (`09:30` EST) and `EntryWindowEnd` (`10:30` EST), provided `TradesToday < MaxTradesPerDay`.

### State 0: `SCANNING_LOCATION`

* **Condition (Short):** `High_M1 >= ResistanceZone.ZoneLow` AND `High_M1 <= ResistanceZone.ZoneHigh + (M15_MaxPierceATR * ATR_M15)` AND `UnhealthyMoveUp == true`.
* **Condition (Long):** `Low_M1 <= SupportZone.ZoneHigh` AND `Low_M1 >= SupportZone.ZoneLow - (M15_MaxPierceATR * ATR_M15)` AND `UnhealthyMoveDown == true`.
* **Optional Timing Confluence:** Check if current M1 timestamp is within `±5 minutes` of `ReversalWindows` (`09:45` or `10:00` EST). Flag `TimingConfluence = true` (can be enforced as a strict filter or used as a confidence weight).
* **Transition:** Move to `State 1: ZONE_ENGAGED` and record `PatternExtreme` (`highest high` for short, `lowest low` for long). Update `PatternExtreme` dynamically if price wicks slightly further while remaining inside `M15_MaxPierceATR`.

### State 1: `ZONE_ENGAGED` (Detecting Trend Break & Structure Shift)

Wait for the M1 trend pushing into the zone to break and form a 2-step reversal structure (Lower Low + Lower High for shorts; Higher High + Higher Low / Double Bottom / Inverse H&S for longs):

* **For Short Setups:**
1. **Initial Break (`LL_1`):** Price breaks below the most recent M1 minor swing low (`HL_prior`) that led into `PatternExtreme`, creating a new M1 **Lower Low (`LL_1`)**.
2. **Failed Continuation Bounce (`LH_1`):** Price attempts to rally back toward `PatternExtreme` (1 to 4 green M1 candles) but stalls strictly below `PatternExtreme`, forming a confirmed **Lower High (`LH_1`)**.
3. **Transition:** Move to `State 2: TRIGGER_ARMED`.


* **For Long Setups:**
1. **Initial Break (`HH_1`):** Price breaks above the most recent M1 minor swing high (`LH_prior`) that led into `PatternExtreme`, creating a new M1 **Higher High (`HH_1`)**.
2. **Failed Continuation Pullback (`HL_1`):** Price pulls back (1 to 4 red M1 candles) but holds strictly above `PatternExtreme`, forming a confirmed **Higher Low (`HL_1`)**.
3. **Transition:** Move to `State 2: TRIGGER_ARMED`.


* **Invalidation Rule in State 1:** If price breaks beyond `ResistanceZone.ZoneHigh + (M15_MaxPierceATR * ATR_M15)` (shorts) or `SupportZone.ZoneLow - (M15_MaxPierceATR * ATR_M15)` (longs), reset to `State 0: SCANNING_LOCATION`.

### State 2: `TRIGGER_ARMED` (Confirmation Candle & Stop-Market Order)

1. **Confirmation Candle Filter:**
* **Short:** Wait for a bearish M1 candle closing below `LH_1`'s low (or closing with `Open - Close >= ConfirmCandleMinBodyRatio * (High - Low)` and close in the bottom 30% of the candle range).
* **Long:** Wait for a bullish M1 candle closing above `HL_1`'s high (or closing with `Close - Open >= ConfirmCandleMinBodyRatio * (High - Low)` and close in the top 30% of the candle range).


2. **Order Placement (Stop-Market Order — Never Limit):**
* **Short:** Place a **`SELL_STOP`** order at `min(ConfirmCandle.Low, LL_1) - (EntryStopOffsetTicks * TickSize)`.
* **Long:** Place a **`BUY_STOP`** order at `max(ConfirmCandle.High, HH_1) + (EntryStopOffsetTicks * TickSize)`.


3. **Pending Order Cancellation Rules:**
* Cancel the pending stop order immediately if price trades back beyond `PatternExtreme` before the stop triggers.
* Cancel if `CurrentTime >= EntryWindowEnd` (`10:30` EST).



---

## 6. Module 4: Risk, Position Sizing & Minimum R:R Gate

Before submitting the `BUY_STOP` / `SELL_STOP` order in State 2, run the following exact calculations:

1. **Initial Stop-Loss (`InitialSL`):**
* **Short:** `InitialSL = PatternExtreme + (StopLossBufferTicks * TickSize)`
* **Long:** `InitialSL = PatternExtreme - (StopLossBufferTicks * TickSize)`


2. **Risk Per Contract:**

$$\text{StopDistance} = |\text{PlannedEntryPrice} - \text{InitialSL}|$$


$$\text{RiskPerContract} = \left(\frac{\text{StopDistance}}{\text{TickSize}}\right) \times \text{TickValue}$$


3. **Minimum Reward-to-Risk Gate:**
* Compute distance to `TP_Target` (`ImpulseOriginPrice` / `MarketOpenPrice`):

$$\text{RewardDistance} = |\text{PlannedEntryPrice} - \text{TP\_Target}|$$


* **Gate:** If $\frac{\text{RewardDistance}}{\text{StopDistance}} < \text{MinRewardRiskRatio}$ (default `2.0`), **abort the setup** and reset to `State 0`.


4. **Contract Quantity Calculation:**

$$\text{Contracts} = \left\lfloor \frac{\text{MaxDollarRisk}}{\text{RiskPerContract}} \right\rfloor$$


* If `Contracts < 1`, **skip the trade** (do not violate `MaxDollarRisk`).



---

## 7. Module 5: Trade Management & Adaptive Exit Engine

Once the stop-market order fills (`State 3: IN_POSITION`), attach `InitialSL` immediately and manage the position according to `ManagementMode`:

### Mode A: `FIXED_RR` (Baseline Rule)

1. Place a hard take-profit limit order at:
* **Short:** `TP = FillPrice - (FixedTargetRR * StopDistance)`
* **Long:** `TP = FillPrice + (FixedTargetRR * StopDistance)`


2. When unrealized profit reaches `>= BreakevenTriggerRR * StopDistance` (default `1.25R`), modify `StopLoss` to `FillPrice` (breakeven).

### Mode B: `ADAPTIVE` (Fluid Live Management)

Execute on every closed M1 bar (and tick-level target checks):

1. **Step 1 — Breakeven Protection:**
* Once unrealized profit reaches `>= BreakevenTriggerRR * StopDistance` (`1.25R`) OR price breaks the first minor M1 support/resistance shelf, move `StopLoss` to `FillPrice` (`±1 tick` to cover commissions).


2. **Step 2 — Partial Scale-Out (Multi-Contract Only):**
* If `Contracts >= 2` and `PartialCloseRatio > 0`: when unrealized profit hits `1.5R`, close `round(Contracts * PartialCloseRatio)` contracts at market/limit and leave the remaining runner(s) active at breakeven.


3. **Step 3 — Dual-Regime Trailing Stop:**
* **Regime 1: Steady Stair-Step Trend (`UnrealizedR < ParabolicTrailTriggerRR`)**
* Trail `StopLoss` behind each newly confirmed M1 swing extreme (`M1_SwingLookback = 2`):
* **Short:** Move `StopLoss` down to `NewM1SwingHigh + (StopLossBufferTicks * TickSize)` (only tighten, never widen).
* **Long:** Move `StopLoss` up to `NewM1SwingLow - (StopLossBufferTicks * TickSize)` (only tighten, never widen).




* **Regime 2: Parabolic Acceleration (`UnrealizedR >= ParabolicTrailTriggerRR` OR `Close` reaches `TP_Target`)**
* Once the trade accelerates rapidly into `>= 2.5R` (becoming an "unhealthy" impulse in your favor) or enters the `TP_Target` zone, switch to a **tight candle-by-candle trailing stop** on every closed M1 bar:
* **Short:** `StopLoss = min(CurrentSL, LastClosedM1.High + (1 * TickSize))`
* **Long:** `StopLoss = max(CurrentSL, LastClosedM1.Low - (1 * TickSize))`






4. **Step 4 — Pre-News Resting Limit Target:**
* If `InPosition == true` and `CurrentTime` is within `2 minutes` before a `HIGH`/`MEDIUM` USD news release (such as `10:00` EST), ensure `StopLoss` is at or better than `FillPrice` (breakeven) and place a resting limit order for the remaining contracts at `TP_Target` to capture instantaneous news spikes.



---

## 8. Deliverables & Verification Checklist for Implementation

When implementing this specification, produce:

1. **Modular Source Files:** Separate configuration, indicators/zone builders, state machine, risk manager, and execution/backtest runner.
2. **Structured Trade & State Logger:** Log every state transition (`SCANNING -> ZONE_ENGAGED -> TRIGGER_ARMED -> IN_POSITION -> CLOSED`) with timestamps, M15 zone bounds, M5 impulse ATR multiple, `PatternExtreme`, `FillPrice`, `InitialSL`, `TP_Target`, and exit reason (`SL`, `BE`, `SWING_TRAIL`, `CANDLE_TRAIL`, `TP_LIMIT`).
3. **Unit Tests:** Include deterministic tests verifying:
* M15 zones require `>= 2` touches and invalidate cleanly when closed beyond `M15_MaxPierceATR`.
* Entries never fire without a qualifying M5 unhealthy move (`>= ImpulseMinATRMultiple`) and M1 structure shift (`LL + LH` or `HH + HL`).
* Trades with `< MinRewardRiskRatio` to `TP_Target` or `Contracts < 1` under `MaxDollarRisk` are rejected before order submission.
* Adaptive trailing transitions from M1 swing-based trailing to M1 candle-by-candle trailing once `ParabolicTrailTriggerRR` (`2.5R`) is reached.



------------------------------------------------------------


# Additional Report on This Strategy

## 1. Channel Audit & Additional Videos Analyzed

A comprehensive search and study of **Riley Coleman’s YouTube channel** (`[https://www.youtube.com/@RileyColeman](https://www.youtube.com/@RileyColeman)`) across his strategy tutorials, candlestick breakdowns, support/resistance deep dives, and unedited morning live streams reveals critical refinements, veto filters, and execution evolutions that supplement the initial three videos.

| Video Title | URL | Publish Date | Core Strategic Contribution |
| --- | --- | --- | --- |
| *My Scalping Strategy Is Boring, But It Made Me $10,000* | [http://www.youtube.com/watch?v=gDRwR5Vf1A0](http://www.youtube.com/watch?v=gDRwR5Vf1A0) | 2026-09-05 | Full 4-timeframe (`D1 -> H1 -> M15 -> M5`) pre-market workflow, `8:30 AM` pre-market news spike mechanics, `40%` win-rate / `1:3 R:R` expectancy math, and the shift toward pullback entries. |
| *🔴Live - Trading My Simple 5 Step Strategy* | [http://www.youtube.com/watch?v=TvozDFj5-qE](http://www.youtube.com/watch?v=TvozDFj5-qE) | 2026-10-05 | 64-minute live session demonstrating real-time **no-trade veto filters** (low volume, bull-flag chop, macro trend conflict, personal fatigue throttling), NinjaTrader FVG settings, and `NQ` vs. `ES` preference. |
| *How I Turned $50 Into $3,754 Using Only Candlesticks* | [http://www.youtube.com/watch?v=ZuWZ_8No1KI](http://www.youtube.com/watch?v=ZuWZ_8No1KI) | 2026-05-23 | Exact price-action microstructure: **Failed Breakouts**, **Bait Candlesticks**, **Head & Shoulders** (conservative) vs. **Double Tops / Lower Highs** (aggressive), and **Channel Overextension Breaks**. |
| *Complete Futures Trading Strategy For Beginners* | [http://www.youtube.com/watch?v=2LnFWQ10-0E](http://www.youtube.com/watch?v=2LnFWQ10-0E) | 2025-08-16 | Introduces the **third reversal window (`11:00 AM EST`)**, custom NinjaTrader dynamic contract-sizing tool, and volatility-based instrument selection (`NQ` vs. `ES`). |
| *Support and Resistance Didn't work Till I Discovered This SECRET* | [http://www.youtube.com/watch?v=JEG4x0CiU7I](http://www.youtube.com/watch?v=JEG4x0CiU7I) | 2023-03-19 | Foundational rules for filtering out mid-range "analysis paralysis" lines, zone sizing (`wick extreme` to `body cluster`), and institutional liquidity absorption. |

---

## 2. Expanded 4-Timeframe Top-Down Pre-Market Routine (`9:15–9:30 AM EST`)

While the core execution happens on the **1-minute** and **15-minute** charts, Riley’s full pre-market routine (`9:15 AM EST` sharp, 15 minutes before the cash open) uses a strict **four-timeframe cascade** (`gDRwR5Vf1A0` `[00:03:51]`):

1. **Daily Chart (`D1`) — Macro Location & Regime Context:**
* Never used for trade triggers.
* Answers one question: *Are we at a multi-week extreme / all-time high where reversals have macro backing, or floating in the middle of a range?* A 15-minute zone that overlaps a Daily swing extreme carries dramatically higher weight than an isolated intraday level.


2. **60-Minute Chart (`H1`) — Multi-Day Institutional Anchor Levels:**
* Identifies structural support/resistance zones that persist across multiple days or weeks without shifting.
* Establishes whether the broader multi-day structure is in a sideways range, a bull/bear flag, or a clean directional trend.


3. **15-Minute Chart (`M15`) — Primary Execution Zones:**
* The main decision chart. Riley marks **at most 2 to 3 major zones** (plus diagonal trendlines/channels) for the entire morning session.
* **Strict Anti-Clutter Rule (`JEG4x0CiU7I` `[00:01:18]`):** Mid-range swings between major extremes are deliberately deleted to prevent "analysis paralysis" and avoid low-probability trades in the middle of a range.


4. **5-Minute Chart (`M5`) — Intermediate "Speed-Bump" Levels & FVG Context:**
* Marks smaller overnight or prior-day inflection levels sitting *between* the major `M15` zones (`gDRwR5Vf1A0` `[00:06:00]`).
* **Crucial Distinction:** Riley **does not** initiate reversal entries off `M5` intermediate levels. Instead, he maps them solely as **trade management checkpoints**—places where price is likely to pause or bounce, signaling him to move his stop-loss to breakeven or take partial profits (`gDRwR5Vf1A0` `[00:22:15]`).



---

## 3. Complete Reversal Timing Architecture & Market Mechanics

Across his channel, Riley expands his timing model from two windows to **three post-open inflection times** plus a **pre-market news catalyst rule** (`2LnFWQ10-0E` `[00:00:16]`, `gDRwR5Vf1A0` `[00:14:48]`):

| Time (EST) | Window Name | Market Mechanism & Operational Rule |
| --- | --- | --- |
| **08:30 AM** | **Pre-Market Data Spike** | Major US economic releases (CPI, NFP, Unemployment Claims) create a pre-market impulse. Either price holds strongly into the open, or it leaves a pre-market price void that reverses back to its origin after `09:30 AM` (`gDRwR5Vf1A0` `[00:19:44]`). |
| **09:45 AM** | **Window 1 (Primary — +15m)** | Institutional overnight order imbalances flood the `09:30 AM` open for 5–10 minutes without pullbacks. By `09:45 AM`, the initial opening liquidity surge frequently exhausts into an `M15` zone. |
| **10:00 AM** | **Window 2 (Primary — +30m)** | Coincides with recurring 10:00 AM US economic releases (ISM, Consumer Sentiment, JOLTS) and the second opening whipsaw leg (`2LnFWQ10-0E` `[00:01:19]`). |
| **11:00 AM** | **Window 3 (Secondary — +90m)** | Lower-probability backup window (`2LnFWQ10-0E` `[00:01:47]`). Only valid if the first 30–60 minutes were dead/choppy and price finally broke out into an extreme around `11:00 AM`. If a strong trend day is already underway, `11:00 AM` is ignored. |

### Core Timing Rules

* **Time Without Location Is Worthless (`gDRwR5Vf1A0` `[00:00:45]`):** Never trade solely because the clock hits `09:45` or `10:00 AM`. Price must simultaneously arrive at a pre-marked `M15` extreme via an overextended ("unhealthy") impulse.
* **Dead-Open Veto (`2LnFWQ10-0E` `[00:02:27]`):** If the first 30 minutes (`09:30–10:00 AM`) remain trapped in tight, low-range sideways chop with no directional impulse, **stand down**—there is no overextension to snap back.
* **Pre-News Entry Freeze (`gDRwR5Vf1A0` `[00:05:27]`):** If a scheduled `10:00 AM` high/medium-impact news event is 2 minutes away (`09:58 AM`), **do not open a new trade** prior to the release. Wait for the `10:00 AM` spike to occur and fade the post-news exhaustion instead.

---

## 4. Price-Action & Candlestick Microstructure Taxonomy

Riley explicitly rejects traditional lagging indicators—including **EMAs, RSI, MACD, and Volume Profiles**—stating that indicators are delayed derivatives of price (`TvozDFj5-qE` `[00:52:51]`, `ZuWZ_8No1KI` `[00:00:25]`). On NinjaTrader, he uses **only two chart overlays**: a standard **Fair Value Gap (FVG) indicator** (with default settings, no minimum-gap filter enabled; `TvozDFj5-qE` `[00:52:23]`) and **raw volume bars**, combined with **white bullish / blue bearish candlesticks** (`ZUZcjU0OTV4` `[00:26:13]`) to reduce the emotional FOMO/panic triggered by bright green and red candles.

Instead of traditional single-candle names (dojis, hammers), he trades **four multi-candle structural traps** (`ZuWZ_8No1KI` `[00:01:50]`–`[00:14:28]`):

### A. Failed Breakouts (Primary Trap Signal)

* Price pushes beyond a clear multi-touch `M15` resistance/support zone or double top/bottom—inducing breakout traders to enter—then immediately stalls and closes back inside the range.
* Used at both the **macro level** (`M15` zone pierce) and the **micro level** (`M1` swing pierce) as the core confirmation that breakout liquidity has been trapped.

### B. The "Bait Candlestick" (Single-Candle Exhaustion Trap)

* At the end of a trend into a key level, a single oversized, climactic `M1` candle prints in the trend's direction (e.g., a massive bearish flush candle at support), baiting late sellers into shorting the exact bottom.
* **Confirmation Rule (`ZuWZ_8No1KI` `[00:05:01]`):** If the immediately following 1 to 2 `M1` candles completely engulf/recover 100% of that oversized candle and break its opposite extreme, it confirms an exhaustion trap. The extreme wick of the bait candle becomes the exact structural stop-loss anchor.

### C. Conservative vs. Aggressive Reversal Structures

Riley adapts his `M1` structure requirement to the speed of the market's turn (`ZuWZ_8No1KI` `[00:11:34]`):

* **Conservative Mode — Head & Shoulders / Inverse Head & Shoulders (Preferred):**
1. Left shoulder (`LL` / `HH`),
2. Head (`extreme LL` / `extreme HH` piercing the zone as a failed breakout or bait candle),
3. Neckline bounce (`LH` / `HL`),
4. Right shoulder (`higher low` for longs; `lower high` for shorts).


* **Strict Rule (`ZuWZ_8No1KI` `[00:10:33]`):** Never enter on the head or the initial bounce; wait until the right shoulder forms and price breaks above the neckline swing high (for longs) or below the neckline swing low (for shorts).


* **Aggressive Mode — Double Top/Bottom or Immediate Lower High (`ZuWZ_8No1KI` `[00:11:58]`):**
* Used when volatility is high and price snaps back too quickly to form a full three-push Head & Shoulders. A double test (even if the second push slightly exceeds the first) followed by an immediate failure and structure break qualifies.



### D. Channel Overextension Break (`ZuWZ_8No1KI` `[00:13:47]`)

* When price has been ping-ponging cleanly inside an ascending or descending trend channel and suddenly accelerates *out* of the channel in the direction of the trend (e.g., breaking above the upper channel rail of an uptrend), Riley treats it **not** as a breakout continuation, but as **climactic exhaustion**—prime for a snapback reversal once a micro double top or `LL + LH` forms.

---

## 5. Evolution of Entry Mechanics: Breakout Stop vs. 50% Pullback Stop

A major nuance revealed in his later videos (`gDRwR5Vf1A0` `[00:23:13]`, `TvozDFj5-qE` `[00:38:20]`) is an explicit evolution in how he places his `Buy Stop` / `Sell Stop` orders:

| Entry Style | Execution Mechanics | Pros & Cons (Riley’s Assessment) |
| --- | --- | --- |
| **1. Initial Breakdown / Breakout Stop** *(Earlier Standard)* | Place `Sell Stop` / `Buy Stop` directly below the initial `M1` swing low (`LL_1`) or confirmation candle immediately after the first sharp rejection. | **Pro:** Never misses fast V-shaped snapbacks.<br>

<br>**Con:** Wider initial stop-loss distance (`InitialSL` to `Entry`), reducing R:R and risking entrapment in choppy ranges. |
| **2. Post-Break Pullback Stop** *(Current Preferred Refinement)* | Wait for the initial rejection leg to break micro-structure, allow a **~50% pullback** against the new direction (forming a clean `LH` or `HL`), and place the `Sell Stop` / `Buy Stop` just beyond the pullback candle/swing. | **Pro:** Tighter stop-loss, superior `1:3+` R:R, and filters out single-candle fakeouts.<br>

<br>**Con:** Will occasionally miss runaway moves that never retrace 50%. |

---

## 6. Live-Stream Veto Filters & "No-Trade" Conditions

Studying Riley’s unedited 64-minute live trading stream (`TvozDFj5-qE`) exposes the **discretionary veto gates** he applies in real time—specifically why he refused to take a short setup even when `MNQ` rallied into a Daily/M15 resistance box and left a 5-minute Fair Value Gap (`TvozDFj5-qE` `[00:26:08]`–`[01:02:25]`):

1. **Below-Average Volume Veto (`TvozDFj5-qE` `[00:26:08]`, `[00:56:54]`, `[00:59:45]`):**
* Even when price spikes into a resistance zone and creates an `M5` FVG, if the volume bars on the impulse leg are **sluggish / well below average**, Riley downgrades the setup. Low-volume grinds tend to keep creeping higher rather than snapping back violently.


2. **"No Man’s Land" Mid-Range Veto (`TvozDFj5-qE` `[00:09:48]`, `[00:26:50]`):**
* If price stalls halfway between a minor trendline and the actual `M15`/`D1` zone extreme, he refuses to anticipate the reversal early, waiting for price to actually tap the zone boundary.


3. **Prolonged Consolidation / Bull-Flag Decay (`TvozDFj5-qE` `[00:40:39]`, `[00:41:35]`):**
* An "unhealthy" move must fail **quickly**. If price rallies into resistance and then consolidates sideways in a tight range for 15–30+ minutes without breaking `M1` structure, the overextension decays into a **bull flag** (continuation), invalidating the reversal thesis.


4. **Macro Trend Alignment Conflict (`TvozDFj5-qE` `[00:48:54]`, `[00:55:49]`):**
* If the `H1` and `D1` charts are making clean higher highs and higher lows, shorting a minor intraday resistance level carries lower probability than buying a dip into support. When forced to trade against the `H1` trend, Riley cuts position size down to minimal risk.


5. **Pre-Session Psychological & Fatigue Check (`TvozDFj5-qE` `[00:10:19]`, `[00:39:43]`):**
* Before the `09:30 AM` open, Riley explicitly audits his mental state (e.g., poor sleep, migraine, Monday sluggishness) and pre-defines which impulsive mistake he is most vulnerable to making that day—reducing max risk size or shutting down early if A+ conditions do not appear.



---

## 7. Statistical Expectancy, Scaling Ladder & Platform Tooling

### Empirical Expectancy Math (`gDRwR5Vf1A0` `[00:12:41]`–`[00:14:10]`)

* **Historical Win Rate:** **~40%** (Riley explicitly notes he can be wrong **6 out of 10 trades**, or go entire weeks with zero or one trade).
* **Profitability Engine:** Strict asymmetric payoff targeting **1:3 R:R** (`3R` average winner vs. `1R` fixed loser). At `3R`, break-even win rate is `25%`, giving a `40%` win rate a positive expectancy of **+0.60R per trade**.
* **Trade Frequency:** Highly selective—typically **1 to 3 trades per week** (often 0 trades on choppy/low-volume days).

### Account Scaling Progression

1. **Phase 1 — Simulator / Demo (`NinjaTrader`):** 2+ weeks of zero-capital execution practicing the `09:15 AM` routine and order mechanics (`gDRwR5Vf1A0` `[00:17:58]`).
2. **Phase 2 — Micro Futures (`MNQ` / `MES`) at `$20–$50` Risk:** Trade 1–2 micro contracts risking `$20–$50` per trade to build emotional tolerance for live P&L swings (`gDRwR5Vf1A0` `[00:14:24]`).
3. **Phase 3 — Micro Scaling (`3–12+ MNQ/MES` contracts at `$150–$500` Risk):** Unlocks **multi-contract partial scale-outs** (taking 50%–67% off at `1.5R`–`2R` while letting the runner trail; `oDK0hbAMWbU` `[00:26:34]`).
4. **Phase 4 — Mini Futures (`NQ` / `ES`) at `$1,300–$2,000+` Risk:** Identical checklist and R-multiples scaled to standard contracts (`$4,500–$6,000` per `3R` win).

* **Instrument Preference (`TvozDFj5-qE` `[01:02:41]`, `2LnFWQ10-0E` `[00:05:45]`):** Riley favors **NASDAQ (`MNQ`/`NQ`)** over S&P 500 (`MES`/`ES`) because higher intraday point velocity produces cleaner, faster `3R` snapbacks within the 60-minute morning window, and avoids watching both charts simultaneously to prevent visual confusion.
* **Position Sizing Tool (`2LnFWQ10-0E` `[00:10:43]`):** Uses a custom NinjaTrader risk-reward drawing add-on that dynamically calculates exact contract quantity from `(MaxDollarRisk / StopDistanceInDollars)` and plots live `1R`, `2R`, `3R`, and `4R` horizontal price levels directly on the chart.

---

## 8. Updated Implementation Specification Delta (v2.0 Upgrades)

To align the automated specification with all findings from Riley Coleman’s broader channel, integrate the following **seven concrete upgrades** into the v1.0 architecture:

| Module | Upgrade / New Rule | Exact Implementation Logic |
| --- | --- | --- |
| **1. Config & Session** | **Add `11:00 AM` Conditional Window** | Extend `ReversalWindows` to `["09:45", "10:00", "11:00"]`. Activate `"11:00"` **only if** `Range(09:30..10:30) < 0.75 * AvgFirstHourRange` (dead-open condition) and `TradesToday == 0`. |
| **2. Macro Hierarchy** | **Add `D1` & `H1` Confluence Multiplier** | Score each `M15` zone: `+1` if overlapping an `H1` swing zone (`M15_ClusterToleranceATR`), `+1` if overlapping a `D1` swing extreme. Require `ZoneScore >= 1` for full position size; halve `MaxDollarRisk` (`0.5x`) if trading counter to `H1` trend direction. |
| **3. Management Map** | **Separate `M5` Management Shelves** | Detect prior-day/overnight `M5` swing levels inside the impulse path (`M5_IntermediateLevels`). **Forbid entries** at `M5` levels, but trigger **Breakeven (`SL = FillPrice`)** or **Partial Scale-Out** when an active trade touches an `M5_IntermediateLevel`. |
| **4. Volume & Decay Filters** | **Add Impulse Volume & Chop-Decay Vetoes** | **1) Volume Gate:** Require `MeanVolume(ImpulseBars) >= 0.85 * SMA_Volume(20)` on `M5` (reject low-volume grinds).<br>

<br>**2) Decay Timer:** Once in `State 1: ZONE_ENGAGED`, if `State 2: TRIGGER_ARMED` is not reached within **`15` M1 bars**, invalidate the setup (prevents fading bull/bear flags). |
| **5. Microstructure** | **Add `BaitCandle` & `H&S` Pattern Recognition** | **1) Bait Candle Detector:** Flag any `M1` impulse bar with `Range >= 2.0 * ATR_M1(14)` piercing the zone whose body is `>= 100%` engulfed within the next `2` `M1` bars.<br>

<br>**2) Structure Modes:** Support `"CONSERVATIVE_HS"` (requires `Head -> Neckline -> RightShoulder` break) and `"AGGRESSIVE_DT_LH"` (double test or single `LL + LH` break). |
| **6. Entry Refinement** | **Add `PULLBACK_50` Order Mode** | Add `EntryStyle = "BREAKOUT_STOP" | "PULLBACK_50_STOP"`. In `"PULLBACK_50_STOP"`, after `LL_1`/`HH_1` breaks, wait for price to retrace `>= 40%` (and `< 85%`) of the initial rejection leg before placing `SELL_STOP`/`BUY_STOP` beyond the pullback trigger candle. |
| **7. Chart / UI Hygiene** | **Exclude Lagging Indicators** | Do **not** add `EMA`, `SMA`, `RSI`, `MACD`, or `Volume Profile` filters to the signal engine; rely strictly on `ATR` (for normalization), `M5` 3-candle `FVG`, `Volume`, and raw multi-timeframe swing structure. |


-------------------------------------------------------


