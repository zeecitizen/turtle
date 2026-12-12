@echo off
rem Turtle Trader VSISA - Turtle TV UHV's tester on Blueberry XAUUSD ticks: http://127.0.0.1:8776/  (data: build_xauusd.py)
cd /d C:\Users\zeesh\turtle
start "" "C:\Users\zeesh\AppData\Local\Programs\Python\Python312-arm64\pythonw.exe" VSISA\TurtleTraderVSISA\server.py
timeout /t 3 >nul
start "" http://127.0.0.1:8776/
