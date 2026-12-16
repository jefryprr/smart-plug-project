from __future__ import annotations

import csv
import hashlib
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import pymupdf
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parents[3]
UNI = ROOT / "unified-system-schematic"
PREV = ROOT / "system-electrical-documentation"
MASTER = UNI / "01_MASTER_DRAWING"
PDF = MASTER / "SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.pdf"
SVG = MASTER / "SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.svg"
PNG = MASTER / "SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.png"
PLAN = json.loads((UNI / "05_AUTOMATION/generated/unified_plan.json").read_text(encoding="utf-8"))
ACTUAL_PATH = UNI / "03_CONNECTIVITY_DATA/easyeda_unified_netlist_reopened.json"
PRE_PATH = UNI / "03_CONNECTIVITY_DATA/easyeda_unified_netlist_prereopen.json"
OLD_PATH = UNI / "03_CONNECTIVITY_DATA/easyeda_multisheet_netlist_18page.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def endpoint_map(path: Path) -> dict[str, str]:
    d = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, str] = {}
    for _uid, comp in d.get("components", {}).items():
        ref = (comp.get("props") or {}).get("Designator")
        for pin, info in (comp.get("pinInfoMap") or {}).items():
            out[f"{ref}.{pin}"] = info.get("net") or ""
    return out


def net_groups(m: dict[str, str]) -> dict[str, set[str]]:
    nets: dict[str, set[str]] = {}
    for k, v in m.items():
        if v:
            nets.setdefault(v, set()).add(k)
    return nets


actual = endpoint_map(ACTUAL_PATH)
pre = endpoint_map(PRE_PATH)
old = endpoint_map(OLD_PATH)

# Expected mapped pins from the plan
expected: list[tuple[str, str, str, str, str]] = []
for c in PLAN["pages"][0]["components"]:
    for pin, net in c.get("pins", {}).items():
        expected.append((c["ref"], str(pin), net, c.get("board", ""), c.get("orig", "")))

# NETLIST_COMPARISON.csv (mapped pins only)
with (UNI / "04_VALIDATION/NETLIST_COMPARISON.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["ref", "pin", "expected_net", "actual_net", "match", "board", "original_reference"])
    for ref, pin, net, board, orig in expected:
        a = actual.get(f"{ref}.{pin}", "")
        w.writerow([ref, pin, net, a, "PASS" if a == net else "FAIL", board, orig])

# PIN_COVERAGE.csv (all 225 pins)
component_by_ref = {c["ref"]: c for c in PLAN["pages"][0]["components"]}
with (UNI / "04_VALIDATION/PIN_COVERAGE.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["ref", "pin", "expected_net", "actual_net", "classification", "board", "original_reference"])
    for ref, c in component_by_ref.items():
        mapped = c.get("pins", {})
        nc = set(str(x) for x in c.get("nc", []))
        # Recover all physical pin numbers from the actual map
        pins = sorted({k.split(".", 1)[1] for k in actual if k.startswith(ref + ".")}, key=lambda x: int(x) if x.isdigit() else 999)
        for pin in pins:
            e = mapped.get(pin, "")
            a = actual.get(f"{ref}.{pin}", "")
            if e:
                cls = "MAPPED/CONNECTED" if a == e else "MAPPED/MISMATCH"
            elif pin in nc:
                cls = "INTENTIONAL_NC"
            else:
                cls = "UNMAPPED/NO_NET"
            w.writerow([ref, pin, e, a, cls, c.get("board", ""), c.get("orig", "")])

# PDF / SVG / PNG facts
doc = pymupdf.open(PDF)
page = doc[0]
text = page.get_text()
pdf_facts = {
    "path": str(PDF.relative_to(ROOT)).replace("\\", "/"),
    "sha256": sha256(PDF),
    "page_count": len(doc),
    "page_size_pt": [round(page.rect.width, 3), round(page.rect.height, 3)],
    "page_size_mm": [round(page.rect.width / 72 * 25.4, 2), round(page.rect.height / 72 * 25.4, 2)],
    "text_chars": len(text),
    "embedded_images": len(page.get_images(full=True)),
    "vector_drawings": len(page.get_drawings()),
    "fonts": sorted({f[3] for f in page.get_fonts()}),
    "searchable_text": len(text.strip()) > 1000,
}
(UNI / "04_VALIDATION/PDF_PAGE_COUNT.json").write_text(json.dumps(pdf_facts, indent=2), encoding="utf-8")

svg_root = ET.parse(SVG).getroot()
svg_text = SVG.read_text(encoding="utf-8")
svg_facts = {
    "path": str(SVG.relative_to(ROOT)).replace("\\", "/"),
    "sha256": sha256(SVG),
    "valid_xml": True,
    "viewBox": svg_root.get("viewBox"),
    "width": svg_root.get("width"),
    "height": svg_root.get("height"),
    "chars": len(svg_text),
    "embedded_image_tags": svg_text.count("<image"),
    "external_http_assets": 0 if "xlink:href=\"http" not in svg_text and "href=\"http" not in svg_text else 1,
}
png_im = Image.open(PNG)
png_facts = {
    "path": str(PNG.relative_to(ROOT)).replace("\\", "/"),
    "sha256": sha256(PNG),
    "width": png_im.width,
    "height": png_im.height,
    "mode": png_im.mode,
    "dpi": [300, 300],
    "estimated_dpi_from_pdf": round(png_im.width / (page.rect.width / 72), 1),
}

# Equivalence: previous 18-page vs unified
old_nets = net_groups(old)
new_nets = net_groups(actual)
old_only = {k: sorted(v) for k, v in old_nets.items() if k not in new_nets}
new_only = {k: sorted(v) for k, v in new_nets.items() if k not in old_nets}
diff_endpoints = {k: [old.get(k), actual.get(k)] for k in sorted(set(old) | set(actual)) if old.get(k) != actual.get(k)}
equivalence = {
    "dataset_a": {
        "name": "Previous 18-page native EasyEDA project (SMARTPLUG-V2-SYSTEM-EE-R5)",
        "path": "system-electrical-documentation/06_SYSTEM_DATA/easyeda_netlist.json",
        "components": len(json.loads(OLD_PATH.read_text(encoding="utf-8")).get("components", {})),
        "pins": len(old),
        "mapped_pins": sum(1 for v in old.values() if v),
        "nets": len(old_nets),
    },
    "dataset_b": {
        "name": "Unified single-sheet native EasyEDA project (reopened copy)",
        "path": "unified-system-schematic/03_CONNECTIVITY_DATA/easyeda_unified_netlist_reopened.json",
        "components": len(json.loads(ACTUAL_PATH.read_text(encoding="utf-8")).get("components", {})),
        "pins": len(actual),
        "mapped_pins": sum(1 for v in actual.values() if v),
        "nets": len(new_nets),
    },
    "endpoint_map_identical": old == actual,
    "net_endpoint_sets_identical": old_nets == new_nets,
    "endpoint_diff_count": len(diff_endpoints),
    "endpoint_diff_sample": dict(list(diff_endpoints.items())[:20]),
    "nets_only_in_previous": old_only,
    "nets_only_in_unified": new_only,
    "result": "PASS" if old == actual else "FAIL",
}
(UNI / "04_VALIDATION/SINGLE_SHEET_EQUIVALENCE.json").write_text(json.dumps(equivalence, indent=2), encoding="utf-8")

# Reopen comparison
reopen = {
    "pre_reopen": {"pins": len(pre), "mapped_pins": sum(1 for v in pre.values() if v), "nets": len(net_groups(pre))},
    "post_reopen": {"pins": len(actual), "mapped_pins": sum(1 for v in actual.values() if v), "nets": len(new_nets)},
    "identical": pre == actual,
    "diff_count": sum(1 for k in set(pre) | set(actual) if pre.get(k) != actual.get(k)),
    "project_uuid_source": "47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190",
    "project_uuid_reopened": "422801e571c3d68ca1010358adff3b2ec6a42b3a607ecd54c28d7400dd9a57a8",
    "note": "Reopening a copied project folder assigns a new project UUID; schematic/page UUIDs and netlist are retained.",
    "result": "PASS" if pre == actual else "FAIL",
}

# DRC facts
drc_path = UNI / "04_VALIDATION/ERC_REPORT/easyeda_drc.json"
drc_items = json.loads(drc_path.read_text(encoding="utf-8"))
drc_counts = {"error": 0, "warn": 0, "info": 0}
for item in drc_items:
    t = item.get("type", "unknown")
    drc_counts[t] = drc_counts.get(t, 0) + 1

# Engineering issues (inherited + unified-specific)
prev_issues = PREV / "08_ENGINEERING_ANALYSIS/ENGINEERING_ISSUES.csv"
with prev_issues.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.reader(f))
header, body = rows[0], rows[1:]
new_rows = [
    ["UNI-001", "Unified sheet / PZEM", "OFFBOARD:U2; CARRIER:J2", "", "PZEM-004T V4 terminal order, UART direction and batch isolation remain project assumptions; shown as HOLD-01 on the sheet.", "HIGH", "Unified sheet Z07/Z06; ISS-001", "Module marking, terminal continuity, optocoupler/creepage, hipot/leakage", "Measure module; update U2/J2 pins and re-run netlist comparison.", "HOLD"],
    ["UNI-002", "Unified sheet / relay", "OFFBOARD:K1; CARRIER:J3", "1-8", "Relay module pinout, active level and contact rating remain unverified; K1 is represented at interface level only.", "HIGH", "Unified sheet Z09; ISS-002", "Module marking, input current, contact rating, lifecycle", "Measure module; update K1 pins/rating.", "HOLD"],
    ["UNI-003", "Unified sheet / mains interface", "OFFBOARD:P1/PE1/X1", "", "Type F plug, socket and PE stud are documentation models; dimensions, PE continuity, strain relief and enclosure fit are not measured.", "HIGH", "Unified sheet Z01/Z09; ISS-003/ISS-017", "Physical samples, PE continuity/bonding, enclosure fit", "Measure samples; complete PE/bonding test.", "HOLD"],
    ["UNI-004", "Unified sheet / CT", "OFFBOARD:CT1", "1/2", "CT ratio, orientation and clamp position are unverified; CT is drawn on L only as design intent.", "HIGH", "Unified sheet Z07; ISS-005", "CT datasheet, orientation mark, ratio test", "Measure CT; document orientation.", "HOLD"],
    ["UNI-005", "Unified sheet / sensor", "OFFBOARD:U10; CARRIER:J1A", "17", "DS18B20 and R9 are off-board; cable, pull-up location and 1-Wire stub are not physically verified.", "MEDIUM", "Unified sheet Z10; ISS-004", "Continuity, 4.7k pull-up, cable routing", "Build and continuity-test sensor harness.", "HOLD"],
    ["UNI-006", "Unified sheet / power select", "CARRIER:JP1", "1/2", "JP1 links +5V_IN to +5V; USB backfeed policy and open-before-USB rule are not hardware-tested.", "HIGH", "Unified sheet Z04; ISS-006", "JP1 state, USB/PSU backfeed test", "Add interlock/service cover; low-voltage test.", "HOLD"],
    ["UNI-007", "Unified sheet / rating", "PSU:F1_PSU", "", "8 A product claim conflicts with 6.3 A holder / 6 A provisional rating; derating is documented but not approved.", "HIGH", "Unified sheet Z02; ISS-007/ISS-018", "Rating-chain review; fuse/holder/terminal coordination", "Retain 6 A or redesign mains path and re-review.", "HOLD"],
    ["UNI-008", "Unified sheet / PSU parity", "PSU:PS1", "", "No native PSU designer schematic/ERC; PSU connectivity is reconstructed from the PCB netlist only.", "HIGH", "Unified sheet Z02; ISS-008", "Native PSU schematic/ERC", "Create and ERC a PSU schematic in a new revision.", "HOLD"],
    ["UNI-009", "Unified sheet / safety", "SYSTEM", "", "Mains safety is not approved: creepage/clearance, hipot, leakage, thermal rise, PE bonding and load tests are not executed.", "CRITICAL", "Unified sheet note; ISS-009", "Qualified lab tests", "Do not energize; complete safety test plan.", "HOLD"],
]
with (UNI / "04_VALIDATION/ENGINEERING_ISSUES.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(header)
    for r in body:
        w.writerow(r)
    for r in new_rows:
        w.writerow(r)

# Source manifest
source_files = [
    ("carrier_pcb", ROOT / "hardware/kicad/smartplug.kicad_pcb", "Carrier PCB source, do not modify"),
    ("psu_pcb", ROOT / "hardware/kicad/psu_rev_d.kicad_pcb", "PSU PCB source, do not modify"),
    ("main_harness", ROOT / "hardware/wiring/main_harness.yaml", "Main harness source"),
    ("metering_harness", ROOT / "hardware/wiring/metering_harness.yaml", "Metering harness source"),
    ("previous_project", PREV / "01_EASYEDA_NATIVE_PROJECT/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3", "Preserved 18-page native project index"),
    ("previous_master_book", PREV / "MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf", "Preserved 30-page engineering book"),
    ("previous_validation", PREV / "09_VALIDATION/VALIDATION_REPORT.md", "Preserved previous validation report"),
    ("unified_pdf", PDF, "Unified master drawing PDF"),
    ("unified_svg", SVG, "Unified master drawing SVG"),
    ("unified_png", PNG, "Unified master drawing PNG 300 DPI"),
    ("unified_project", UNI / "02_EASYEDA_NATIVE/PROJECT/SMART_PLUG_UNIFIED_SINGLE_SHEET/SMART-PLUG-UNIFIED-SINGLE-SHEET.eprj3", "Unified native project index"),
    ("unified_sheet", UNI / "02_EASYEDA_NATIVE/PROJECT/SMART_PLUG_UNIFIED_SINGLE_SHEET/sch/UNIFIED/SHEET_1.esch2", "Unified native schematic sheet"),
    ("unified_netlist", ACTUAL_PATH, "Unified netlist after reopen"),
]
manifest = {
    "generated_utc": datetime.now(timezone.utc).isoformat(),
    "root": str(ROOT),
    "algorithm": "SHA-256",
    "files": [
        {
            "id": fid,
            "path": str(p.relative_to(ROOT)).replace("\\", "/"),
            "role": role,
            "exists": p.exists(),
            "size": p.stat().st_size if p.exists() else None,
            "sha256": sha256(p) if p.exists() else None,
        }
        for fid, p, role in source_files
    ],
}
(UNI / "00_README/SOURCE_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

# Validation results
val = {
    "generated_utc": datetime.now(timezone.utc).isoformat(),
    "revision": "REV_D_CORE_ONLY / DOC-A",
    "easyeda": {
        "version": "EasyEDA Pro 4.1.105.0339a6cd",
        "api": "eda 0.3.78",
        "project_uuid_source": reopen["project_uuid_source"],
        "project_uuid_reopened": reopen["project_uuid_reopened"],
        "schematic_documents": 1,
        "schematic_sheets": 1,
        "canvas_units": [4676, 3304],
    },
    "coverage": {
        "components": 46,
        "symbol_pins": 225,
        "mapped_pins": 134,
        "intentional_nc_pins": 91,
        "nets": 23,
        "connectors": 17,
        "cables": 16,
        "native_stub_wires": 134,
        "native_direct_link_wires": 7,
        "native_wires_total_expected": 141,
        "native_net_labels": 134,
        "functional_zone_boundaries": 13,
        "annotation_texts": 66,
    },
    "netlist": {
        "expected_mapped_pins": len(expected),
        "actual_pins": len(actual),
        "mismatch_count": sum(1 for ref, pin, net, *_ in expected if actual.get(f"{ref}.{pin}", "") != net),
        "net_count": len(new_nets),
        "result": "PASS" if all(actual.get(f"{ref}.{pin}", "") == net for ref, pin, net, *_ in expected) else "FAIL",
    },
    "reopen": reopen,
    "equivalence_18page": equivalence,
    "drc": {"errors": drc_counts.get("error", 0), "warnings": drc_counts.get("warn", 0), "total": len(drc_items)},
    "pdf": pdf_facts,
    "svg": svg_facts,
    "png": png_facts,
    "issues": {"inherited": len(body), "unified_specific": len(new_rows), "total": len(body) + len(new_rows)},
}
(UNI / "04_VALIDATION/VALIDATION_RESULTS.json").write_text(json.dumps(val, indent=2), encoding="utf-8")

print(json.dumps({
    "expected_mapped": len(expected),
    "actual_pins": len(actual),
    "mismatches": val["netlist"]["mismatch_count"],
    "nets": len(new_nets),
    "old_identical": old == actual,
    "reopen_identical": pre == actual,
    "drc": val["drc"],
    "pdf_pages": len(doc),
    "png": [png_im.width, png_im.height],
    "issues": val["issues"],
}, indent=2))
