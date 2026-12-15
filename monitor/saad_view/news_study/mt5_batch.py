"""MT5 batch on PXBT XAUUSDp 2026 (random delay, one run each): the live setting vs the candidate changes."""
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mt5_saad  # noqa: E402

FOMC_CPI_NFP = "Fed Interest Rate Decision,FOMC Press Conference,CPI m/m,Nonfarm Payrolls"
RUNS = [
    ("y26_maxpos2", {"InpMaxPos": "2"}),
    ("y26_maxpos1", {"InpMaxPos": "1"}),
    ("y26_news1_60_30", {"InpNewsMode": "1", "InpNewsBefore": "60", "InpNewsAfter": "30", "InpNewsSrvOffH": "0"}),
    ("y26_news2_60_30", {"InpNewsMode": "2", "InpNewsBefore": "60", "InpNewsAfter": "30", "InpNewsCloseMins": "5", "InpNewsSrvOffH": "0"}),
    ("y26_news1_all_30_30", {"InpNewsMode": "1", "InpNewsBefore": "30", "InpNewsAfter": "30", "InpNewsEvents": "", "InpNewsSrvOffH": "0"}),
    ("y26_news1_fomcday", {"InpNewsMode": "1", "InpNewsBefore": "480", "InpNewsAfter": "60", "InpNewsSrvOffH": "0"}),
    ("y26_time4", {"InpXMaxBars": "4"}),
    ("y26_time16", {"InpXMaxBars": "16"}),
    ("y26_cap20", {"InpXLossCap": "20"}),
]


def wait_rig_idle():
    for _ in range(90):
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "(Get-Process terminal64,metatester64 -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*mt5_rig_pxbt*' -or $_.Path -like '*liveupdate*' }).Count"],
                           capture_output=True, text=True)
        if (r.stdout.strip() or "0") == "0":
            return
        time.sleep(10)


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for tag, sets in RUNS:
        if only and tag not in only:
            continue
        if (mt5_saad.OUT / f"{tag}.json").exists():
            print(tag, "done before:", json.loads((mt5_saad.OUT / f"{tag}.json").read_text()).get("net"))
            continue
        for attempt in range(3):
            wait_rig_idle()
            r = mt5_saad.run(tag, "2026.01.02", "2026.12.15", sets)
            if "error" not in r:
                break
            print(tag, "attempt", attempt + 1, r["error"], flush=True)
        print(json.dumps({k: v for k, v in r.items() if k not in ("big_losses", "sets")}), flush=True)
