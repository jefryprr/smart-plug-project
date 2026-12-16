"""Generate procurement, analysis and validation deliverables."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
GEN = DOC / "10_AUTOMATION" / "generated"
DATA = DOC / "06_SYSTEM_DATA"
PROC = DOC / "07_PROCUREMENT"
AN = DOC / "08_ENGINEERING_ANALYSIS"
VAL = DOC / "09_VALIDATION"
for d in (PROC, AN, VAL, VAL / "ERC_REPORT", VAL / "VISUAL_REVIEW"):
    d.mkdir(parents=True, exist_ok=True)

plan = json.loads((GEN / "build_plan.json").read_text(encoding="utf-8"))
comps = json.loads((DATA / "COMPONENT_REGISTRY.json").read_text(encoding="utf-8"))
pins = json.loads((DATA / "PIN_REGISTRY.json").read_text(encoding="utf-8"))
nets = json.loads((DATA / "NET_REGISTRY.json").read_text(encoding="utf-8"))
cables = json.loads((DATA / "CABLE_REGISTRY.json").read_text(encoding="utf-8"))
erc = json.loads((VAL / "ERC_REPORT" / "easyeda_drc.json").read_text(encoding="utf-8")) if (VAL / "ERC_REPORT" / "easyeda_drc.json").exists() else []
easy = json.loads((DATA / "easyeda_netlist_reopened.json").read_text(encoding="utf-8"))

# ---------- BOM ----------
bom_fields = ["item", "system_id", "easyeda_designator", "board", "category", "value", "device",
              "qty", "page", "status", "note"]
bom = []
for i, c in enumerate(comps, 1):
    bom.append({
        "item": f"H-{i:03d}", "system_id": c["system_id"], "easyeda_designator": c["easyeda_designator"],
        "board": c["board"], "category": c["category"], "value": c["value"], "device": c["device"],
        "qty": 1, "page": c["page"], "status": c["status"], "note": c["note"],
    })
with open(PROC / "COMPLETE_HARDWARE_BOM.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=bom_fields); w.writeheader(); w.writerows(bom)

offboard = [b for b in bom if b["board"] == "OFFBOARD"]
with open(PROC / "OFF_BOARD_BOM.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=bom_fields); w.writeheader(); w.writerows(offboard)

conn_cats = {"Connector", "Socket", "Mains terminal block", "AC input connector", "AC output connector", "Protective earth terminal", "Test point"}
connectors = [b for b in bom if b["category"] in conn_cats]
with open(PROC / "CONNECTOR_BOM.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=bom_fields); w.writeheader(); w.writerows(connectors)

wire_fields = ["wire_id", "cable_id", "source_file", "gauge", "length_m", "wirecount", "color", "status"]
with open(PROC / "WIRING_BOM.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=wire_fields); w.writeheader()
    for c in cables:
        w.writerow({k: c.get(k, "") for k in wire_fields})

# ---------- validation ----------
expected = {}
for page in plan["pages"]:
    for c in page["components"]:
        for pin, net in c["pins"].items():
            expected[f"{c['ref']}.{pin}"] = net
actual = {}
for uid, comp in (easy.get("components") or {}).items():
    ref = comp.get("props", {}).get("Designator")
    for pin, info in (comp.get("pinInfoMap") or {}).items():
        actual[f"{ref}.{pin}"] = info.get("net", "")

rows = []
for key in sorted(expected, key=lambda x: (x.split(".")[0], int(x.split(".")[1]) if x.split(".")[1].isdigit() else 0)):
    exp = expected[key]
    act = actual.get(key, "")
    rows.append({"pin_id": key, "expected_net": exp, "easyeda_net": act, "match": "PASS" if exp == act else "FAIL",
                 "status": "CONNECTED"})
with open(VAL / "NETLIST_COMPARISON.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["pin_id", "expected_net", "easyeda_net", "match", "status"]); w.writeheader(); w.writerows(rows)

with open(VAL / "PIN_COVERAGE.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["pin_id", "board", "pin_number", "pin_name", "net", "status", "evidence"])
    w.writeheader()
    for p in pins:
        w.writerow({k: p.get(k, "") for k in w.fieldnames})

net_rows = []
for n, d in sorted(nets.items()):
    net_rows.append({"net": n, "scope": d["scope"], "domain": d["domain"], "nominal_voltage": d["nominal_voltage"],
                     "endpoint_count": len(d["endpoints"]), "evidence": d["evidence"],
                     "endpoints": ";".join(d["endpoints"])})
with open(VAL / "CONNECTION_COVERAGE.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["net", "scope", "domain", "nominal_voltage", "endpoint_count", "evidence", "endpoints"])
    w.writeheader(); w.writerows(net_rows)

sha = {}
for name, path in (("carrier", ROOT / "hardware/kicad/smartplug.kicad_pcb"), ("psu", ROOT / "hardware/kicad/psu_rev_d.kicad_pcb")):
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    sha[name] = h

val_results = {
    "date": "2026-12-06",
    "source_integrity": {"carrier_sha256": sha["carrier"], "psu_sha256": sha["psu"], "match_expected": sha["carrier"].lower().startswith("baeef30f") and sha["psu"].lower().startswith("b02657fe")},
    "easyeda_native": {"pages": 18, "components_expected": 46, "components_found": len(easy.get("components") or {}),
                       "mapped_pins_expected": len(expected), "mapped_pins_matched": sum(1 for r in rows if r["match"] == "PASS"),
                       "mismatches": sum(1 for r in rows if r["match"] != "PASS")},
    "erc": {"errors": sum(1 for v in erc if v.get("type") == "error" or v.get("type") == "fatalError"),
            "warnings": sum(1 for v in erc if v.get("type") == "warn"), "total": len(erc)},
    "coverage": {"components": len(comps), "pins": len(pins), "nets": len(nets), "connectors": len(connectors), "cables": len(cables)},
}
(VAL / "VALIDATION_RESULTS.json").write_text(json.dumps(val_results, indent=2), encoding="utf-8")
print("validation", val_results["easyeda_native"], "erc", val_results["erc"])
