# 19-20 December 2026: making the 99.7% save trade again in today's gold

Zee: *"it trades very less.. and often a very small target. but yes a definite high winrate.. can you try variations of this.. check what
you can do here to optimize so that its trading in these months (current ones) too.. and not loosing too much again"*

All figures below are from the Turtle TV tester on Blueberry M15 candles. They are a **hypothesis**: MT5 on an M15 chart (random delay)
promotes. Times are Munich time.

## Short answer

- **Why it stopped trading:** the save `2026-12-18 04-45-02` only trades when ATR is between $2 and $4 (`InpAtrMaxUsd` 4). Since Oct 2025
  gold's 15-minute ATR has been $7-$15, so its last trade was on 2 Oct 2025. Its 99.7% came from the calm market up to mid-2025.
- **Opening the filter alone** gives 871 trades at 98.7%, but each of the 11 losses averages about -$10,900 at 2 lots.
- **The search's best** trades every month again, at about 88-90%: about 2,400 trades up to Aug 2026 and 206 in the unseen Sep-Dec
  2026. Its worst single loss is -$3,090 at 2 lots and -$1,545 at 1 lot.
- **It is not a clear upgrade on the live setting, C MaxPos 3.** C made about twice as much from Oct 2025 to Aug 2026. In the unseen
  Sep-Dec months the new setting did better and with a third of the drawdown (table below).
- **Saved as `2026-12-19 overnight best` at 1 lot.** Nothing was deployed and no EA was changed.

## How it was searched

- **Script:** `monitor/saad_view/research/overnight_opt.py`. The wrap-up is `overnight_final.py`.
- **Data:** settings were chosen on Dec 2022 to Aug 2026. **Sep 1 to Dec 9 2026 was held back** and only looked at at the end.
- **Rules:**
  - It must trade in at least 9 of the 11 months from Oct 2025 to Aug 2026, with 60+ trades there.
  - Worst single loss at 2 lots: three limits were tried, $1,000, $2,000 and $3,000.
- **Score:** net minus 3x the maximum drawdown. A change was kept only if neither half (2023-24, 2025-26) got worse by more than 2%.
- **Moves:**
  - **Inputs:** about 45, one step at a time (ATR limits, stop size, loss cap, max risk, max positions, target, partial close, trail,
    close-based exits, entry filters, sessions, day limits).
  - **Hours and range boxes** could only be switched back on, and buys or sells never off, so it could not cut out single losers.
- **Stages:**
  1. A grid of 960 settings over the volatility levers.
  2. Climbs from the best of them.
  3. Random kicks and climbs again.
- **Runs:** about 23,000 tester runs.
  - The first run died after 107 minutes when the laptop's battery ran out.
  - It was restarted from its saved state at 10:49 PM, and stopped by hand at 11:30 PM.
- **Why it was stopped:**
  - Nothing could meet the $1,000 or $2,000 limits at 2 lots. Every strong setting uses a $12 loss cap (-$2,400 at 2 lots), and news
    spikes jump past it: 5 Jul 2024 at 2:30 PM, the US jobs report, filled $15.70 away for -$3,140.
  - The selection score kept rising while the Sep-Dec check did not follow, which means the search had started fitting the past.
- **Winner:** the best of the top 5 by the median score of its one-step neighbours, on the selection data only. It was not picked by
  the Sep-Dec check.

## The result

| Setting, 2 lots | Up to Aug 2026 | Oct 2025 - Aug 2026 | **Sep - Dec 2026 (unseen)** | Worst loss |
|---|---|---|---|---|
| `2026-12-18 04-45-02` (start) | 380 trades, 99.7%, +$146k | 1 trade | 0 trades | -$87 |
| **`2026-12-19 overnight best`** | 2,406, 90.1%, +$332k, DD $13.5k | 472, 88.8%, +$64k | **206, 87.9%, +$17.5k, DD $9.2k** | -$3,090 |
| C MaxPos 3 (live) | 1,845, 96.7%, +$413k, DD $19.6k | 514, 97.3%, +$137k | **161, 93.2%, +$6.4k, DD $23.6k** | -$5,868 |

**At 1 lot** (as saved): 2,680 trades, 89.6%, +$169k, PF 1.51, drawdown $10.2k, worst -$1,545. Sep-Dec 2026: 220 trades, 87.3%, +$7.4k.

**Robustness:** across its 78 one-step neighbours, the win rate has a median of 89.9% and 9 in 10 are at 88.6% or more. The score's median
is 93% of its own, so it does not sit on a narrow peak.

**Month by month since Oct 2025** (2 lots, number of trades, win rate, net):

| Month | Trades | WR | Net |
|---|---|---|---|
| Oct 2025 | 46 | 93.5% | +$10,334 |
| Nov 2025 | 42 | 83.3% | -$2,626 |
| Dec 2025 | 59 | 84.7% | -$1,096 |
| Jan 2026 | 36 | 86.1% | +$602 |
| Feb 2026 | 31 | 93.5% | +$7,073 |
| Mar 2026 | 15 | 100% | +$8,459 |
| Apr 2026 | 51 | 92.2% | +$11,658 |
| May 2026 | 36 | 77.8% | +$3,673 |
| Jun 2026 | 45 | 93.3% | +$10,653 |
| Jul 2026 | 55 | 89.1% | +$10,420 |
| Aug 2026 | 56 | 89.3% | +$5,245 |
| Sep 2026 (unseen) | 58 | 87.9% | +$5,699 |
| Oct 2026 (unseen) | 85 | 85.9% | +$2,112 |
| Nov 2026 (unseen) | 47 | 89.4% | +$5,608 |
| Dec 1-9 2026 (unseen) | 16 | 93.8% | +$4,068 |

**What changed from the start setting** (the main ones):
- **Filters and stop:**
  - ATR filter $1.50 to $10 (was $2 to $4).
  - Stop 1.0x ATR (was 1.7), with the loss cap at $12 (was off).
  - Every weekday (was skipping one), sessions 3 to 24, and every hour and range box on.
- **Exits:**
  - The close-based exit is a close back across the slow EMA (was the fast EMA crossing the slow).
  - The partial close takes 75% (was 50%), and the trail starts at +2R (was 1.75R).
- **Day limits:** stop after +$5,000 a day (was $1,500), and after a 0.5% day loss (was 1%).

## Next steps (Zee's decision)

1. Run `2026-12-19 overnight best` in MT5 on an M15 chart with random delay, especially Sep to Dec 2026.
2. The size of the losses is set by the lot size, not by these inputs. At 1 lot the worst loss is about -$1,500.

Files: `monitor/saad_view/research/overnight_opt.json` (state, 278 finished climbs), `overnight_final.json` (the top 5 with all
figures), `overnight_opt.log`.
