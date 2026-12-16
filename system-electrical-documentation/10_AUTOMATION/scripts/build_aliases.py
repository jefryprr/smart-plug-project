"""Create device registry and named aliases for key deliverables."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
DATA = DOC / "06_SYSTEM_DATA"

comps = json.loads((DATA / "COMPONENT_REGISTRY.json").read_text(encoding="utf-8"))
devices = {}
for c in comps:
    key = c["device"]
    d = devices.setdefault(key, {
        "device_id": f"DEV-{len(devices)+1:03d}",
        "device_name": key,
        "category": c["category"],
        "board_membership": [],
        "model": c["value"],
        "evidence": c["evidence"],
        "verification_status": c["status"],
        "components": [],
    })
    if c["board"] not in d["board_membership"]:
        d["board_membership"].append(c["board"])
    d["components"].append(c["easyeda_designator"])
(DATA / "DEVICE_REGISTRY.json").write_text(json.dumps(list(devices.values()), indent=2, ensure_ascii=False), encoding="utf-8")
print("devices", len(devices))

# aliases
copies = [
    (DOC / "02_ENGINEERING_SCHEMATICS/PDF/E01_COMPLETE_SYSTEM_ELECTRICAL_SCHEMATIC.pdf", DOC / "02_ENGINEERING_SCHEMATICS/PDF/MASTER_SYSTEM_SCHEMATIC.pdf"),
    (DOC / "02_ENGINEERING_SCHEMATICS/SVG/E01_COMPLETE_SYSTEM_ELECTRICAL_SCHEMATIC.svg", DOC / "02_ENGINEERING_SCHEMATICS/SVG/MASTER_SYSTEM_SCHEMATIC.svg"),
    (DOC / "02_ENGINEERING_SCHEMATICS/PNG/E01_COMPLETE_SYSTEM_ELECTRICAL_SCHEMATIC.png", DOC / "02_ENGINEERING_SCHEMATICS/PNG/MASTER_SYSTEM_SCHEMATIC.png"),
    (DOC / "02_ENGINEERING_SCHEMATICS/PDF/E03_PSU_BOARD_SCHEMATIC.pdf", DOC / "02_ENGINEERING_SCHEMATICS/PDF/PSU_BOARD_SCHEMATIC.pdf"),
    (DOC / "02_ENGINEERING_SCHEMATICS/PDF/E04_CARRIER_BOARD_SCHEMATIC.pdf", DOC / "02_ENGINEERING_SCHEMATICS/PDF/CARRIER_BOARD_SCHEMATIC.pdf"),
    (DOC / "03_WIRING_DIAGRAMS/PDF/E02_FULL_SYSTEM_POINT_TO_POINT_WIRING_DIAGRAM.pdf", DOC / "03_WIRING_DIAGRAMS/PDF/MASTER_WIRING_DIAGRAM.pdf"),
    (DOC / "03_WIRING_DIAGRAMS/SVG/E02_FULL_SYSTEM_POINT_TO_POINT_WIRING_DIAGRAM.svg", DOC / "03_WIRING_DIAGRAMS/SVG/MASTER_WIRING_DIAGRAM.svg"),
    (DOC / "03_WIRING_DIAGRAMS/PNG/E02_FULL_SYSTEM_POINT_TO_POINT_WIRING_DIAGRAM.png", DOC / "03_WIRING_DIAGRAMS/PNG/MASTER_WIRING_DIAGRAM.png"),
    (DOC / "03_WIRING_DIAGRAMS/PDF/E13_INTER_BOARD_CONNECTION_DIAGRAM.pdf", DOC / "03_WIRING_DIAGRAMS/PDF/INTER_BOARD_WIRING.pdf"),
    (DOC / "03_WIRING_DIAGRAMS/PDF/E17_PHYSICAL_WIRING_OVERVIEW.pdf", DOC / "03_WIRING_DIAGRAMS/PDF/PHYSICAL_CONNECTION_OVERVIEW.pdf"),
    (DOC / "04_CONNECTOR_PINOUTS/PDF/E14_COMPLETE_CONNECTOR_PINOUT_BOOK.pdf", DOC / "04_CONNECTOR_PINOUTS/PDF/COMPLETE_PINOUT_BOOK.pdf"),
    (DOC / "06_SYSTEM_DATA/CONNECTOR_REGISTRY.json", DOC / "04_CONNECTOR_PINOUTS/CONNECTOR_REGISTRY.csv"),
]
for src, dst in copies:
    if src.suffix == ".json":
        # write a small CSV view of the connector registry
        import csv
        rows = json.loads(src.read_text(encoding="utf-8"))
        with open(dst, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["connector_id", "easyeda_designator", "board", "category", "device", "pin_count", "page", "status", "note"])
            w.writeheader(); w.writerows([{k: r.get(k, "") for k in w.fieldnames} for r in rows])
    else:
        shutil.copy2(src, dst)
print("aliases written")
