# Riley Coleman opening reversal: OUR spec (2026-12-11)

This spec is built from Riley's own words in his 5 videos and from his 9 trades located on our bars (`RILEY_CALIBRATION.md`).
It replaces the Gemini spec (`Requirements-Specification.pdf`, engine `rc_backtest.py`). That spec rejected all 9 of his own trades.
Engine: `rc2.py`. Runner: `run_rc2.py`.

**Python research: a hypothesis only (CLAUDE.md).** Nothing here is promoted.

## The rules

Words in *italics* are where his words had to become a number.
A = the 15-minute ATR(14) at 09:15 New York.

**Levels (marked before 09:30, from data before 09:30)**
- L1. Previous session (09:30-16:00) high, low and close (PDH, PDL, PDC). The close stands in for his "the market closed here and made a gap".
- L2. Overnight high and low, 16:00 to 09:29 (ONH, ONL).
- L3. Levels touched at least twice: 15-minute swing highs and lows from the last 5 sessions. *A swing must clear 2 bars each side. Swings within 0.25 A count as one level, and the level sits at the most extreme swing* ("use the most extreme of the swings").
- Not built: trend lines as levels, and round numbers.

**Setup (1-minute chart, from 09:30)**
- S1. **The extreme X** is the lowest low (for a long) or the highest high (for a short) of the last 30 one-minute bars, made at or after 09:30. A new extreme restarts the setup and cancels any order.
- S2. **A big move into the level.** The leg runs from the opposite extreme of those 30 bars to X, and must be *at least 2 A*. His 9 legs were 2.7-6.9 A.
- S3. **At a level.** X stops *within 0.25 A short of a level*, or pokes past it by *at most 1.5 A*. The poke past is his "failed breakout".

**Turn and entry**
- T1. **The trend of the leg breaks.** A 1-minute candle closes beyond the leg's trend line. *The line runs through the last two 1-minute swing highs (lows) between the leg's start and X, each clearing 2 bars on each side. With fewer than two, it runs from the leg's start to the X candle.*
- T2. **Entry: a stop order 1 tick beyond the latest pause candle after the break.** A pause candle is a candle against the trade, or an inside bar. Each new pause candle moves the order to itself. This is his "I put in a buy stop above this candlestick". He never uses a limit order.
- T3. **Stop: 1 tick beyond the lowest low (highest high) since X**, which is the higher low he places his stop under. *Risk must be between 0.25 A and 3 A.*
- T4. **Orders may fill only from 09:30 to 10:29.** At most one trade a day.

**Exit**
- E1. **Fixed target of 2R**, his advice to anyone new to the strategy. Variants were tested: 3R, and breakeven at 1.5R.
- E2. **Forced exit at 11:30.**

**Deliberately left out (Gemini additions, or not measurable)**
- the $50 cap
- "outer 25% of the range" and "3 zones at most"
- impulse efficiency, the 0.5 A pierce limit, and the swing-before-the-touch break
- the economic calendar (we have none)
- his discretionary trailing and partial exits

## Check against his 9 trades (`py riley/run_rc2.py --his`)

The engine took **his trade on 2 of 9 days**: T0 and T2, with the same extreme and a fill within a minute of his.
The runner's printout says 3. The third (T4) only counted because of the 15-minute tolerance: it was an earlier, different short, at a different extreme, and it lost.

| Day | What happened |
|---|---|
| T4, T9, T6 | It took an earlier setup that morning, and those lost. With one trade a day, his trade could then not be taken. |
| T8 | The setup was there (level and big move), but our trend line broke only at 09:46 close, after his entry. The next pause candle gave a risk above 3 A, so it was dropped. The engine later took a losing short. |
| T1, T7 (and T6) | We have no level where he had one. On T6 he traded in his 11:00 window. |
| T3 | His entry was above the extreme candle itself (a hammer) before any trend-line break. Letting that happen made the engine fire on the first pause every morning, and the match did not improve. |

## Results: 4 years of NAS100 / SP500 CFD minute bars (Jan 2023 - Dec 2026, his 9 days removed)

Costs: micro futures, 1-tick spread, 1-tick slip each way, $2 round trip.
A bar that touches both the stop and the target counts as a loss.

| Version | Nasdaq | S&P 500 |
|---|---|---|
| BASE (rules above) | 791 trades, WR 34.5%, **-0.07R**/trade, PF 0.89 | 810 trades, WR 35.1%, **-0.12R**, PF 0.83 |
| 3R target | WR 29.0%, -0.09R | WR 31.6%, -0.06R |
| 2R + breakeven at 1.5R | WR 31.7%, -0.09R | WR 32.3%, -0.13R |
| Stop beyond X | WR 34.7%, -0.07R | WR 36.2%, -0.09R |
| Entry beyond the break candle (no pause) | WR 30.4%, -0.19R | WR 32.8%, -0.18R |
| Single 15-min swings count as levels | WR 35.2%, -0.05R | WR 34.6%, -0.14R |
| His timing only (X at 09:40-09:50 or 09:55-10:05) | 491 trades, WR 35.8%, -0.05R | 520 trades, WR 36.5%, -0.09R |
| Overnight + previous-day levels only | 565 trades, WR 37.2%, **+0.00R**, PF 1.00 | 575 trades, WR 34.8%, -0.14R |
| Timing + those levels | 280 trades, WR 37.9%, -0.00R | 303 trades, WR 34.0%, -0.16R |

No year is consistently positive. Nasdaq base by year: 2023 -47R, 2024 +19R, 2025 -27R, 2026 -4R.
The last 20% of the data looks better on Nasdaq (+0.07R to +0.29R a trade), but not on S&P. This was not chased.

### Before costs, and without the bars we could not resolve

These figures come from the scratchpad script, not the runner.

| | Nasdaq BASE | S&P BASE | Nasdaq ON/PD | S&P ON/PD |
|---|---|---|---|---|
| Net per trade | -0.07R | -0.12R | +0.00R | -0.14R |
| **Gross (no fee, spread, slip)** | **-0.01R** | **+0.07R** | **+0.06R** | **+0.07R** |
| Measured cost per trade | 0.06R | 0.20R | 0.06R | 0.20R |
| Risk < 0.5 A (few trades) | 29 tr, gross -0.24R | 40 tr, -0.29R | 21 tr, -0.24R | 39 tr, -0.50R |
| Net with the ~6% ambiguous bars left out | -0.00R | -0.05R | +0.08R | -0.06R |

- On S&P, the $2 micro fee is 0.4 points against stops of about 8 points, so costs eat a small gross edge. Full-size ES would cost about half as much in R, which still leaves it near zero.
- The ambiguous bars were all booked as losses. The truth lies between the two net rows. A 1-minute replay cannot settle them, which is a job for real ticks.

## What this says

- Translated mechanically and faithfully, the method shows at most a **thin gross edge (0 to +0.07R a trade)**, and costs take all of it. This is a Python hypothesis on bars, not a result.
- His results come from what the rules cannot capture:
  - which mornings he skips
  - which level he trusts
  - when he waits past the first setup (the engine takes the first setup; he often took a later one)
  - discretionary management that turns some 2R trades into 3-4R
- These are showcased winners. A video of 10 winners says nothing about the losers.
- A next step would need new information, not more tuning:
  - his full trade log, or his live-stream days including the losses and the skipped mornings;
  - or an MT5 tick replay of the ON/PD Nasdaq variant, the only one near breakeven, to settle the ambiguous bars with real execution.
