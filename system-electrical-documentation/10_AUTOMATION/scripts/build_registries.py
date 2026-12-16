"""Generate canonical registries from the build plan and EasyEDA result."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "generated"
DATA = ROOT / "system-electrical-documentation" / "06_SYSTEM_DATA"
DATA.mkdir(parents=True, exist_ok=True)

plan = json.loads((OUT / "build_plan.json").read_text(encoding="utf-8"))
build = json.loads((OUT / "build_native_result.json").read_text(encoding="utf-8-sig"))
carrier = json.loads((OUT / "carrier_pcb.json").read_text(encoding="utf-8"))
psu = json.loads((OUT / "psu_pcb.json").read_text(encoding="utf-8"))

build_by_ref = {c["ref"]: c for c in build["components"]}

CATEGORY = {
    "P1": "AC input connector", "X1": "AC output connector", "PE1": "Protective earth terminal",
    "TB1": "Mains terminal block", "TB2": "Mains terminal block",
    "F1_PSU": "Fuse holder", "MOV1_PSU": "MOV", "TF1_PSU": "Thermal cutoff",
    "PS1": "AC/DC power module", "F2_PSU": "PTC", "D1_PSU": "TVS",
    "C1_PSU": "Capacitor", "C2_PSU": "Capacitor", "C1": "Capacitor", "C2": "Capacitor",
    "C3": "Capacitor", "C4": "Capacitor",
    "J5_PSU": "Connector", "J6_PSU": "Connector", "J7_PSU": "Connector", "J8": "Connector",
    "J2": "Connector", "J3": "Connector", "J6": "Connector",
    "JP1": "Jumper", "J1A": "Socket", "J1B": "Socket",
    "U1": "MCU module", "U2": "Energy meter module", "CT1": "Current transformer",
    "R1": "Resistor", "R2": "Resistor", "R4": "Resistor", "R5": "Resistor",
    "R8": "Resistor", "R9": "Resistor", "U9": "Logic IC", "Q1": "MOSFET",
    "K1": "Relay module", "SW1": "Push button", "TP1": "Test point", "TP2": "Test point",
    "TP4": "Test point", "TP5": "Test point", "U10": "Temperature sensor",
    "W5V_CARRIER": "Cable assembly",
}

NET_META = {
    "L_IN": ("PSU", "MAINS", "230 VAC", "AC line input", "PCB-VERIFIED"),
    "L_FUSED": ("PSU", "MAINS", "230 VAC", "Fused AC line", "PCB-VERIFIED"),
    "L_LOAD": ("PSU/SYSTEM", "MAINS", "230 VAC", "Protected AC line to relay/PZEM", "PCB-VERIFIED"),
    "N_MAINS": ("PSU/SYSTEM", "MAINS", "230 VAC", "AC neutral", "PCB-VERIFIED"),
    "LOAD_L": ("OFFBOARD", "MAINS", "230 VAC", "Switched load line", "DOCUMENTED-EXTERNAL"),
    "LOAD_N": ("OFFBOARD", "MAINS", "230 VAC", "Switched load neutral", "DOCUMENTED-EXTERNAL"),
    "PE": ("OFFBOARD", "PROTECTIVE_EARTH", "0 V (PE)", "Protective earth", "DOCUMENTED-EXTERNAL"),
    "+5V_PRE": ("PSU", "SELV_5V", "5 VDC", "Pre-PTC 5 V rail", "PCB-VERIFIED"),
    "+5V": ("SYSTEM", "SELV_5V", "5 VDC", "Protected 5 V rail", "PCB-VERIFIED"),
    "+5V_IN": ("CARRIER", "SELV_5V", "5 VDC", "Carrier 5 V input before JP1", "PCB-VERIFIED"),
    "+3V3": ("CARRIER/SYSTEM", "SELV_3V3", "3.3 VDC", "3.3 V logic rail", "PCB-VERIFIED"),
    "GND": ("SYSTEM", "SELV_0V", "0 V", "Common SELV return", "PCB-VERIFIED"),
    "RELAY_CTRL": ("CARRIER", "SELV_SIGNAL", "3.3 V logic", "GPIO4 relay control", "PCB-VERIFIED"),
    "RELAY_GATE": ("CARRIER", "SELV_SIGNAL", "0-3.3 V", "MOSFET gate", "PCB-VERIFIED"),
    "RELAY_IN": ("CARRIER", "SELV_SIGNAL", "0/5 V", "Relay module active-LOW input", "PCB-VERIFIED"),
    "BUTTON": ("CARRIER", "SELV_SIGNAL", "3.3 V logic", "Button input", "PCB-VERIFIED"),
    "PZEM_TX_3V3": ("CARRIER", "SELV_UART", "3.3 V", "ESP32 TX to 74HCT125", "PCB-VERIFIED"),
    "PZEM_RX_3V3": ("CARRIER", "SELV_UART", "3.3 V", "Divider output to ESP32 RX", "PCB-VERIFIED"),
    "PZEM_TX_5V": ("CARRIER", "SELV_UART", "5 V", "PZEM TX / divider input", "PCB-VERIFIED"),
    "PZEM_RX_5V": ("CARRIER", "SELV_UART", "5 V", "74HCT125 output to PZEM RX", "PCB-VERIFIED"),
    "CT_P": ("OFFBOARD", "ISOLATED_SENSOR", "CT secondary", "CT positive", "DOCUMENTED-EXTERNAL"),
    "CT_N": ("OFFBOARD", "ISOLATED_SENSOR", "CT secondary", "CT negative", "DOCUMENTED-EXTERNAL"),
    "DS18B20_DQ": ("CARRIER/OFFBOARD", "SELV_1WIRE", "3.3 V", "1-Wire data", "FIRMWARE-VERIFIED"),
}

# component registry
components = []
for page in plan["pages"]:
    for c in page["components"]:
        b = build_by_ref.get(c["ref"], {})
        pins = b.get("pins", [])
        components.append({
            "system_id": c["orig"],
            "easyeda_designator": c["ref"],
            "board": c["board"],
            "page": page["name"],
            "category": CATEGORY.get(c["ref"], "Component"),
            "device": c["device"],
            "value": c["value"],
            "description": c["desc"],
            "pin_count": len(pins),
            "mapped_pin_count": len(c["pins"]),
            "nc_pins": c.get("nc", []),
            "status": c["status"],
            "note": c.get("note", ""),
            "evidence": "PCB-VERIFIED" if c["board"] in ("CARRIER", "PSU") else "DOCUMENTED-EXTERNAL",
        })

# pin registry
pins = []
for page in plan["pages"]:
    for c in page["components"]:
        b = build_by_ref.get(c["ref"], {})
        bmap = {p["number"]: p for p in b.get("pins", [])}
        all_numbers = sorted(set(list(c["pins"].keys()) + [str(x) for x in c.get("nc", [])]), key=lambda x: int(x) if x.isdigit() else x)
        for num in all_numbers:
            bp = bmap.get(num, {})
            net = c["pins"].get(num, "")
            pins.append({
                "pin_id": f"{c['ref']}.{num}",
                "system_id": c["orig"],
                "easyeda_designator": c["ref"],
                "board": c["board"],
                "pin_number": num,
                "pin_name": bp.get("name", num),
                "side": bp.get("side", ""),
                "net": net,
                "status": "CONNECTED" if net else ("NC" if num in c.get("nc", []) else "UNMAPPED"),
                "evidence": "PCB-VERIFIED" if c["board"] in ("CARRIER", "PSU") and net else ("FIRMWARE-VERIFIED" if net == "DS18B20_DQ" else "DOCUMENTED-EXTERNAL"),
            })

# net registry
nets = {}
for p in pins:
    if not p["net"]:
        continue
    n = p["net"]
    if n not in nets:
        scope, domain, voltage, desc, evidence = NET_META.get(n, ("SYSTEM", "UNKNOWN", "UNKNOWN", "", "UNVERIFIED"))
        nets[n] = {"net": n, "scope": scope, "domain": domain, "nominal_voltage": voltage,
                   "description": desc, "evidence": evidence, "endpoints": []}
    nets[n]["endpoints"].append(p["pin_id"])

# add PCB net evidence for on-board nets
for board, data in (("CARRIER", carrier), ("PSU", psu)):
    for net, padlist in data["nets"].items():
        if net in nets:
            nets[net]["pcb_pad_count"] = len(padlist)
            nets[net]["pcb_pads"] = [f"{x['ref']}.{x['pad']}" for x in padlist]

# connector registry
CONNECTOR_REFS = {"P1", "X1", "PE1", "TB1", "TB2", "J5_PSU", "J6_PSU", "J7_PSU", "J8", "J2", "J3", "J6", "J1A", "J1B", "K1", "U2", "CT1"}
connectors = []
for c in components:
    if c["easyeda_designator"] in CONNECTOR_REFS:
        connectors.append({
            "connector_id": c["system_id"],
            "easyeda_designator": c["easyeda_designator"],
            "board": c["board"],
            "category": c["category"],
            "device": c["device"],
            "pin_count": c["pin_count"],
            "page": c["page"],
            "status": c["status"],
            "note": c["note"],
        })

# cable registry from YAML (design intent)
import yaml
wiring = ROOT / "hardware" / "wiring"
cables = []
for fname in ["main_harness.yaml", "metering_harness.yaml"]:
    doc = yaml.safe_load((wiring / fname).read_text(encoding="utf-8"))
    for name, spec in (doc.get("cables") or {}).items():
        cables.append({
            "cable_id": name,
            "source_file": fname,
            "gauge": spec.get("gauge"),
            "length_m": spec.get("length"),
            "wirecount": spec.get("wirecount"),
            "color": spec.get("color"),
            "colors": spec.get("colors"),
            "status": "DOCUMENTED-EXTERNAL",
        })

# reference mapping
refmap = [{"original_reference": c["system_id"], "easyeda_designator": c["easyeda_designator"],
           "board": c["board"], "page": c["page"], "device": c["device"], "value": c["value"]}
          for c in components]

DATA.joinpath("COMPONENT_REGISTRY.json").write_text(json.dumps(components, indent=2, ensure_ascii=False), encoding="utf-8")
DATA.joinpath("PIN_REGISTRY.json").write_text(json.dumps(pins, indent=2, ensure_ascii=False), encoding="utf-8")
DATA.joinpath("NET_REGISTRY.json").write_text(json.dumps(nets, indent=2, ensure_ascii=False), encoding="utf-8")
DATA.joinpath("CONNECTOR_REGISTRY.json").write_text(json.dumps(connectors, indent=2, ensure_ascii=False), encoding="utf-8")
DATA.joinpath("CABLE_REGISTRY.json").write_text(json.dumps(cables, indent=2, ensure_ascii=False), encoding="utf-8")
DATA.joinpath("CANONICAL_CONNECTIVITY.json").write_text(json.dumps({
    "project": "SMART-PLUG-V2", "revision": "REV_D_CORE_ONLY",
    "source": "PCB netlist + firmware + harness design intent + EasyEDA native netlist",
    "components": components, "pins": pins, "nets": nets, "connectors": connectors, "cables": cables,
}, indent=2, ensure_ascii=False), encoding="utf-8")

with open(DATA / "REFERENCE_MAPPING.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(refmap[0].keys()))
    w.writeheader(); w.writerows(refmap)

with open(DATA / "PIN_REGISTRY.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["pin_id", "system_id", "easyeda_designator", "board", "pin_number", "pin_name", "net", "status", "evidence"])
    w.writeheader(); w.writerows([{k: p[k] for k in w.fieldnames} for p in pins])

print("components", len(components), "pins", len(pins), "nets", len(nets), "connectors", len(connectors), "cables", len(cables))
