# Riley Coleman: the spec checked against his own trades (2026-12-11)

**Python research, a hypothesis only (CLAUDE.md).** These are 9 trades he chose to show, all winners. They can
check whether the spec was translated correctly. They cannot show that the strategy has an edge.

## How the trades were found

The source is "I Turned $50 Into $21,873 In 10 Trades" (youtu.be/oDK0hbAMWbU). Of its 10 trades, 9 are NQ/ES; one is gold (MGC), left out.

1. I took a video frame of each chart and digitized the candle bodies by colour (`calib_digitize.py`).
2. I compared those candles with every session of our Blueberry NAS100 / SP500 1-minute bars (`calib_match.py`), allowing a constant futures-vs-CFD offset.

**Time conventions:**
- His chart runs on Mountain time: New York minus 2 h. Only T9 uses a New York axis.
- NinjaTrader labels each bar with its close time, so his "07:47" candle is our 09:46 bar.

**The stated error is the mean distance, in index points, between his candles and our bars.** Every match is clear. Video frames are not kept in the repo.

| # | Day | Mkt | Side | His entry / stop (futures) | Basis | Fit error | Runner-up error |
|---|---|---|---|---|---|---|---|
| T0 | 2025-10-14 | ES | long | 6614.50 / 6605.75 | 40.6 | 0.2 | 3.3 |
| T1 | 2025-02-26 | NQ | long | 21238.25 / 21216.00 | 46.1 | 0.5 | 8.0 |
| T2 | 2025-01-14 | NQ | short | 21087.25 / 21129.75 | 145.5 | 0.8 | 15.8 |
| T3 | 2025-03-13 | NQ | long | 19374.00 / 19342.50 | 2.4 | 2.5 | 26.4 |
| T4 | 2025-03-14 | NQ | short | 19583.75 / 19609.75 | 2.7 | 0.6 | 11.9 |
| T6 | 2025-07-01 | NQ | long | 22659.00 / 22615.75 | 215.7 | 8.6 (5-min bars) | 19.5 (low confidence: 5-min match, entry minute uncertain, outside the window) |
| T7 | 2025-09-08 | NQ | short | 23848.25 / 23870.25 | 39.0 | 2.0 | 8.7 |
| T8 | 2025-10-30 | ES | long | 6881.75 / 6874.25 | 30.9 | 0.3 | 3.0 |
| T9 | 2026-01-22 | ES | long | 6939.00 / 6930.00 | 33.3 | 0.3 | 3.1 |

## Gate by gate (`py riley/calibrate.py`)

Each rule is measured on its own, because the engine stops at the first failure. A is the overnight M15 ATR.

| Spec rule | His trades that pass | What his trades show |
|---|---|---|
| **Zone map** finds his zone (2 touches, outer 25%, max 3 zones) | **0 / 9** | The engine had a zone on his side on only 2 days, each 1.5-1.9 A from his extreme. Relaxing touches to 1, dropping the outer-25% rule and the 3-zone cap finds 5 of his 8 drawn zones (6 with an 8-day lookback), at 5-8 zones a day. Five of his zones sit on the overnight low/high or the prior day's high/low. |
| **Impulse** at least 2 V, efficiency at least 0.75, 2 of 3 bars directional, all three M5 bars inside the session | 4 / 9 | Fails: T1 0.14 V (the open chopped both ways), T2 1.19 V, T6 1.40 V, T8 efficiency 0.56, T9 efficiency 0.55. **Three in-session M5 bars cannot finish before 09:45**, and T1 (09:35), T2 (09:42) and T8 (09:39) made their extremes before that, so no impulse could ever qualify in time. |
| **Pierce** at most 0.5 A past the zone | 5 / 8 | T0 1.12 A, T3 1.10 A, T9 1.38 A past his own drawn zone. |
| **Reference break**: close beyond the M1 swing before the touch, within 15 min | **3 / 9** | That swing sits 1.2-4.0 A from his extreme. In 6 trades he was already filled before it broke. |
| **Entry** beyond a strong signal candle after a 1-4 bar pullback | **0 / 9 as written** | His order sits one tick beyond the extreme of a **recent candle formed after his extreme**. This is tight on 5 trades (gap 0.05-0.51 pts: T0, T1, T3, T8, T9) and consistent on 4 (0.99-2.8 pts: T2, T4, T6, T7). The audit picks the closest of the candidate bars, so small gaps are partly selection. That candle comes a median 4 bars after the extreme; the fill comes a median 6 bars after it (range 2-19). That candle went against him in 4 of 9 trades: the hammer (T3), the "huge bearish candlestick" (T9). In his words: "a bullish candlestick to essentially reverse this big candlestick... I put in a buy stop above this candlestick". |
| **Stop** beyond the pullback extreme | similar | His stop is inside the extreme in 7 of 9, below/above the last pullback candle. It is 0.65-2.1 A, 30-173 ticks. |
| **Room** at least 2R to target | 5 / 6 | Where his target was visible: 1.97, 3.01, 3.09, 2.01, 4.07, 2.72 R. |
| **Window** 09:30-10:30 | 8 / 9 | T6 entered 11:59 New York (his "11:00 window"). |
| **$50 cap** | n/a | Dropped on Zee's instruction (2026-12-11). |

The engine, run unchanged on these 9 sessions, takes **0 trades**: 3 sessions had no zones; on 5 the fast moves found no zone; on T6 nothing qualified inside 09:30-10:30.

## What this says about the translation

- **The zone map is the main gap.** The engine's zones are not where Riley's are. His levels look like overnight and prior-day extremes plus single 15-minute swings. The spec demands 2 touches in the outer quarter of a 2-day range and allows 3 zones.
- **The entry trigger was translated as a bigger structure than he trades.** The spec waits for a close through the swing *before* the touch, then a pullback, then a strong candle. Riley's own trades put a stop order beyond a candle *after* the extreme, filled a median 6 bars later, 1.0-2.5 A from it.
- **The impulse rule passes only 4 of 9**, and partly by construction: it needs three session M5 bars, so it cannot see a reversal whose extreme comes before 09:45. **The 0.5 A pierce limit is too tight** for 3 of 8.

## Not done (Zee decides)

No rule has been changed. Any re-translation fitted to these 9 trades must be reported **with and without these
sessions**, since they are the days it was fitted to. And it stays a Python hypothesis until fills on demo or live
prove otherwise.
