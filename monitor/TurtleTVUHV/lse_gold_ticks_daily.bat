@echo off
REM Daily run of the gold futures tick download (Windows scheduled task "Turtle LSE gold ticks").
REM The free plan allows 12.5 million rows a day; lse_gold_ticks.py resumes from data\gold_futures_ticks\manifest.json.
cd /d "%~dp0..\.."
echo ---- %date% %time% >> "data\gold_futures_ticks\download.log"
"C:\Users\zeesh\AppData\Local\Programs\Python\Python312-arm64\python.exe" -u "monitor\TurtleTVUHV\lse_gold_ticks.py" >> "data\gold_futures_ticks\download.log" 2>&1
