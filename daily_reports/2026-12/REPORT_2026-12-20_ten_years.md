# 20 December 2026: ten years of data, the range-box chooser, and "2026-12-20 01-50-51" on ten years

All figures are from the Turtle TV tester. They are a **hypothesis**; MT5 promotes. Times are Munich time.

## What was built (committed)

- **Range boxes page: "Choose the best range boxes for me automatically"** (`monitor/saad_view/boxopt.py`). It ticks and unticks
  bands, hours and the ten range-box families on 2023-24, then shows the result on unseen 2025-26 against every box ticked.
- **Ten-year dataset `m15y`** (`build_m15_10y.py`): 2016-2022 from HistData's 1-minute XAUUSD bid (Blueberry server time = HistData
  + 7 h; spread modeled from Blueberry's 2023 median by hour; no ticks, one 4-point pseudo-second per minute), then the 4-year
  Blueberry data unchanged. 2023-26 reproduces `m15` exactly (715 trades, +$924,054 for the save below).

## "2026-12-20 01-50-51" on ten years

| Year | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Trades | 45 | 26 | 14 | 36 | 135 | 94 | 119 | 75 | 152 | 243 | 245 |
| WR | 44% | 35% | 29% | 28% | 28% | 21% | 31% | 36% | 32% | 36% | 39% |
| Net | +$10.5k | -$2.0k | -$0.4k | -$5.6k | -$5.8k | -$24.4k | -$12.7k | +$0.8k | +$9.4k | +$185k | +$729k |

2016-2022: 469 trades, 29.4%, **-$40,380, PF 0.77**. Its result is 2025-26.

## The 10-year search (`research/tenyear_opt.py`)

- Chose on 2016-2022, checked on 2023-2026. Score: price-normalised net - 2 x drawdown.
- Ran 66 minutes (15,500 runs); the laptop slept, and on waking the 3-hour budget was spent, so it stopped.
- **Result: the harder it improved 2016-22, the worse 2023-26 got.** Its top setting: 2016-22 +$205k, PF 1.43, 6 of 7 years green;
  2023-26 **-$28k, PF 0.97**, 2025 -$51k, one -$32k loss in 2026. The top five by score all lose 2023-26.
- Saved as `2026-12-20 10y search - loses 2023-26` (renamed so nobody mistakes it for an upgrade). Not recommended.
- A few earlier climbs were positive in both periods (kick 10: 2016-22 +$105k PF 2.18, 2023-26 +$141k PF 1.45), but picking them by
  the 2023-26 figure would be choosing on the check period.

## Conclusion

Neither direction generalises: the save is fitted to 2025-26, and the search fitted 2016-22 instead. A version that holds up needs a
score that rewards every year being positive (for example the worst year), not the total.
