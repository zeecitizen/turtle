"""update_chart.py - Turtle TV's "Update chart to latest ticks" button (Zee 2026-12-10: "make a button out of this that can replace the button ...
'take TradingView settings'").

Started by server.py (POST /api/update_chart) as its own process, because the append has to run while Turtle TV is stopped (the server keeps the
tick files memory-mapped):
  1. asks the Blueberry terminal's TurtleTickExportService (mt5/TurtleTickExportService.mq5) for the candles and ticks after the last stored ones
  2. stops Turtle TV, appends them (append_m15_data.py: backup first, every earlier candle checked unchanged), starts Turtle TV again
Progress in simdata/update_status.json (GET /api/update_status): state running / done / uptodate / error, phase, msg.

   py monitor/saad_view/update_chart.py [--server-pid N]"""
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SIMDATA = HERE / "simdata"
ROOT = HERE.parents[1]
STATUS = SIMDATA / "update_status.json"
COMMON = Path.home() / "AppData" / "Roaming" / "MetaQuotes" / "Terminal" / "Common" / "Files"
REQ, MT5_STATUS = COMMON / "turtle_export_request.txt", COMMON / "turtle_export_status.txt"
PORT = 8773
KEEP_BACKUPS = 3


def status(state, phase, msg, **extra):
    d = {"state": state, "phase": phase, "msg": msg, "at": time.time(), "pid": os.getpid(), **extra}
    if STATUS.exists():
        try:
            d.setdefault("started", json.loads(STATUS.read_text(encoding="utf-8")).get("started"))
        except (OSError, ValueError):
            pass
    if state == "running" and phase == "start":
        d["started"] = time.time()
    tmp = STATUS.with_suffix(".tmp")
    tmp.write_text(json.dumps(d), encoding="utf-8")
    os.replace(tmp, STATUS)


def fmt(t):
    return datetime.fromtimestamp(int(t), timezone.utc).strftime("%d %b %Y %H:%M")


BB_EXE = Path(r"C:\Program Files\Blueberry Markets MetaTrader 5 Terminal\terminal64.exe")


def bb_pids():
    """process ids of the Blueberry terminal (not the MT5 rigs, which run their own terminal64.exe copies)"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Process terminal64 -ErrorAction SilentlyContinue | Select Id,Path | ConvertTo-Json -Compress"],
                       capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
    if not r:
        return []
    d = json.loads(r)
    return [x["Id"] for x in (d if isinstance(d, list) else [d]) if str(x.get("Path") or "").lower() == str(BB_EXE).lower()]


def start_bb_with_script():
    """Blueberry MT5 started with the one-off export script (mt5/TurtleTickExportOnce.mq5); it stays open afterwards"""
    ini = SIMDATA / "turtle_export_startup.ini"
    ini.write_text("[StartUp]\nScript=TurtleTickExportOnce\nSymbol=XAUUSD\nPeriod=M15\n", encoding="utf-16")
    subprocess.Popen([str(BB_EXE), f"/config:{ini}"], creationflags=0x00000008 | 0x00000200, close_fds=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)


def wait_mt5(t0, limit):
    """the export's answer: (ticks, m1, m15, to), None = no answer within limit s"""
    last = ""
    while time.time() - t0 < limit:
        time.sleep(1)
        s = MT5_STATUS.read_text(encoding="ascii", errors="ignore").strip() if MT5_STATUS.exists() else ""
        if s.startswith("done"):
            p = s.split()
            return int(p[1]), int(p[2]), int(p[3]), " ".join(p[4:])
        if s.startswith("error"):
            raise RuntimeError("Blueberry MT5: " + s[6:])
        if s and s != last:
            last = s
            status("running", "mt5", "Blueberry MT5: " + s.replace("running ", ""))
            t0 = time.time() if limit < 60 else t0                # the service answered: give the export its own time
            limit = max(limit, 1800)
    return None


def ask_mt5(bars_from, ticks_from):
    """(ticks, m1, m15, to) from the Blueberry terminal - the always-on service first; if it does not answer, the terminal is (re)started with
    the one-off export script. Raises with a plain reason."""
    if not BB_EXE.exists():
        raise RuntimeError(f"Blueberry MT5 is not installed at {BB_EXE}")
    MT5_STATUS.unlink(missing_ok=True)
    REQ.write_text(f"{bars_from} {ticks_from}", encoding="ascii")
    pids = bb_pids()
    if pids:
        r = wait_mt5(time.time(), 15)                              # the service polls every second
        if r:
            return r
        status("running", "mt5", "Blueberry MT5 has no export service running: closing it and opening it again with the export script "
                                  "(its charts and EAs come back from its profile)")
        for pid in pids:
            subprocess.run(["taskkill", "/PID", str(pid)], capture_output=True)   # a normal close (saves the profile)
        for _ in range(30):
            time.sleep(1)
            if not bb_pids():
                break
        else:
            for pid in bb_pids():
                subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            time.sleep(2)
    else:
        status("running", "mt5", "opening Blueberry MT5 with the export script")
    if not REQ.exists():                                           # consumed by a service that then died: ask again
        REQ.write_text(f"{bars_from} {ticks_from}", encoding="ascii")
    MT5_STATUS.unlink(missing_ok=True)
    start_bb_with_script()
    r = wait_mt5(time.time(), 180)
    if r:
        return r
    REQ.unlink(missing_ok=True)
    raise RuntimeError("Blueberry MT5 did not export within 3 minutes. Open it, log in (File > Login to Trade Account) and press the button again.")


def port_busy():
    r = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, creationflags=0x08000000).stdout
    return any(f"127.0.0.1:{PORT} " in ln and "LISTENING" in ln for ln in r.splitlines())


def stop_server(pid):
    """stop Turtle TV - the server process only (not /T: this updater must survive it)"""
    if pid:
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, creationflags=0x08000000)
    for _ in range(60):
        if not port_busy():
            time.sleep(1)                                          # let the OS release its file handles
            return
        time.sleep(1)
    raise RuntimeError("Turtle TV did not stop (port 8773 still busy)")


def start_server():
    exe = Path(sys.executable)
    pyw = exe.with_name("pythonw.exe") if exe.with_name("pythonw.exe").exists() else exe
    subprocess.Popen([str(pyw), str(HERE / "server.py")], cwd=str(ROOT), creationflags=0x00000008 | 0x00000200,   # DETACHED, new group
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, close_fds=True)
    for _ in range(120):                                           # wait until it answers
        if port_busy():
            return True
        time.sleep(1)
    return False


def prune_backups():
    b = sorted(SIMDATA.glob("backup_append_*"))
    for old in b[:-KEEP_BACKUPS]:
        shutil.rmtree(old, ignore_errors=True)


def main(server_pid):
    status("running", "start", "reading the chart's last candle and tick")
    with np.load(SIMDATA / "m15.npz") as z:
        cut = int(z["t15"][-1])
    last_tick = float(np.memmap(SIMDATA / "m15_tick_raw_t.bin", dtype=np.float64, mode="r")[-1])
    status("running", "mt5", f"asking Blueberry MT5 for everything after {fmt(last_tick)}")
    ticks, m1, m15, to = ask_mt5(cut, int(last_tick))
    if ticks == 0:
        status("uptodate", "done", f"Already up to date: no ticks after {fmt(last_tick)} (Blueberry's latest: {to}).")
        return
    status("running", "stop", f"Blueberry MT5 sent {ticks:,} ticks and {m15:,} candles up to {to} · restarting Turtle TV to add them")
    try:
        stop_server(server_pid)
    except RuntimeError as e:
        status("error", "stop", f"{e} - nothing was changed")
        return
    import append_m15_data
    try:
        status("running", "append", f"adding {ticks:,} ticks and {m1:,} minutes to the chart data (backup first)")
        r = append_m15_data.main(COMMON / "turtle_export_M15.csv", COMMON / "turtle_export_M1.csv", COMMON / "turtle_export_ticks.csv")
    except BaseException as e:                                     # noqa: BLE001 - put the data back as it was, start Turtle TV again
        b = sorted(SIMDATA.glob("backup_append_*"))
        if b:
            try:
                append_m15_data.rollback(b[-1])
            except Exception:                                      # noqa: BLE001
                pass
        start_server()
        status("error", "append", f"Adding the data failed, the chart data was put back as it was: {e}", tb=traceback.format_exc()[-2000:])
        return
    prune_backups()
    status("running", "restart", "starting Turtle TV with the new data")
    if not start_server():
        status("error", "restart", "The data was added, but Turtle TV did not start again: double-click monitor/saad_view/start_turtle_tv.bat")
        return
    status("done", "done", f"The chart now runs to {r['last']} UTC: +{r['candles'] - r['candles_before']:,} candles, +{r['ticks']:,} ticks.", result=r)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    pid = int(sys.argv[sys.argv.index("--server-pid") + 1]) if "--server-pid" in sys.argv else 0
    try:
        main(pid)
    except Exception as e:                                         # noqa: BLE001
        status("error", "mt5", str(e), tb=traceback.format_exc()[-2000:])
