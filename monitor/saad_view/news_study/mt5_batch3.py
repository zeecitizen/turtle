import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mt5_saad
from mt5_batch import wait_rig_idle
RUNS = [("y25_base", {}, "2025.01.02", "2025.12.31"), ("y25_cap20", {"InpXLossCap": "20"}, "2025.01.02", "2025.12.31"),
        ("y25_base_r2", {}, "2025.01.02", "2025.12.31"), ("y25_cap20_r2", {"InpXLossCap": "20"}, "2025.01.02", "2025.12.31"),
        ("y26_fri20", {"InpXFriHour": "20"}, "2026.01.02", "2026.12.15"), ("y26_fri20_r2", {"InpXFriHour": "20"}, "2026.01.02", "2026.12.15")]
for tag, sets, a, b in RUNS:
    if (mt5_saad.OUT / f"{tag}.json").exists():
        continue
    for attempt in range(3):
        wait_rig_idle()
        r = mt5_saad.run(tag, a, b, sets)
        if "error" not in r: break
    print(json.dumps({k: v for k, v in r.items() if k not in ("big_losses", "sets")}), flush=True)
