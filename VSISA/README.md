# VSISA — Sajid Ahmad's Volume Spread Imbalance Shift Analysis

Everything about the VSISA strategy lives in this folder (moved here 2026-12-12; Zee: *"create a folder in our project
turtle called VSISA. then move everything related to VSISA there"*).

**Start with:** [`WINNING_STRATEGY_VSISA.md`](WINNING_STRATEGY_VSISA.md) (how to run it, what it has proved), then Zee's own
[`LAWS_VSISA.md`](LAWS_VSISA.md) (**his document: read it, never edit it**) and [`LAWS_VSISA_INFER.md`](LAWS_VSISA_INFER.md)
(each law with the quote it came from and its MT5 verdict).

## What is where

| Folder | What |
|---|---|
| `LAWS_VSISA.md` | Zee's laws for VSISA (his voice; moved byte-for-byte, never edited) |
| `LAWS_VSISA_INFER.md`, `WINNING_STRATEGY_VSISA.md` | the laws as inferred from the course, with verdicts; the run guide |
| `docs/` | findings (2026-09-20), implementation audit, Axi optimisation, the first Python backtest report, the rule spec synthesised from the course (`VSA_RULE_SPEC.md`) |
| `course/` | Sajid Ahmad's course: `vsisa_transcripts/` (Urdu/Hindi Whisper, parts 1-21, the reference set), `vsa_transcripts_first_pass/` (the earlier pass; **its numbering is off by one from part 3 on**, plus the CSM video), and the scripts that made them |
| `mt5/` | the VSISA EAs: `VSISA.mq5` (magic 88201), `VSISA_Pullbacks.mq5` (88202), `VSISA_Minute.mq5`, `VSISA_ml.mq5`, `ExportVsisaDeals.mq5`, `VsisaTickImport.mq5`, the ML model variants, and the tester `.ini` files the research scripts write |
| `mt4/`, `tradingview/` | the MT4 port and the two Pine scripts |
| `research/` | every VSISA research script and its results (MT5 sweeps, courts, validations, Optuna, the early Python backtests) |
| `meta_labeling/` | `src/vsisa_train.py` (meta-label / regime / exhaustion / DRL models for VSISA v1.29+), its `models/` and `mql5/` copies |
| `testing/` | the 2026-10-09 MT5 reports (zero latency, random delay, risk inputs) |
| `paper_trader/` | the May 2026 Python paper trader (started by `startup.bat` through `monitor/ensure_daemon.py`) and its config |
| `dashboard/` | the `/vsisa` review page builder and pages, and the `/vsisa-paper` page, served by `dashboard/claude_trader/server.js` |
| `TurtleTraderVSISA/` | **Turtle Trader VSISA**, http://127.0.0.1:8776/ (`start_vsisa.bat`): a copy of Turtle TV UHV on **Blueberry XAUUSD real ticks** (2026, 115M ticks, built by `build_xauusd.py`). It runs VSISA v1.30 itself (`vsisa_engine.py`, translated from `mt5/VSISA.mq5` and its ML model files), checked against MT5 on the same ticks: 216 of 216 trades identical (`mt5_check.py`). See its README for the time / price / lot conversions. |

## How to run things from here

- **Compile / test an EA:** unchanged. `monitor/strategy_lab/axi_rig.py` and `monitor/deploy_ea.py` now look in `mt5/` first and
  then in `VSISA/mt5/`; `#include` files are taken from the EA's own folder first, then `mt5/`. Checked 2026-12-12:
  `axi_rig.compile_ea("VSISA")` and `("VSISA_Pullbacks")` compile with 0 errors, 0 warnings on the Axi rig.
- **Research scripts:** run them from the repo root as before, with the new path, e.g. `py VSISA/research/vsisa_court.py --arms core`.
  They still use the shared tools in `monitor/` (`mt5_headless.py`) and `monitor/strategy_lab/` (`axi_rig.py`, `trend_lab.py`,
  `rr_court.py`, `daily_dd.py`), which stay there.
- **The review page:** `py VSISA/dashboard/build_vsisa_page.py` (writes `VSISA/dashboard/vsisa_review.html`; the site rebuilds it on demand).

## Left outside this folder, on purpose

| Where | Why |
|---|---|
| `mt5/TriVsisa.mqh`, `mt5/bread_vsisa.mqh`, `mt5/bread_vsisa2.mqh`, `mt5/bw_vsisa.mqh`, `mt5/bws_vsisa.mqh`, `mt5/bws_vsisa2.mqh`, `mt5/saad_vsisa_hybrid_saad.mqh` | VSISA as an *engine inside other EAs* (Trinity_1min, bread_winner, the Saad hybrids). The MT5 build copies an EA's includes from its own folder, so they must sit beside those EAs. |
| `mt5/VsisaMetaModel.mqh`, `mt5/VsisaRegimeModel.mqh`, `mt5/VsisaExhaustModel.mqh`, `mt5/VsisaDrlPolicy.mqh` | the live ML models: included by `VSISA.mq5` **and** by `svh_diamond.mq5` and the hybrids; `vsisa_train.py` regenerates them there |
| `mt5/saad_vsisa_hybrid.mq5`, `mt5/saad_vsisa_diamond_hybrid.mq5`, `mt5/Hybrid_Saad15_VSISA5.mq5` and their builders in `monitor/strategy_lab/` (`build_hybrid.py`, `build_svd.py`, `build_svh_diamond.py`, `build_trinity.py`, `build_bread*.py`, `build_bws_pb.py`) | combined EAs (Saad + VSISA, + Diamond); they belong to those systems. The builders now read `VSISA.mq5` / `VSISA_Pullbacks.mq5` from `VSISA/mt5/`. |
| `monitor/london_sajid_trader.py`, `dashboard/claude_trader/london_sajid.html` | a different strategy (London breakout) from the same teacher |
| `winning_UHV_strategy/`, `dist/` | a frozen snapshot of the UHV project and a build payload: copies, not the working files |
| `VERSION_HISTORY.md`, `report.md`, `VERSION.md` | the project-wide ledgers; old entries keep their old paths (the table below translates them). `VERSION.md`'s "Which EA is which" rows point here now. |

## Old path → new path (the move of 2026-12-12)

| Old | New |
|---|---|
| `LAWS_VSISA.md` | `VSISA/LAWS_VSISA.md` |
| `LAWS_VSISA_INFER.md` | `VSISA/LAWS_VSISA_INFER.md` |
| `WINNING_STRATEGY_VSISA.md` | `VSISA/WINNING_STRATEGY_VSISA.md` |
| `VSISA_FINDINGS_2026_09_20.md` | `VSISA/docs/VSISA_FINDINGS_2026_09_20.md` |
| `VSISA_IMPLEMENTATION_AUDIT.md` | `VSISA/docs/VSISA_IMPLEMENTATION_AUDIT.md` |
| `VSISA_AXI_OPTIMISATION.md` | `VSISA/docs/VSISA_AXI_OPTIMISATION.md` |
| `monitor/strategy_lab/VSISA_BACKTEST_REPORT.md` | `VSISA/docs/VSISA_BACKTEST_REPORT.md` |
| `monitor/strategy_lab/VSA_RULE_SPEC.md` | `VSISA/docs/VSA_RULE_SPEC.md` |
| `monitor/_vsa_transcripts/*` | `VSISA/course/vsa_transcripts_first_pass/*` |
| `monitor/_vsisa_bars/*` | `VSISA/research/_vsisa_bars/*` |
| `monitor/_vsisa_transcripts/*` | `VSISA/course/vsisa_transcripts/*` |
| `monitor/strategy_lab/ (63 VSISA scripts and results: vsisa_*, _vsisa_*, optuna_vsisa.*, zee_*vsisa*.jsonl, axi_sweep.py, pb_lab.py, why_no_trade.py, vml_test*.sh, _fade_test*, _night_t*, _min_*, _pb_*, _entry_*, _daily_check.py)` | `VSISA/research/ (same names)` |
| `testing/vsisa 9 october/*` | `VSISA/testing/vsisa 9 october/*` |
| `monitor/_vsa_part1_transcript.txt` | `VSISA/course/vsa_transcripts_first_pass/_vsa_part1_transcript.txt` |
| `monitor/_vsisa_transcribe.py` | `VSISA/course/_vsisa_transcribe.py` |
| `monitor/_vsisa_subs_to_text.py` | `VSISA/course/_vsisa_subs_to_text.py` |
| `monitor/_vsa_pipeline.py` | `VSISA/course/_vsa_pipeline.py` |
| `monitor/_csm_transcribe.py` | `VSISA/course/_csm_transcribe.py` |
| `mt5/VSISA.mq5` | `VSISA/mt5/VSISA.mq5` |
| `mt5/VSISA_Minute.mq5` | `VSISA/mt5/VSISA_Minute.mq5` |
| `mt5/VSISA_Pullbacks.mq5` | `VSISA/mt5/VSISA_Pullbacks.mq5` |
| `mt5/VSISA_ml.mq5` | `VSISA/mt5/VSISA_ml.mq5` |
| `mt5/ExportVsisaDeals.mq5` | `VSISA/mt5/ExportVsisaDeals.mq5` |
| `mt5/VsisaTickImport.mq5` | `VSISA/mt5/VsisaTickImport.mq5` |
| `mt5/VsisaDrlPolicy_s0.mqh` | `VSISA/mt5/VsisaDrlPolicy_s0.mqh` |
| `mt5/VsisaDrlPolicy_s1.mqh` | `VSISA/mt5/VsisaDrlPolicy_s1.mqh` |
| `mt5/VsisaMetaModel_cls.mqh` | `VSISA/mt5/VsisaMetaModel_cls.mqh` |
| `mt5/VsisaMetaModel_reg.mqh` | `VSISA/mt5/VsisaMetaModel_reg.mqh` |
| `mt5/_vsisa_bars.ini` | `VSISA/mt5/_vsisa_bars.ini` |
| `mt5/_vsisa_court.ini` | `VSISA/mt5/_vsisa_court.ini` |
| `mt5/_vsisa_sep_build.ini` | `VSISA/mt5/_vsisa_sep_build.ini` |
| `mt5/_vsisa_sweep.ini` | `VSISA/mt5/_vsisa_sweep.ini` |
| `mt4/VSISA.mq4` | `VSISA/mt4/VSISA.mq4` |
| `tradingview/VSISA_Setups.pine` | `VSISA/tradingview/VSISA_Setups.pine` |
| `tradingview/VSISA_Volume.pine` | `VSISA/tradingview/VSISA_Volume.pine` |
| `meta_labeling_system/src/vsisa_train.py` | `VSISA/meta_labeling/src/vsisa_train.py` |
| `meta_labeling_system/models/vsisa_meta.json` | `VSISA/meta_labeling/models/vsisa_meta.json` |
| `meta_labeling_system/mql5/VsisaDrlPolicy.mqh` | `VSISA/meta_labeling/mql5/VsisaDrlPolicy.mqh` |
| `meta_labeling_system/mql5/VsisaExhaustModel.mqh` | `VSISA/meta_labeling/mql5/VsisaExhaustModel.mqh` |
| `meta_labeling_system/mql5/VsisaMetaModel.mqh` | `VSISA/meta_labeling/mql5/VsisaMetaModel.mqh` |
| `meta_labeling_system/mql5/VsisaRegimeModel.mqh` | `VSISA/meta_labeling/mql5/VsisaRegimeModel.mqh` |
| `monitor/vsisa_paper_trader.py` | `VSISA/paper_trader/vsisa_paper_trader.py` |
| `monitor/strategy_lab/vsisa_live_config.json` | `VSISA/paper_trader/vsisa_live_config.json` |
| `dashboard/claude_trader/vsisa.html` | `VSISA/dashboard/vsisa_paper.html` |
| `dashboard/reviews/vsisa.html` | `VSISA/dashboard/vsisa_review.html` |
| `monitor/build_vsisa_page.py` | `VSISA/dashboard/build_vsisa_page.py` |
| `monitor/_send_vsisa_url.py` | `VSISA/dashboard/_send_vsisa_url.py` |
| `monitor/vsisa_live.json` | `VSISA/paper_trader/vsisa_live.json` |
| `monitor/vsisa_paper_trader.log` | `VSISA/paper_trader/vsisa_paper_trader.log` |
