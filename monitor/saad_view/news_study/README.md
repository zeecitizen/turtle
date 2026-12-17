# Saad C MaxPos3: the news losses (9-10 Dec 2026) and the tail losses (19 Nov 2026)

Zee 2026-12-15. Study of the AWS EA `mt5/Saad_C_MaxPos3.mq5` (setting `../settings/C_maxpos3_export.json`). Findings:
`daily_reports/2026-12/REPORT_2026-12-15_saad_c_news_and_tail_losses.md`.

| Script | What |
|---|---|
| `news_study.py` | the setting on Turtle TV's 4-year m15 tester; every big loss against MT5's calendar (`mt5/NewsCalendarExport.mq5` -> Common Files `news_calendar.csv`) |
| `loss_profile.py` | losers vs winners: holding time, entry hour (UTC), news windows, open across a release |
| `exit_grid.py` | the EA's own exits on the tester (time / no-progress / decay / loss cap), both halves |
| `news_flatten.py` | closing open trades before a release |
| `loss_features.py` | entry features (run-up, ADX, volatility, stacking), loss rate per bin, both halves |
| `mt5_saad.py`, `mt5_batch*.py` | MT5 Strategy Tester runs on PXBT XAUUSDp (rig `C:\mt5_rig_pxbt`), random delay, one run each |

Everything the tester prints is a hypothesis (CLAUDE.md). Blueberry server time is New York + 7 h; PXBT's is UTC.

- `pre_news.py` (18 Dec): news-day classes, pre-release market behaviour vs matched ordinary days, forensic of the 67 big losses, walk-forward filters, the three live losses. Report: daily_reports/2026-12/REPORT_2026-12-18_pre_news_behaviour.md
