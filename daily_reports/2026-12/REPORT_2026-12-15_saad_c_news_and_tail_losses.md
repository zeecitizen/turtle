# 15 December 2026: the −$5,206 losses on 9 and 10 December (FOMC / CPI) and the −$5,378 loss on 19 November

Zee: *"this account history tells us that on 9th and 10th there was a -5206 loss trade on both days .. it means that during a news event
on 9th and 10th , FOMC and CPI news, our strategy didnot work. Your task is to find out how we can avoid such loss on news.. and implement
it so its not happening again."* And, on 19 November: *"work hard on finding a solution, this is bread and butter for me"*. He also pasted
three suggested fixes: a time-decay exit, dynamic lot sizing, and a London-open / New-York-open session blackout.

The EA is `mt5/Saad_C_MaxPos3.mq5`. It runs on the AWS PXBT demo account 1365989, XAUUSDp M15, at 2 lots:
- target about $2 (about +$400 a win)
- stop 95 pips beyond the setup candle (about $26, −$5,200 a loss)
- up to 3 positions at once

## What the three losses were

PXBT's server clock is UTC. Blueberry's own minutes show the 9 Dec stop at exactly the live time, and MT5's calendar export gave offset 0.
Times below are Munich time (UTC+1 on all three dates), with UTC beside them.

| Live loss | Trade, Munich time (UTC) | The release |
|---|---|---|
| 19 Nov, −$5,378 | BUY 8:24 AM → stop 1:15 PM, 5 h (07:24 → 12:15 UTC) | none: the first release that day was 2:30 PM (13:30 UTC; Philly Fed, claims) |
| 9 Dec, −$5,206 | SELL 1:20 PM → stop 3:50 PM (12:20 → 14:50 UTC) | FOMC at **8:00 PM** (19:00 UTC): the stop came **4 h before** it, in the steady run-up from $3,770 to $3,797 |
| 10 Dec, −$5,206 | SELL 2:00 PM → stop 2:20 PM (13:00 → 13:20 UTC) | CPI at **2:30 PM** (13:30 UTC): the stop came **10 min before** it |

**None of them was hit by a release.** The two December losses were caught by the drift *before* the news, and 19 November is an ordinary
slow loser.

MT5's Strategy Tester on PXBT's own XAUUSDp ticks (rig `C:\mt5_rig_pxbt`, random delay) reproduces all three live losses:
- 19 Nov, 8:24 AM (07:24:34 UTC): −$5,248
- 9 Dec, 1:20 PM (12:20:47 UTC): −$5,194
- 10 Dec, 2:00 PM (13:00:30 UTC): −$4,582

## What was tested

Three methods were used:
- **The 4-year Turtle TV tester** (Blueberry, 2023 – 9 Dec 2026): 2,006 trades, 96.41%, +$419,624, 67 big losses. A hypothesis only.
- **MT5 on PXBT XAUUSDp, random delay**: 2026 three runs, 2025 two runs.
- **"Same fills"**: each rule applied to the trades of an MT5 run, to remove the run-to-run noise.

The noise is large. The same setting gave +$36.9k, +$48.0k and +$53.9k on 2026. In 2026 "2 positions" and "3 positions" trade
identically (a third position never opened), yet their single runs differed by $31k. **One MT5 run per setting cannot separate
changes smaller than about $20-30k a year here.**

### The baseline (the live setting, 2 lots)

| MT5 PXBT, random delay | Runs | Average net | Average drawdown | Big losses / year |
|---|---|---|---|---|
| 2025 | +$52.8k, +$60.1k | **+$56.5k** | $17.1k | 21-22 |
| 2026 (to 15 Dec) | +$36.9k, +$48.0k, +$53.9k | **+$46.3k** | $23.5k | 24-26 |

Win rate is about 94%; break-even is about 92.9% (a win is ~$400, a loss ~$5,200). Losses like 19 November come about twice a month.

The live EA stops taking setups once equity, open trades included, is 1% below the day's start (`InpDayLossPct` 1). On $18k that
is about $180, so the $200k runs above let more trades through. The same rule at the live threshold (`InpDayLossPct` 0.09 on $200k)
gives 2026 **+$48.6k** (434 trades, drawdown $20.0k) and 2025 **+$48.6k** (387 trades, drawdown $17.0k), close to the baseline.

### 1. News (FOMC / CPI / NFP, or every high-impact USD release)

Effect of a news rule, measured on the same fills:

| Rule | Tester 2023 | 2024 | 2025 | 2026 | MT5 2025 (2 runs) | MT5 2026 (3 runs) |
|---|---|---|---|---|---|---|
| no entries 60 min before … 30 after FOMC / CPI / NFP | −$4.7k | −$2.7k | −$3.5k | −$3.1k | −$2.5k, −$2.0k | +$1.6k, +$5.7k, +$1.0k |
| no entries 8 h before … 1 h after FOMC / CPI / NFP | −$9.8k | −$20.4k | −$14.8k | +$2.5k | −$5.0k, −$5.0k | +$7.3k, +$10.8k, +$4.5k |
| no entries 30 / 30 around every high-impact release | | | | | −$2.7k, −$8.2k | +$3.3k, +$1.5k, −$4.4k |

- **Closing open trades a few minutes before a release** costs $36k-$120k over 4 years in the tester. Trades still open at a release have usually been losing for a while, and holding lets many recover to the $2.
- **Trades entered around FOMC, CPI and NFP lose less often than average** (1-3% vs 3.6%).
- **2026 is the only year in which these rules help.** They are not a durable fix.

### 2. The pasted fixes for 19 November

**Time-decay exit.** It had two parts, and both fail:
- **Hard close at 4 candles:** MT5 2026 **+$6.6k** (win rate 85%) against about +$46k; tester −$268k over 4 years.
- **"Breakeven-exit mode" after 45 min** (take entry + $0.10 on the next bounce, keep the stop): tester −$118,948 over 4 years.
  - It saves 21 losers but cuts 604 slow winners; break-even would need 1 saved loser per 13 cut winners, and this gets 1 per 29.
  - Every variant loses in both halves (30-120 min, +$0.10 to +$1.00): from −$25k to −$164k (`news_study/bounce_exit.py`).
- A quarter of this strategy's winners take over an hour to reach $2. **Refuted.**

**Session blackout 07:00-09:30 and 13:30-15:30 server time** (PXBT = UTC; Munich 8:00-10:30 AM and 2:30-4:30 PM in winter):
- The 07:00 UTC hour (8 AM Munich in winter, 9 AM in summer) is one of the best (94 trades, 1 loss, +$31.6k).
- The 13:00 UTC hour (2 PM Munich in winter) is the best (+$54k).
- Only the 08:00 UTC hour (9 AM Munich in winter) is negative (−$2.5k). **Refuted.**

**Dynamic lot sizing** (`InpRiskPct`, already in the EA) is **the fix that matters**:
- MT5 2026 from $10,000 at the live 2 lots: the account was **wiped out by March** (−$11,000: 11 big losses in Jan-Mar).
- 5% risk a trade: +$4,549, worst trade −$1,110, drawdown $2,901.
- 10% risk a trade: **+$14,005**, worst trade −$2,817, drawdown $6,206.
- Today 2 lots on $18,160 risks about **29% of the account** per loss.

### 3. Other levers, MT5

| Change | 2025 (2 runs) | 2026 | Worst trade |
|---|---|---|---|
| stop never beyond $20 (`InpXLossCap` 20) | +$42.6k, +$62.6k (base avg +$56.5k) | 3 runs: avg +$48.6k (base +$46.3k), drawdown $15.4k vs $23.5k | −$4.1k to −$4.6k (base −$5.6k to −$9.3k) |
| Friday close 20:00 server = 9 PM Munich in winter (`InpXFriHour` 20) | +$50.3k, +$48.4k | 2 runs: +$59.0k, +$59.8k | about −$6.0k (base up to −$9.3k: weekend gaps) |
| 2 positions instead of 3 | | the same as 3 in 2026 (a third never opened); tester 4 years +$8k, worst day −$10.4k vs −$15.6k | |

- **Weekend gaps break through the stop.** A BUY on Friday 24 Apr reopened $18.76 below its stop: −$9,014.
- The cap and the Friday close are **insurance**: about neutral over two years, smaller worst trades.

## What was implemented

**`Saad_C_MaxPos3` v1.41: a news filter on MT5's own economic calendar.**
- `InpNewsMode`: 1 = no new setups or entries from `InpNewsBefore` min before to `InpNewsAfter` min after; 2 = also close open trades `InpNewsCloseMins` before.
- `InpNewsEvents` default: FOMC decision and press conference, CPI, NFP.
- Live it reads the calendar every hour. The tester reads `Common Files news_calendar.csv`, written by `mt5/NewsCalendarExport.mq5`.
- **OFF by default**, because it loses money in 2023-2025.
- Compiled with 0 errors on the PXBT rig, and tested in MT5 (the runs above).

**v1.42** (same day): live, the calendar is read again every minute while no listed release is loaded (MT5's calendar may not be synced
at attach), and each load prints the next listed release to the Experts log. Compiled 0 errors on the Blueberry rig.

**Not deployed.** SSH to the AWS instance timed out on port 22 at its new IP 16.171.62.12, while RDP answered. The new password is in the
private login files only. The live EA is unchanged (v1.39).

## Recommendation (Zee decides)

1. **Size by risk:** `InpRiskPct` 5-10 instead of fixed 2 lots. This is what keeps a −$5,200-type loss from being a quarter of the account.
   - At today's $18,160, `InpRiskPct` 10 trades about 0.69 lots: a win is about +$138, a full stop about −$1,800.
   - `InpRiskPct` 5 trades about 0.34 lots: a win is about +$68, a full stop about −$880.
   - At 2 lots, 9 and 10 Dec together cost $10,412, about 57% of the current balance.
2. Optional insurance, about neutral on profit:
   - the Friday close (`InpXFriHour` 20: Friday 9 PM Munich in winter, 10 PM in summer)
   - the 8-hour FOMC / CPI / NFP rule (`InpNewsMode` 1, `InpNewsBefore` 480, `InpNewsAfter` 60). It would have blocked both December
     losses, but it cost $5.0k in MT5 2025 (both runs), and $9.8k / $20.4k / $14.8k in the tester's 2023 / 2024 / 2025.
   - the 1-hour version (`InpNewsBefore` 60, `InpNewsAfter` 30) blocks only 10 Dec, and cost $2-5k a year in the tester, every year.
   - the $20 cap: about neutral in MT5, but $5k-$27k a year worse in the tester, with more (smaller) big losses.
3. Do **not** add a clock exit (either part) or a session blackout: refuted in MT5 and/or in the tester.

Scripts: `monitor/saad_view/news_study/`. MT5 reports are in the rig, and copies are in the session scratchpad.
