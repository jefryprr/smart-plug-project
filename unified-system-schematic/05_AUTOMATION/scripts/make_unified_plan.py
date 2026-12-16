"""Build the single-sheet unified plan from the verified 46-component model."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "system-electrical-documentation" / "10_AUTOMATION" / "generated" / "build_plan.json"
OUT = Path(__file__).resolve().parents[1] / "generated"
OUT.mkdir(parents=True, exist_ok=True)

old = json.loads(OLD.read_text(encoding="utf-8"))
components = []
for page in old["pages"]:
    components.extend(page["components"])

POS = {
    "P1": (150, 3000), "PE1": (400, 3000), "TB1": (650, 3000), "F1_PSU": (850, 3000),
    "MOV1_PSU": (950, 2800), "TF1_PSU": (1050, 3000), "TB2": (1250, 3000),
    "PS1": (2000, 2950), "F2_PSU": (2150, 3050), "D1_PSU": (2450, 3050),
    "C1_PSU": (2750, 3050), "C2_PSU": (3050, 3050),
    "J5_PSU": (3350, 2850), "J6_PSU": (3650, 2850), "J7_PSU": (3950, 2850),
    "U2": (3500, 2500), "CT1": (3750, 2550), "J2": (3950, 2500),
    "U9": (4200, 2500), "C3": (4350, 2550), "R4": (4450, 2400), "R5": (4450, 2300),
    "J8": (150, 2200), "JP1": (350, 2200), "C1": (500, 2200), "C2": (800, 2200),
    "J1A": (500, 2050), "U1": (1100, 2050), "J1B": (1800, 2050),
    "R1": (150, 1250), "R2": (450, 1250), "C4": (750, 1250), "Q1": (1050, 1250),
    "J3": (1300, 1200), "K1": (1700, 1200), "X1": (2000, 1200),
    "R8": (150, 850), "J6": (450, 850), "SW1": (750, 850), "U10": (1100, 850),
    "R9": (1350, 850), "TP1": (1600, 850), "TP2": (1750, 850), "TP4": (1900, 850),
    "TP5": (2050, 850), "W5V_CARRIER": (2300, 1200),
}

FIX = {"TP-?????": "TP-?????", "??35P-C0805": "??35P-C0805", "4A5x20?????": "4A5x20?????", "R0805??": "R0805??"}
for c in components:
    if c["device"] in FIX:
        c["device"] = FIX[c["device"]]
    x, y = POS[c["ref"]]
    c["x"] = x
    c["y"] = y
    c["page"] = "SHEET_1"
    c["rot"] = 0

texts = [
    (80, 3230, "UNIFIED SMART PLUG SYSTEM ELECTRICAL SCHEMATIC"),
    (80, 3180, "REV_D_CORE_ONLY / DOC-A — one continuous sheet — all verified PCB, module and harness connections"),
    (80, 3140, "Z01 AC INPUT / Z02 AC PROTECTION / Z03 PSU BOARD / Z04 PZEM + UART — MAINS DOMAIN: 230 VAC — NOT A SAFETY APPROVAL"),
    (80, 2300, "Z05 CARRIER BOARD + ESP32 + SOCKETS / Z06 RELAY DRIVER + BUTTON + TEST POINTS"),
    (2000, 2300, "Z07 DC DISTRIBUTION + EXTERNAL CONNECTIONS"),
    (2000, 1500, "CABLE ASSEMBLY REFERENCES: W5V_CARRIER / W5V_RELAY / WRELAY / W_TTL / W_CT / W_PZEM_5V"),
    (2000, 700, "UNRESOLVED (HOLD): PZEM pin order; relay module pinout/rating; Type F plug/socket/PE stud; CT orientation; DS18B20 wire; JP1/USB backfeed; 8A vs 6.3A holder."),
    (80, 650, "NOTES: 1) PCB internal copper vs external cable: external wires are drawn/labelled with cable IDs. 2) PE is P1-PE1-X1 only; never switched/fused."),
    (80, 600, "3) +5V_PRE, +5V, +5V_IN are separate nets; JP1 links +5V_IN to +5V. 4) PZEM L/N sense at TB2 before relay. CT on L only."),
    (80, 550, "5) U9 is a level shifter, not a galvanic barrier. 6) Do not energize mains; qualified review and hipot/leakage required."),
    (80, 500, "7) NC pins are intentional; see S13/connector registry. 8) All values/refs from PCB rev REV_D_CORE_ONLY."),
]

plan = {
    "projectId": "47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190",
    "schematicName": "UNIFIED",
    "pages": [{
        "name": "SHEET_1", "title": "UNIFIED SMART PLUG SYSTEM ELECTRICAL SCHEMATIC", "size": "A0",
        "texts": [[x, y, t] for x, y, t in texts],
        "rects": [],
        "components": components,
    }],
}
(OUT / "unified_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
print("components", len(components), "texts", len(texts))
