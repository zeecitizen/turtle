import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mt5_saad
from mt5_batch import wait_rig_idle
RUNS = [("y26_base_r2", {}, 200000), ("y26_base_r3", {}, 200000), ("y26_cap20_r2", {"InpXLossCap": "20"}, 200000), ("y26_cap20_r3", {"InpXLossCap": "20"}, 200000),
        ("y26_risk5_10k", {"InpRiskPct": "5"}, 10000), ("y26_risk10_10k", {"InpRiskPct": "10"}, 10000)]
for tag, sets, dep in RUNS:
    if (mt5_saad.OUT / f"{tag}.json").exists():
        continue
    for attempt in range(3):
        wait_rig_idle()
        r = mt5_saad.run(tag, "2026.01.02", "2026.12.15", sets, deposit=dep)
        if "error" not in r: break
    print(json.dumps({k: v for k, v in r.items() if k not in ("big_losses", "sets")}), flush=True)
