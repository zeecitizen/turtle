# Turtle Trader VSISA — http://127.0.0.1:8776/

Zee, 2026-12-12: *"create a copy of Turtle Trader UHV called Turtle Trader VSISA and connect it to XAUUSD data. so i can work on
this strategy of VSISA from Sajid Ahmad"*.

A real copy of Turtle TV UHV's code (`monitor/TurtleTVUHV`, port 8774) as it stood on 2026-12-12: the chart, the tester, Exit Lab,
Detector Lab, the scanners. This copy is **VSISA's own and is meant to diverge**: changes here do not flow back to Turtle TV UHV,
and its changes do not flow here.

**It still runs the UHV engine.** VSISA's rules (a cluster of big-volume candles, a low-volume reaction, `../LAWS_VSISA_INFER.md`)
are the next thing to build into it.

## Start

1. Double-click `start_vsisa.bat`, or run `py VSISA/TurtleTraderVSISA/server.py`.
2. Open http://127.0.0.1:8776/.
3. The first time after a data build, load `/api/uhv_setups?ds=year1` once (about 1 minute).

## The chart: 5-minute candles

Zee, 2026-12-12: *"i think this strategy runs on 5 minute timeframe.. so can you switch the chart to that?"*

The chart opens on **5-minute candles** (66,799 for 2026). The **5 min / 1 min** switch next to the title is remembered by the browser.
The server joins the 1-minute candles (`/api/bars?ds=year1&tf=5`), recomputes ADX / ATR on them, and shows volume as ticks per 5 minutes.
**The tester itself still runs on the 1-minute candles and the real ticks.** Each trade, setup and event is drawn on the 5-minute
candle that holds it. When VSISA's own rules are built, they will read the 5-minute candles.

## The data: Blueberry XAUUSD real ticks, 2026

`py VSISA/TurtleTraderVSISA/build_xauusd.py [--from 2026-01-01] [--to ...]` (stop the server first) builds `simdata/` from the
Blueberry XAUUSD ticks that Turtle TV (8773) already keeps in `monitor/saad_view/simdata/m15_tick_raw_*.bin`. To get newer ticks:
press Turtle TV's *Update chart to latest ticks*, then rebuild here.

Build of 2026-12-12:
- 115,030,005 ticks, 2 Jan to 9 Dec 2026
- 333,676 one-minute bars
- median spread $0.18, median minute range $1.90, median 244 ticks a minute

| What | How |
|---|---|
| Time | Blueberry's server clock (New York + 7 h) is converted to **UTC**, which the engine assumes. The daily break then falls at 20:59–22:00 UTC in summer and 21:59–23:00 in winter. |
| Prices | Stored **× 0.001**, so **$0.01 = 1 engine point, $0.10 = 1 engine pip, $1 = 10 pips**. The page shows dollars. |
| Lots | **1 engine lot = $1 per $0.01 = 100 oz** (one standard XAUUSD lot). |
| Volume | `v1` is ticks per minute, the tick count VSISA judges on, not exchange volume. |
| Ticks | Kept as `simdata/uhv_ticks_{t,bid,ask}.npy` and memory-mapped (about 1.8 GB on disk), because a year of gold is too big to load into memory. Turtle TV UHV loads its EUR/USD ticks whole. |
| Bars | Built from the bid. Checked against MT5's own XAUUSD M1 export on three minutes: identical OHLC and identical tick count. |

## What to know before trusting a number

- **Every result here is a hypothesis.** The CLAUDE.md tester exception covers only Turtle TV UHV on PrimeXBT EUR/USD, with a passing
  `mt5_parity.py`. Nothing has been checked against MT5 for gold. A gold setting is promoted by MT5 (`../mt5/VSISA.mq5`'s rig
  tooling), not here.
- **The feed is Blueberry.** VSISA was tuned and validated on **Axi**'s XAUUSD.pro feed, and the broker feed changed its results
  before (same EA, 17 Sep to 8 Oct: Axi positive, Blueberry −$801). Axi XAUUSD.pro ticks for Jan–Oct 2026 exist in the Axi terminal if
  that feed is wanted.
- **The EUR/USD settings do not transfer.** Only `STARTER` was copied, and on gold it loses heavily: on the page 19,900 trades, 94.1% wins, −$658,822 at 1 lot (PF 0.03): many tiny wins, a few huge losses.
  Its stops and targets were sized in EUR/USD pips; here a pip is $0.10 of gold against a $0.18 median spread. Gold needs its own geometry.
- **Deploy is switched off in this copy** (`deploy.py` refuses): its pips are gold-scaled and no EA reads them yet, so a deploy would
  push a EUR/USD EA with gold numbers to the PXBT trading terminal. The other MT5 tools (`make_ea_from_settings.py`, `mt5_parity.py`,
  Check in MT5 / Export to MT5, the Dexter MT5 runs) still name EUR/USD EAs and symbols: do not use them here until they are pointed at XAUUSD.
- Labels inside some panels (the settings header, Exit Lab, Stress Lab, the Take Profit Lab) still say PrimeXBT / EUR/USD or show
  prices in engine units (x 0.001); the chart, legend, trade list and events show dollars.
