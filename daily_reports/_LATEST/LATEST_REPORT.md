# 18 December 2026: does the market change before big USD news, and can the EA see a losing trade coming?

Zee: *"My objective is to understand why these trades fail, whether those failures are predictable, and whether we can avoid them
without sacrificing a significant proportion of our profitable trades."* The idea to test first: before big news the market moves in
one direction without pullbacks, so the $2 target never comes and the $26 stop does.

**Short answer:**
- **No, on four years of data.** Before FOMC, CPI, NFP and PCE, gold is *quieter* and *less* one-directional than on ordinary days,
  not more.
- **News days lose no more often.** The big-loss rate on those days is 3.45% against 3.43% on ordinary days.
- **No measure at entry separates the 67 big losses from the winners**, and every filter chosen on past years lost money in the next
  year.
- **The losses look unpredictable with what the EA can see.** The trade size stays the lever.

Nothing in the EA was changed.

## How it was tested

- **Trades:** the 4-year Turtle TV tester run of `Saad_C_MaxPos3`, the live setting (Blueberry, 2 Jan 2023 – 9 Dec 2026):
  2,006 trades, 67 big losses (below −$1,000), 1,934 winners.
- **Prices:** Blueberry's real 1-minute candles with their spread, plus **tick volume counted from 432 million raw ticks**. The candles
  were built up to M5, M15, M30 and H1.
- **Releases:** MT5's own economic calendar, in UTC. "Major" means FOMC decision, CPI, NFP and core PCE. "Other high-impact" means
  MT5 importance 3, without the weekly oil stocks, jobless claims and bond auctions. "Ordinary" means a weekday with neither.
- **Rules followed:**
  - Every measure at an entry uses only candles that closed before the entry minute.
  - Proportions get Wilson 95% intervals; averages get bootstrap intervals by day.
  - Each family of tests is corrected for multiple comparisons (Benjamini-Hochberg q).
  - Filters were chosen on 2023-24 and scored on 2025, then chosen on 2023-25 and scored on 2026.
- **This is the tester, so a hypothesis only.** The MT5 step is discussed at the end.
- **Script:** `monitor/saad_view/news_study/pre_news.py`. Full numbers: `out/pre_news.json`, printout `out/pre_news.out` (not in git).

## 1. News days against ordinary days

| Day type | Days | Trades | Win rate | Big losses (95% CI) | $ per trade (95% CI) | Avg minutes | Days with a big loss |
|---|---|---|---|---|---|---|---|
| FOMC | 32 | 91 | 93.4% | 5.5% (2.4-12.2) | +$95 (−246 to +361) | 94 | 4 (12.5%) |
| CPI | 44 | 91 | 97.8% | **0.0%** (0-4.1) | +$414 (390 to 438) | 106 | 0 |
| NFP | 45 | 116 | 97.4% | 2.6% (0.9-7.3) | +$275 (101 to 422) | 189 | 3 (6.7%) |
| PCE | 45 | 108 | 94.4% | 5.6% (2.6-11.6) | +$96 (−231 to +325) | 245 | 5 (11.1%) |
| Other high-impact | 419 | 726 | 96.7% | 3.2% (2.1-4.7) | +$217 (121 to 293) | 176 | 4.5% |
| **Ordinary** | 439 | 874 | 96.5% | **3.4%** (2.4-4.9) | +$199 (118 to 266) | 161 | 6.2% |
| **All four major types together** | 166 | 406 | | **3.45%** | +$218 | | |

**Before and after the release, on the same days:**

| Day type | Before: trades, big losses | After: trades, big losses |
|---|---|---|
| FOMC | 75, 6.7% | 16, 0% |
| CPI | 53, 0% | 38, 0% |
| NFP | 70, 1.4% | 46, 4.3% |
| PCE | 68, 4.4% | 40, 7.5% |

None of these differs from ordinary days beyond chance (Fisher p 0.10 to 1.00).

- **FOMC and PCE days look worse**: about 5.5% big losses against 3.4%, and a big-loss day about twice as often. This rests on 5 and
  6 losses. Their intervals overlap ordinary days by a wide margin, so it is a lead to watch, not a finding.
- **CPI days had no big loss in four years** (91 trades) until the live 10 Dec loss, which is after the tester's data ends.
- **The losers' worst move against them (MAE)** is about $4-5 on every day type, and their best move in favour (MFE) about $3 (the
  $2 target closes winners). The $26 losers are rare enough that the averages look alike.
- **Maximum drawdown per day type is not comparable** (the samples differ in size). It is in `pre_news.json`.

## 2. How the market behaves in the hours before a major release

There were 170 releases (FOMC, CPI, NFP, PCE). Each window before a release was compared with the **same clock hours, same weekday,
on up to 8 ordinary days within 8 weeks**. That removes the time-of-day effect and gold's changing volatility across the years. There
were 206 tests (measure × timeframe × window), corrected for multiple comparisons.

Ratio of the release day to ordinary days (* = significant after correction):

| Measure (M15 unless named) | 24-12 h | 12-8 h | 8-6 h | 6-4 h | 4-2 h | 2-1 h | 1-0.5 h | 0.5-0 h |
|---|---|---|---|---|---|---|---|---|
| ATR (volatility) | 0.97 | 0.89* | 0.87* | 0.91* | 0.91* | 0.88* | M1 0.85* | M1 0.94* |
| Tick volume | 0.98 | 0.86* | 0.84* | 0.92* | 0.89* | 0.82* | M1 0.80* | M1 0.90* |
| ADX (trend strength) | 0.94* | 0.98 | 0.98 | 0.97 | 0.93* | 0.93* | M5 0.92* | M5 0.92* |
| Efficiency ratio (one-way movement) | 0.74* | 0.95 | 0.95 | 1.04 | 0.96 | 0.85* | M1 0.91* | M1 0.89* |
| Spread | 0.99 | 1.00 | 0.99 | 0.98 | 0.98 | 0.99 | 1.00 | 1.02 |
| Body / range of candles | 1.00 | 1.01 | 0.96* | 0.97 | 1.03 | 0.98 | | |
| Longest run of same-colour candles | 0.99 | 1.05 | 0.96 | 0.99 | 0.96 | 0.97 | | |
| $2 swings per hour | 1.00 | 0.90* | 0.90* | 0.92* | 0.89* | 0.82* | 0.83* | 0.99 |
| P($2 pullback within 30 min of a 30-min move) | 1.01 | 0.95* | 0.93 | 0.97 | 1.01 | 0.96 | 0.86 | 1.32* |
| **P($5 onward before a $2 pullback)** | 0.97 | 0.98 | **0.84*** | **0.84*** | **0.80*** | **0.81*** | 0.97 | 1.49 |

What this shows:
- **Before a major release, gold is quieter:** 10-15% smaller candles and 10-20% less tick volume.
- **It is less directional, not more:** lower ADX and efficiency ratio.
- **The danger pattern is rarer:** a $5 run with no $2 pullback is about 20% *less* likely in the 8 hours before a release.
- **The spread doesn't change** until the release.
- **There are fewer $2 swings per hour**, but only in proportion to the lower volatility. The chance of a $2 pullback after a move
  stays about the same.

**The idea that the market drifts one way without pullbacks before news is not true on average**; it is closer to the opposite.

**Trades entered in each window before a major release** (big losses observed, against the number expected at the same UTC hours on
ordinary days):

| Window | Trades | Big losses | Expected | Observed / expected (95% CI) | Win rate |
|---|---|---|---|---|---|
| 24-12 h | 116 | 1 | 3.7 | 0.27 (0.01-1.49) | 99.1% |
| 12-8 h | 87 | 4 | 4.8 | 0.83 (0.23-2.13) | 95.4% |
| 8-6 h | 31 | 2 | 0.5 | 4.36 (0.53-15.8) | 93.5% |
| 6-4 h | 47 | 2 | 1.9 | 1.03 (0.12-3.71) | 95.7% |
| 4-2 h | 34 | 1 | 1.2 | 0.86 (0.02-4.80) | 97.1% |
| 2-1 h | 21 | 0 | 0.4 | 0 | 100% |
| 1-0 h | 16 | 0 | 0.3 | 0 | 100% |
| **All 24 h** | 352 | **10** | **12.8** | 0.78 | |

The 8-6 h window (2 losses against 0.5 expected) is the only one above its expected count. It rests on two trades, and its interval
runs from 0.5 to 16.

## 3. Forensic: the 67 big losses against the 1,934 winners

There were 43 measures at entry:
- ATR (relative to its own 20-day median), ADX, candle body, candles in a row against the trade, efficiency ratio signed by the trade's
  side, and tick volume (relative to the same time of day). Each on M1, M5, M15, M30 and H1.
- How often price gave a $2 move in the trade's direction within an hour over the last 4 hours, and how often $10 against came first.
- The chance of a $2 pullback after a move, and $2 swings in the last 4 hours.
- The move over the last 4 hours and since the day's open, signed by side.
- Spread, and hours to the next release.

**Not one measure separates losers from winners after correction.** The best was ADX on M1 (losers' median 27.8 vs 31.7): AUC 0.42,
uncorrected p 0.018, corrected q 0.36. An AUC of 0.5 means no information.

Every condition you listed, as a share of losers against a share of winners:

| Condition at entry | Big losses | Winners |
|---|---|---|
| Major release later the same day | 13.4% | 13.3% |
| Major release within 8 h | 7.5% | 7.4% |
| Volatility abnormally high (top 10%) | 4.5% | 10.0% |
| Volatility abnormally low (bottom 10%) | 9.0% | 10.0% |
| Strong one-way movement against the trade (efficiency, bottom 10%) | 11.9% | 10.0% |
| Strong trend (ADX, top 10%) | 9.0% | 10.0% |
| Few $2 retracements in the last 4 h (bottom 10%) | 7.5% | 9.6% |
| $2 rarely came in the trade's direction (bottom 10%) | 6.0% | 9.8% |
| Tick volume abnormally high / low (top / bottom 10%) | 9.0% / 7.5% | 10.0% / 10.0% |
| Sustained 4-h move against the trade (bottom 10%) | 11.9% | 10.0% |
| Spread wide (top 10%) | 9.0% | 9.4% |

None differs from chance (every corrected q = 1.00). **"Low retracement probability" — the external reviewer's main suspect — is, if
anything, slightly less common before a loss.**

The data can see only so much. With 67 losses, a measure strong enough to pay for a filter would have shown up. To break even, a
filter must find about 1 loss in every 13 trades it blocks, against 1 in 30 on average, so about a 2.2× concentration. That is an AUC
of roughly 0.6 or more, and nothing came close. Weak effects can't be ruled out, but they would block more profit than they save.

## 4. A market-condition filter: chosen on the past, scored on the next year

Three families were searched:
- **Calendar only:** no entries 0.5 to 24 h before a major release, or before the release on its day.
- **Indicator only:** every measure above, both tails, at the 80th to 97.5th percentile of the training years.
- **Combined:** near a release *and* an indicator beyond its 80th or 90th percentile.

The best rule of each family on the training years was then scored on the next year. A logistic model on every measure, blocking
its riskiest 5% of entries, was scored the same way.

| Fold | Family | Best rule on the training years | Training | **Next year** | Blocked in the test year |
|---|---|---|---|---|---|
| 2023-24 → 2025 | calendar | no entries 30 min before | −$3.2k | **−$1.0k** | 2 wins |
| | indicator | ADX M1 below 16.9 | +$11.6k | **−$4.9k** | 26 wins, 1 big loss |
| | combined | within 24 h AND M5 body above 0.68 | +$7.3k | **−$4.5k** | 11 wins |
| | logistic | riskiest 5% | | **−$0.6k** (AUC 0.67) | 15 wins, 1 big loss |
| 2023-25 → 2026 | calendar | no entries 30 min before | −$4.1k | **−$0.8k** | 2 wins |
| | indicator | ADX M1 below 17.1 | +$11.5k | **−$13.0k** | 31 wins |
| | combined | within 24 h AND M30 volume below 0.65 | +$7.5k | **−$7.1k** | 16 wins |
| | logistic | riskiest 5% | | **−$17.8k** (AUC 0.51) | 79 wins, 3 big losses |

- **Every family loses money in both test years**, and drawdown doesn't improve.
- **The training gains were no better than chance.** With the P&L shuffled at random among the training trades, the search found
  gains as large 20% to 99% of the time.
- **No calendar rule helped even in training**, so its "best" is simply the one that blocks the fewest trades.
- These are post-filter estimates (the trades are removed without re-running the EA). With nothing surviving, that doesn't change
  the verdict.

**On MT5:** your plan said "repeated MT5 runs". They only make sense for a filter that survives out of sample, and none did. Under our
rule the tester can only reject here, and there is nothing to promote. If you want a specific rule tested anyway (for example "no
entries on FOMC or PCE days"), I'll add it to a test copy of the EA and run it repeatedly in MT5 on PXBT.

## 5. The three live losses, on PXBT's own candles

Percentiles are among the tester's 1,934 winners.

| | 19 Nov BUY | 9 Dec SELL | 10 Dec SELL |
|---|---|---|---|
| Hours to the next major release | 150 | 6.7 (FOMC) | 0.5 (CPI) |
| Move over the last 4 h, in the trade's direction | +$28.05 (P97) | **−$8.54 (P6)** | **−$7.84 (P6)** |
| Efficiency M15, in the trade's direction | 0.52 (P98) | 0.05 (P42) | −0.19 (P11) |
| $2 in the trade's direction within an hour, last 4 h | 94% (P94) | 81% (P69) | 73% (P58) |
| $10 against before $2 for, last 4 h | 6% (P63) | 15% (P80) | 27% (P94) |
| Volatility (ATR M15, relative) | 1.15 (P64) | 0.75 (P17) | 1.04 (P54) |
| Tick volume M15, relative | 1.09 (P61) | 0.78 (P22) | 1.06 (P57) |

- **19 November looked like a textbook winner:** a strong trend in its own direction and pullbacks that were easy to get. It simply
  turned.
- **Both December SELLs went in against a 4-hour rise** (bottom 6% of winners), on a release day. That is the one shared feature. But
  over four years, "sustained 4-h move against the trade" was found before 11.9% of losses and 10.0% of winners. Two trades
  sharing it is a coincidence the history doesn't support.

## Conclusion

1. **Release days are not more dangerous for this strategy.** The four major types together lose exactly as often as ordinary days,
   and the hours before them are calmer.
2. **FOMC and PCE days are the only lead** (about 5.5% against 3.4%, 5-6 losses each). Too few to act on; it gets more data every
   month.
3. **The 67 losses can't be told apart from the winners at entry** with price, volatility, trend, volume, spread, retracement or
   calendar measures. Filters built from them lose money in the following year.
4. **The losses behave like the cost of the strategy, not a detectable regime.** With a $2 target against a $26 stop, the strategy
   wins about 94% in MT5 against a 92.9% break-even, so the loss cannot be filtered away cheaply. **Position size is what decides
   whether the account survives**, and the reviewer is right that even 5% risk a trade is aggressive.
5. **Not tested here:** order flow and depth (not in our data), and the trade's own path after entry. The exit studies of 15 Dec
   (time and bounce exits) covered the path; they also failed.
