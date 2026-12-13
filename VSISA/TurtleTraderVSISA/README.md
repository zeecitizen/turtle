# Turtle Trader VSISA — http://127.0.0.1:8776/

Zee, 2026-12-12: *"create a copy of Turtle Trader UHV called Turtle Trader VSISA and connect it to XAUUSD data. so i can work on
this strategy of VSISA from Sajid Ahmad"*.

A real copy of Turtle TV UHV's code (`monitor/TurtleTVUHV`, port 8774) as it stood on 2026-12-12: the chart, the tester, Exit Lab,
Detector Lab, the scanners. This copy is **VSISA's own and is meant to diverge**: changes here do not flow back to Turtle TV UHV,
and its changes do not flow here.

**Since 2026-12-13 it runs VSISA, not UHV** (Zee: *"Build the VSISA engine now. It replaces UHV completely ... see if u can reuse the
code"*). The UHV labels, camel line and settings are gone; the settings panel is VSISA.mq5's own inputs.

## The engine: VSISA v1.30, reused from the EA

| Piece | Where it comes from |
|---|---|
| The rules | `vsisa_engine.py`: a line-by-line translation of `../mt5/VSISA.mq5` v1.30. It covers `Detect` (laws 2-8, 13), `DetectFade` (law 14), `CamelDir` / `TrendDir` on M30 (law 9), `VolStats` / `SwingLen`, `Fire` (stop floor / cap, targets, lots), `RatchetCheck`, `BreakEvenCheck` and MlBar's exhaustion close. They run in the EA's order, once per closed 5-minute candle. |
| The ML filters | The EA's own model files: `mt5/VsisaMetaModel.mqh`, `VsisaRegimeModel.mqh` and `VsisaExhaustModel.mqh`, translated to Python when the app starts (`vsisa_models.py`), so a retrain flows straight in. |
| The settings panel | Parsed from `VSISA.mq5`'s `input` lines and `//---` groups. Inputs the engine does not translate are marked "(MT5 only)": OANDA volume, the retrace re-entry, the test-bar exit, risk-% sizing, compounding, the DRL lot policy. |
| Execution | MT5's. Checked trade for trade with no delay; the random delay reuses Turtle TV UHV's EUR/USD-calibrated model, and MT5's own random-delay runs land mostly inside its range (below): the order is sent on the first tick of the new candle and fills after MT5's random delay (`InpVxDelay` 1, the default; 0 = none). Stops and targets are held at the broker, and both fill at the tick that crosses them. Nothing fills, and no market order is accepted, outside Blueberry's trade session (01:01–23:59 server time; 23:58 on Fridays). No swap is charged. Commission is `InpVxCommLot` (Blueberry: 0). |

### Checked against MT5, trade by trade

`py VSISA/TurtleTraderVSISA/mt5_check.py run <from> <to> off|on` runs `VSISA.mq5` in MT5's Strategy Tester. It uses the Blueberry rig
(`C:\mt5_rig_bb`) on the custom symbol `XAUUSD_BB`, which holds Blueberry's own ticks (the feed this app uses; installed with
`mt5_check.py install`). The run has no delay, and the engine is then run on the same window and compared:

| Window | ML | MT5 trades | Engine reproduces | MT5 net | Engine net |
|---|---|---|---|---|---|
| 1 Jul – 16 Oct 2026 | off | 73 | **73 / 73 entries, 72 / 72 exits** (1 closed by the test's end) | $3,652 | $3,853 * |
| 1 Jul – 16 Oct 2026 | v1.30 (meta + regime + exhaustion) | 47 | **47 / 47 entries and exits** | $3,792 | $3,784 |
| 5 Jan – 30 Jun 2026 | v1.30 | 96 | **96 / 96 entries and exits** | $8,189 | $8,166 |

\* Leaving out the trade MT5 closed at the test's end ($231) and MT5's swap, the two agree to the cent.

MT5's nets include swap, which on these positions was a **credit** (+$31, +$8 and +$23), and the engine leaves swap out. Without it, the
trade profit matches within $0.56 over the 96 trades.

Found while checking, and kept in the engine:
- Blueberry's trade session blocks stops. They waited for 01:01:00, not 01:00 quotes.
- A target gapped through pays the better tick.
- The regime features match MT5's own log to 8 decimals, and so do ATR (MT5's is a simple average of true range), ER and volatility.

One MT5 refusal is **not** modelled. On a $25,000 test account the rig's `XAUUSD_BB` takes about 10% margin ($13,970 per 0.28 lot), and
MT5 refused a second position ("not enough money", 13 Feb 06:30). `mt5_check.py` therefore uses a $200,000 deposit.

Because this is a Python copy of an EA, rerun `mt5_check.py` after any change to `vsisa_engine.py` or the EA, before trusting a number.
The CLAUDE.md tester exception does not cover this app.

### What v1.30 does on Blueberry's ticks: MT5 first

**MT5's own random-delay runs** (`VSISA.mq5` in the Blueberry rig on `XAUUSD_BB`, 5 Jan – 16 Oct 2026, 0.28 lots, $200k deposit; the
reports are in `simdata/mt5_check/vsisa_rd_*.htm`):

| MT5, random delay | Trades | Net | PF | 5 Jan – 30 Jun | 1 Jul – 16 Oct |
|---|---|---|---|---|---|
| **v1.30 defaults (ML on)** | 144 | **+$13,308** | **2.48** | +$9,372 | +$3,936 (47 trades) |
| ML off (meta / regime / exhaustion 0) | 261 | +$11,576 | 1.56 | +$7,084 | +$4,492 (73 trades) |

- **The ML filters were trained on Axi data before 1 Jul 2026**, so Jan–Jun is in-sample for them.
- **On the MT5-checked span after training (1 Jul – 16 Oct)**, ML on and ML off are close: +$3,936 vs +$4,492 with random delay, and
  +$3,792 vs +$3,652 with no delay.

**The engine (Python, a hypothesis)** adds what MT5 cannot check yet, 17 Oct – 9 Dec (`XAUUSD_BB` ends on 17 Oct). These are averages over
random-delay draws 1–10, with the range:

| Engine, random delay, seeds 1–10 | 5 Jan – 30 Jun | 1 Jul – 16 Oct | 17 Oct – 9 Dec | Whole 2026 |
|---|---|---|---|---|
| v1.30 defaults (ML on) | +$8,328 (7,838 .. 9,278) | +$4,108 (3,477 .. 4,939) | −$116 (−430 .. 197) | +$12,321 (11,139 .. 13,330) |
| ML off | +$8,403 (7,307 .. 9,737) | +$4,296 (3,945 .. 5,009) | +$2,132 (2,057 .. 2,205) | +$14,831 (13,378 .. 15,859) |

- **The two settings part ways only after 17 Oct, where no MT5 check exists yet.** Whether the ML filters help is open until
  `XAUUSD_BB` is extended past 17 Oct and MT5 runs that stretch.
- **MT5's random-delay runs mostly fall within the engine's ten-draw ranges.** The exception is ML off in Jan–Jun: MT5 made $7,084, just
  below the engine's lowest draw ($7,307).
- **The page shows one draw (`InpVxDelaySeed` 1).** For v1.30 defaults it is the lowest of the ten (+$11,139 for the year).

## Start

1. Double-click `start_vsisa.bat`, or run `py VSISA/TurtleTraderVSISA/server.py`.
2. Open http://127.0.0.1:8776/.
3. The page shows VSISA v1.30's defaults (the primary save "VSISA v1.30 defaults"). The first load after a data build takes about 20 seconds.

## The chart: 5-minute candles

Zee, 2026-12-12: *"i think this strategy runs on 5 minute timeframe.. so can you switch the chart to that?"*

The chart opens on **5-minute candles** (66,799 for 2026). The **5 min / 1 min** switch next to the title is remembered by the browser.
The server joins the 1-minute candles (`/api/bars?ds=year1&tf=5`), recomputes ADX / ATR on them, and shows volume as ticks per 5 minutes.
VSISA's engine reads these 5-minute candles and fills on the real ticks. On the 1-minute chart each trade is drawn on the minute that
holds it. Each trade is marked with its setup:
- **loud**: the loudest setup candle
- **reaction**: the reaction candle
- **a dotted line**: the extreme it swept (the fake break)

The **setups** switch shows every setup found, taken or not.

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

- **Every result here is a hypothesis.** The CLAUDE.md tester exception covers only Turtle TV UHV on PrimeXBT EUR/USD. This engine
  matched MT5 on 216 of 216 trades (above), but a setting is still promoted by an MT5 run (`mt5_check.py`, or `../research/`'s rig
  tooling), not by this page.
- **The feed is Blueberry.** VSISA was tuned and validated on **Axi**'s XAUUSD.pro feed, and the broker feed changed its results
  before (same EA, 17 Sep to 8 Oct: Axi positive, Blueberry −$801). Axi XAUUSD.pro ticks for Jan–Oct 2026 exist in the Axi terminal if
  that feed is wanted.
- **Swap is left out.** MT5 credited $8-$31 over these windows. A test account's margin can also refuse trades the engine takes.
- **Deploy is switched off in this copy** (`deploy.py` refuses): its pips are gold-scaled and no EA reads them yet, so a deploy would
  push a EUR/USD EA with gold numbers to the PXBT trading terminal. The other MT5 tools (`make_ea_from_settings.py`, `mt5_parity.py`,
  Check in MT5 / Export to MT5, the Dexter MT5 runs) still name EUR/USD EAs and symbols: do not use them here until they are pointed at XAUUSD.
- **Only Overview, Months, Weekdays and List of trades are shown.** The other tabs (Exit Lab, Optimizer, Detector Lab, Game ...) and
  the buttons "Check in MT5", "Export to MT5" and "take TradingView settings" were built for UHV or Saad and are hidden until they are
  rebuilt for VSISA.
