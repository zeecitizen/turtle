"""pure_saad.py - the setting "Pure Saad": every rule of mt5/RULES_EMA_SAAD.md (Saad's own document) as EA settings, and nothing else
(Zee 2026-12-10: "build a setting called: Pure Saad - in this make sure every rule follows the document, including the trailing").

   py monitor/saad_view/pure_saad.py        -> settings/saved/Pure Saad.json (+ the tester's numbers)

Every line of the document -> the settings it sets (EA Saad_strategy_15min v1.40 names). Not in the document = switched off.
"""
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

RULES = [
    # (the document's words, {settings})
    ("on 5 minute, or max 15 minute timeframe", {}),                                                   # the M15 data / an M15 chart
    ("PINBAR (like a thumb pin) or MARIBUZU", {"InpUsePin": "true", "InpMarubozu": "true", "InpHammer": "false", "InpStar": "false",
                                               "InpMinRangeAtr": "0"}),
    ("LONG ... made on 9 EMA", {"InpEmaFast": "9", "InpLongRule": "0", "InpTouchMode": "0"}),
    ("SHORT ... made on 50 EMA", {"InpEmaSlow": "50", "InpShortLine": "0"}),
    ("next candle or next to next candle to break the high / low (skip if not broken within 2 candles)",
     {"InpBreakBars": "2", "InpBreakPips": "0", "InpEntryMode": "0"}),
    ("SL 20 pips below / above the pinbar / maribuzu", {"InpSlMode": "0", "InpSlPips": "20", "InpMaxRiskUsd": "0"}),
    ("LONG exit: a candle touches the 50 EMA = TP1", {"InpExitMode": "0", "InpLongExit": "0", "InpLongTpPips": "0", "InpFixTpPips": "0",
                                                       "InpMinTpPips": "0"}),
    ("at TP1: trailing SL 3 USD below the market (= 30 pips)", {"InpLongTouch": "1", "InpLongTrailUsd": "3", "InpTrailStepUsd": "0"}),
    ("TP2 = next liquidity (last resistance), then TP3 = the one beyond - in essence we exit at the trailing SL", {"InpLongResTp": "true"}),
    ("long whose 50 EMA is below the entry: the first target is the next resistance", {"InpLongResTp1": "true", "InpResTp1Ride": "false"}),
    ("SHORT exit: till next liquidity (last support)", {"InpShortTouch": "0", "InpShortTpPips": "0", "InpMaxTpPips": "0",
                                                         "InpSwingPivot": "3", "InpSwingLook": "100"}),
    ("a LONG with no target (its 50 EMA below the entry and no resistance above - the document is silent): the same $3 (30 pips) trail, "
     "from the entry, behind the best price; longs only, nothing before TP1 for the others",
     {"InpTrail": "true", "InpTrailSide": "0", "InpRide": "true", "InpTrailMode": "1", "InpTrailPips": "30", "InpTrailStart": "0",
      "InpRideLock": "2", "InpLockPips": "0"}),
    ("no partial close, no breakeven / CTC at TP1 (not in the document)",
     {"InpPartialPct": "0", "InpTp1Be": "false", "InpBeTpPct": "0", "InpBeUsd": "0", "InpLockAtUsd": "0", "InpLockUsd": "0", "InpMaxBars": "0"}),
    ("we don't want to trade in choppy / range conditions (the chop filter as first built for this rule, v1.14: ER(16) 0.11)",
     {"InpChopEr": "0.11", "InpChopErLook": "16"}),
]
OFF = {   # not in the document: filters and later additions switched off, one trade at a time
    "InpAdxMin": "0", "InpAtrMinUsd": "0", "InpAtrMaxUsd": "0", "InpSessFrom": "0", "InpSessTo": "24", "InpSkipDow": "-1", "InpHtfMin": "0",
    "InpTrendAlign": "false", "InpPriceSide": "false", "InpSlopePips": "0", "InpEmaGapPips": "0", "InpMaxSpreadPts": "0", "InpCoolBars": "0",
    "InpDayLossUsd": "0", "InpDayTargetUsd": "0", "InpDayLossPct": "0", "InpCloseLossMins": "0", "InpNoNewMins": "0", "InpMaxPos": "1",
    "InpReplace": "false", "InpLongExitAbove": "false", "InpSkipBothEma": "false", "InpBuys": "true", "InpSells": "true",
    "InpBandsB": "1" * 21, "InpBandsS": "1" * 21, "InpBandOff": "0", "InpHours": "1" * 24, "InpRiskPct": "0", "InpDexRiskSizing": "false",
    "InpProbeMode": "0", "InpErSize": "false", "InpMicroDtw": "false", "InpMicroVpin": "false", "InpMicroHmm": "false", "InpMlFilter": "false",
    "InpXTgt": "0", "InpXFb": "0", "InpXCx": "0", "InpXP1R": "0", "InpXP2R": "0", "InpXBeR": "0", "InpXLockR": "0", "InpXTr": "0",
    "InpXMaxBars": "0", "InpXStaleBars": "0", "InpXAdxExit": "0", "InpXFriHour": "0", "InpXLossCap": "0", "InpXLpR": "0", "InpXDecayBars": "0",
}
for fam in ("kelt", "va", "vwap", "asia", "ib"):                       # the v1.38 range-box families: every box ticked
    for side in ("B", "S"):
        OFF[f"ox_{fam}_{side}"] = None                                  # filled with all-1 strings of their own length below


def build():
    import server
    import axi_rig
    inp = server.full_inputs({})
    for k in [k for k in OFF if OFF[k] is None]:
        OFF[k] = "1" * len(str(inp.get(k, "")))
    for _, sets in RULES:
        inp.update(sets)
    inp.update({k: v for k, v in OFF.items() if k in inp})
    dfl = axi_rig.ea_defaults(server.EA)
    return inp, {k: v for k, v in inp.items() if not server.same(v, dfl.get(k))}


def main():
    inp, changed = build()
    j = json.loads(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8773/api/sim", data=json.dumps(
        {"inputs": inp, "ds": "m15", "ema": False, "setups": False}).encode(), headers={"Content-Type": "application/json"}), timeout=1800).read())
    y = j["year"]
    rec = {"name": "Pure Saad", "inputs": inp, "changed": changed, "ds": "m15", "mode": "ea",
           "result": {"trades": y["n"], "wr": y["wr"], "net": y["net"], "pf": y["pf"], "dd": y["dd"], "worst": y["worst_loss"]},
           "lab": {}, "lab_describe": "",
           "rules": [w for w, _ in RULES]}
    (HERE / "settings" / "saved" / "Pure Saad.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(f"saved Pure Saad: {len(changed)} settings differ from the EA defaults")
    for part in ("year", "train", "test"):
        s = j[part]
        print(f"  {part:5s} {s['n']:5d} trades  WR {s['wr']:5.1f}%  net {s['net']:+10.0f}  PF {s['pf']:.2f}  DD {s['dd']:.0f}  worst {s['worst_loss']:+.0f}")


if __name__ == "__main__":
    main()
