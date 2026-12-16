"""Generate support deliverables: cable schedules, netlist CSV, manifests."""
import csv
import hashlib
import json
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
DATA = DOC / "06_SYSTEM_DATA"
HARN = DOC / "05_CABLE_AND_HARNESS"
PROJ = DOC / "01_EASYEDA_NATIVE_PROJECT"
for d in (HARN / "WIREVIZ_SOURCE", HARN / "PDF", HARN / "PNG", HARN / "SVG", PROJ / "EXPORTED_NETLIST"):
    d.mkdir(parents=True, exist_ok=True)

# copy harness sources and WireViz renders
for f in ["main_harness.yaml", "metering_harness.yaml"]:
    shutil.copy2(ROOT / "hardware" / "wiring" / f, HARN / "WIREVIZ_SOURCE" / f)
for ext, d in (("pdf", "PDF"), ("svg", "SVG"), ("png", "PNG")):
    for f in (ROOT / "hardware" / "wiring" / "renders").glob(f"*.{ext}"):
        shutil.copy2(f, HARN / d / f.name)

# wire schedule from YAML connections
rows = []
for fname in ["main_harness.yaml", "metering_harness.yaml"]:
    doc = yaml.safe_load((ROOT / "hardware" / "wiring" / fname).read_text(encoding="utf-8"))
    for ci, conn in enumerate(doc.get("connections") or []):
        # conn = [src, cable:[pins], dst]
        if len(conn) < 3:
            continue
        def one(d):
            if not isinstance(d, dict) or not d:
                return ("", "")
            k = next(iter(d))
            return (k, d[k])
        sdev, spin = one(conn[0])
        cname, cpins = one(conn[1])
        ddev, dpin = one(conn[2])
        def fmt(v):
            if isinstance(v, list):
                return "/".join(str(x) for x in v)
            return str(v)
        MAP = {"PS1": "TB1", "PS2": "TB2", "PSU_J5": "J5", "PSU_J6": "J6", "PSU_J7": "J7"}
        sdev = MAP.get(sdev, sdev)
        ddev = MAP.get(ddev, ddev)
        PINMAP = {("J3", "RELAY_IN1"): "3", ("J3", "RELAY_IN2"): "4",
                  ("J2", "PZEM_TX_5V"): "3", ("J2", "PZEM_RX_5V"): "2",
                  ("J8", "+5V"): "1", ("J8", "GND"): "2",
                  ("K1", "IN1"): "3", ("K1", "IN2"): "4"}
        spin = PINMAP.get((sdev, fmt(spin)), spin)
        dpin = PINMAP.get((ddev, fmt(dpin)), dpin)
        rows.append({
            "wire_id": f"W-{fname.split('_')[0].upper()}-{ci+1:03d}",
            "cable_id": cname,
            "source": f"{sdev}:{fmt(spin)}",
            "destination": f"{ddev}:{fmt(dpin)}",
            "pins": fmt(cpins),
            "source_file": fname,
            "status": "DOCUMENTED-EXTERNAL",
        })
with open(HARN / "WIRE_SCHEDULE.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# cable schedule from registry
cables = json.loads((DATA / "CABLE_REGISTRY.json").read_text(encoding="utf-8"))
with open(HARN / "CABLE_SCHEDULE.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["cable_id", "source_file", "gauge", "length_m", "wirecount", "color", "colors", "status"])
    w.writeheader(); w.writerows([{k: c.get(k, "") for k in w.fieldnames} for c in cables])
with open(HARN / "CABLE_BOM.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["cable_id", "description", "qty", "status"])
    for c in cables:
        w.writerow([c["cable_id"], f"{c.get('wirecount','')} conductor, {c.get('gauge','')}, {c.get('length_m','')} m", 1, c["status"]])

# netlist CSV
nl = json.loads((DATA / "easyeda_netlist_reopened.json").read_text(encoding="utf-8"))
with open(PROJ / "EXPORTED_NETLIST" / "easyeda_netlist.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["designator", "value", "pin", "pin_name", "net"])
    for uid, comp in (nl.get("components") or {}).items():
        ref = comp.get("props", {}).get("Designator", "")
        val = comp.get("props", {}).get("Value", "")
        for pin, info in (comp.get("pinInfoMap") or {}).items():
            w.writerow([ref, val, pin, info.get("name", ""), info.get("net", "")])
shutil.copy2(DATA / "easyeda_netlist_reopened.json", PROJ / "EXPORTED_NETLIST" / "easyeda_netlist.json")

# firmware GPIO mapping
gpio = list(csv.DictReader((ROOT / "hardware" / "interfaces" / "gpio_map.csv").open(encoding="utf-8")))
with open(DATA / "FIRMWARE_GPIO_MAPPING.csv", "w", newline="", encoding="utf-8") as f:
    fields = ["function", "physical_header", "esp_gpio", "direction", "voltage_level", "firmware_define", "schematic_ref", "verified_board_revision", "notes"]
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for r in gpio:
        w.writerow({k: r.get(k, "") for k in fields})

# source manifest
files = [
    ROOT / "hardware/kicad/smartplug.kicad_pcb",
    ROOT / "hardware/kicad/psu_rev_d.kicad_pcb",
    ROOT / "hardware/kicad/smartplug.kicad_sch",
    ROOT / "hardware/kicad/psu_rev_d.kicad_pro",
    ROOT / "firmware/main/board_config.h",
    ROOT / "hardware/carrier/netlist.csv",
    ROOT / "hardware/psu/netlist.csv",
    ROOT / "hardware/wiring/main_harness.yaml",
    ROOT / "hardware/wiring/metering_harness.yaml",
    ROOT / "bom/BOM_MASTER.csv",
]
manifest = {"project": "SMART-PLUG-V2", "revision": "REV_D_CORE_ONLY", "date": "2026-12-06", "files": []}
for f in files:
    if f.exists():
        manifest["files"].append({"path": str(f.relative_to(ROOT)).replace("\\", "/"),
                                  "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                                  "size": f.stat().st_size})
(DOC / "00_START_HERE" / "SOURCE_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print("support files written", len(rows), "wires", len(cables), "cables")
