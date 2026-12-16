"""Build the compact custom wide-format optimized layout plan (4676 x 2338)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "unified-system-schematic/05_AUTOMATION/generated/unified_plan.json"
OUT = ROOT / "unified-system-schematic/05_AUTOMATION/generated/optimized_plan.json"

POS = {
    # Z01/Z02 AC input + protection + PSU mains
    "P1": (150, 1750), "PE1": (150, 1550), "TB1": (400, 1750),
    "F1_PSU": (650, 1750), "MOV1_PSU": (650, 1500), "TF1_PSU": (950, 1750),
    "TB2": (950, 1500), "PS1": (350, 1200),
    # Z03 DC distribution + Z04 carrier input
    "F2_PSU": (1500, 1750), "D1_PSU": (1750, 1750), "C1_PSU": (2000, 1750),
    "C2_PSU": (2250, 1750), "J5_PSU": (1500, 1500), "J6_PSU": (1750, 1500),
    "J7_PSU": (2000, 1500), "J8": (2200, 1500),
    "JP1": (700, 1200), "C1": (950, 1200), "C2": (1200, 1200),
    # Z05 ESP32 + sockets
    "J1A": (2420, 1450), "U1": (3050, 1450), "J1B": (3750, 1450),
    # Z06/Z07 PZEM + logic
    "U2": (2500, 1750), "CT1": (2750, 1750), "J2": (3000, 1750),
    "U9": (3300, 1750), "R4": (3650, 1800), "R5": (3650, 1700), "C3": (3950, 1750),
    # Z08 relay driver
    "R1": (2400, 1000), "R2": (2700, 1000), "C4": (3000, 1000),
    "Q1": (3300, 1000), "J3": (3600, 1000),
    # Z09 relay + output + cable component
    "K1": (4350, 1600), "X1": (4350, 1350), "W5V_CARRIER": (2250, 1100),
    # Z10 user input / sensor / test
    "R8": (2400, 700), "J6": (2650, 700), "SW1": (2900, 700),
    "U10": (3150, 700), "R9": (3400, 700), "TP1": (3650, 700),
    "TP2": (3800, 700), "TP4": (3950, 700), "TP5": (4100, 700),
}

plan = json.loads(SRC.read_text(encoding="utf-8"))
plan["projectId"] = "9dd395a8809d08d22a87488d1eaa7cd3ef5232d8c8152090415c9fe9bbe9ffb9"
plan["schematicName"] = "UNIFIED_OPT"
page = plan["pages"][0]
page["name"] = "SHEET_1"
page["size"] = "CUSTOM 4676x1900"
page["title"] = "UNIFIED SMART PLUG SYSTEM ELECTRICAL SCHEMATIC — OPTIMIZED"
page["texts"] = [
    [100, 1840, "UNIFIED SMART PLUG SYSTEM ELECTRICAL SCHEMATIC — OPTIMIZED COMPACT LAYOUT"],
    [100, 1800, "REV_D_CORE_ONLY / DOC-A / OPT — one continuous wide-format sheet — native EasyEDA objects — NOT A SAFETY APPROVAL"],
    [100, 1770, "MAINS 230 VAC: Z01 AC INPUT / Z02 PROTECTION / Z03 PSU — SELV: Z04 DC / Z05 ESP32 / Z06 LOGIC / Z07 RELAY — PE DEDICATED"],
]
for c in page["components"]:
    if c["ref"] not in POS:
        raise SystemExit(f"missing position for {c['ref']}")
    c["x"], c["y"] = POS[c["ref"]]
    c["rot"] = 0
OUT.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
print("wrote", OUT, "components", len(page["components"]), "texts", len(page["texts"]))
