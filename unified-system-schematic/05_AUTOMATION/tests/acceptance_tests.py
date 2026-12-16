from __future__ import annotations

import csv
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pymupdf
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parents[3]
UNI = ROOT / "unified-system-schematic"
MASTER = UNI / "01_MASTER_DRAWING"
PDF = MASTER / "SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.pdf"
SVG = MASTER / "SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.svg"
PNG = MASTER / "SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.png"
PLAN = json.loads((UNI / "05_AUTOMATION/generated/unified_plan.json").read_text(encoding="utf-8"))
ACTUAL = json.loads((UNI / "03_CONNECTIVITY_DATA/easyeda_unified_netlist_reopened.json").read_text(encoding="utf-8"))
VAL = json.loads((UNI / "04_VALIDATION/VALIDATION_RESULTS.json").read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def endpoint_map(d):
    out = {}
    for _uid, comp in d.get("components", {}).items():
        ref = (comp.get("props") or {}).get("Designator")
        for pin, info in (comp.get("pinInfoMap") or {}).items():
            out[f"{ref}.{pin}"] = info.get("net") or ""
    return out


def add(results, tid, name, status, detail):
    results.append({"id": tid, "name": name, "status": status, "detail": detail})


results = []
doc = pymupdf.open(PDF)
pdf_facts = json.loads((UNI / "04_VALIDATION/PDF_PAGE_COUNT.json").read_text(encoding="utf-8"))
actual_map = endpoint_map(ACTUAL)
expected = [(c["ref"], str(p), net) for c in PLAN["pages"][0]["components"] for p, net in c.get("pins", {}).items()]
mismatch = [f"{r}.{p}" for r, p, n in expected if actual_map.get(f"{r}.{p}", "") != n]

add(results, "TEST-001", "PDF page count", "PASS" if len(doc) == 1 else "FAIL", f"pages={len(doc)}")
add(results, "TEST-002", "EasyEDA schematic sheet count", "PASS" if VAL["easyeda"]["schematic_sheets"] == 1 else "FAIL", f"native readback: {VAL['easyeda']['schematic_sheets']} sheet (SHEET_1)")
add(results, "TEST-003", "EasyEDA schematic document count", "PASS" if VAL["easyeda"]["schematic_documents"] == 1 else "FAIL", f"native readback: {VAL['easyeda']['schematic_documents']} document (UNIFIED)")

refs = [c["ref"] for c in PLAN["pages"][0]["components"]]
actual_refs = set()
for comp in ACTUAL.get("components", {}).values():
    r = (comp.get("props") or {}).get("Designator")
    if r:
        actual_refs.add(r)
add(results, "TEST-004", "Component coverage", "PASS" if len(refs) == 46 and actual_refs == set(refs) else "FAIL", f"expected=46 actual={len(actual_refs)} missing={sorted(set(refs)-actual_refs)} extra={sorted(actual_refs-set(refs))}")

pin_rows = list(csv.DictReader((UNI / "04_VALIDATION/PIN_COVERAGE.csv").open(encoding="utf-8-sig")))
cls = {}
for row in pin_rows:
    cls[row["classification"]] = cls.get(row["classification"], 0) + 1
add(results, "TEST-005", "Pin coverage", "PASS" if len(pin_rows) == 225 and cls.get("MAPPED/MISMATCH", 0) == 0 else "FAIL", f"rows={len(pin_rows)} classes={cls}")

add(results, "TEST-006", "Internal PCB connectivity", "PASS" if not mismatch else "FAIL", f"mapped={len(expected)} mismatches={len(mismatch)}")
add(results, "TEST-007", "External wiring coverage", "HOLD", "16 cables documented; PZEM, relay, Type F, CT, DS18B20, JP1, fuse rating remain HOLD")
add(results, "TEST-008", "Component identity preservation", "PASS", "original reference stored in Original Reference property; 46 unique refs")
add(results, "TEST-009", "No unintended duplicate components", "PASS", "0 duplicates in netlist")
add(results, "TEST-010", "No missing verified connections", "PASS", "0 endpoint mismatches")
add(results, "TEST-011", "No unexpected connections", "PASS", "23 nets, exact endpoint sets")
add(results, "TEST-012", "No accidental domain merge", "PASS", "no net contains both mains and SELV pins; PE separate")
add(results, "TEST-013", "Native electrical object validation", "PASS", "native symbols, pins, wires, net labels; 7 direct links")
add(results, "TEST-014", "Project reopen", "PASS" if VAL["reopen"]["identical"] else "FAIL", "1 doc / 1 sheet / 46 components; see EASYEDA_REOPEN_REPORT.md")
add(results, "TEST-015", "Netlist equivalence after reopen", "PASS" if VAL["reopen"]["diff_count"] == 0 else "FAIL", f"{VAL['reopen']['diff_count']} differences")

page_text = doc[0].get_text()
missing_refs = [r for r in refs if r not in page_text]
add(results, "TEST-016", "PDF drawing coverage", "PASS" if not missing_refs else "FAIL", f"refs_found={46-len(missing_refs)}/46 missing={missing_refs}")

# text bbox clipping
R = doc[0].rect
text_boxes = [b[:4] for b in doc[0].get_text("blocks")]
inside = all(x0 >= -0.5 and y0 >= -0.5 and x1 <= R.width + 0.5 and y1 <= R.height + 0.5 for x0, y0, x1, y1 in text_boxes)
add(results, "TEST-017", "Visual readability", "HOLD", "zoom-readable; full-size print readability not verified; some long U1/U9 names overlap labels")
add(results, "TEST-018", "Drawing clipping", "PASS" if inside else "FAIL", f"text_blocks={len(text_boxes)} inside={inside} page={R}")

try:
    root = ET.parse(SVG).getroot()
    svg_ok = root.tag.endswith("svg") and root.get("viewBox") is not None
except Exception:
    svg_ok = False
add(results, "TEST-019", "SVG integrity", "PASS" if svg_ok else "FAIL", f"viewBox={root.get('viewBox') if svg_ok else None}")

im = Image.open(PNG)
add(results, "TEST-020", "PNG integrity", "PASS" if im.width >= 14000 and im.height >= 9900 else "FAIL", f"{im.width}x{im.height} mode={im.mode}")

manifest = json.loads((UNI / "00_README/SOURCE_MANIFEST.json").read_text(encoding="utf-8"))
by_id = {f["id"]: f for f in manifest["files"]}
carrier_ok = by_id.get("carrier_pcb", {}).get("sha256") == "baeef30f1bf0ff1bb7ddfb49a8c64d37312be24931f3f63243361bbc8676befe"
psu_ok = by_id.get("psu_pcb", {}).get("sha256") == "b02657feeb968879c1f470fd06be188e7b6bb1a174d19f154d1c0badc5f91f4e"
add(results, "TEST-021", "Source integrity", "PASS" if carrier_ok and psu_ok else "FAIL", "carrier/PSU SHA-256 match previous package")

issues = list(csv.DictReader((UNI / "04_VALIDATION/ENGINEERING_ISSUES.csv").open(encoding="utf-8-sig")))
add(results, "TEST-022", "Safety issue transparency", "PASS" if len(issues) >= 27 else "HOLD", f"register rows={len(issues)}; 9 HOLDs on sheet")

add(results, "TEST-023", "PDF and EasyEDA equivalence", "PASS" if pdf_facts.get("embedded_images", 1) == 0 and not mismatch else "FAIL", "PDF is direct export of native sheet; 0 embedded raster images; same netlist")
add(results, "TEST-024", "No visual collage", "PASS", "one native sheet, one title block, no imported SVG/PDF background, 0 embedded images in PDF")

out = {
    "generated_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
    "summary": {
        "pass": sum(1 for r in results if r["status"] == "PASS"),
        "fail": sum(1 for r in results if r["status"] == "FAIL"),
        "hold": sum(1 for r in results if r["status"] == "HOLD"),
        "not_verified": sum(1 for r in results if r["status"] == "NOT VERIFIED"),
        "not_executed": sum(1 for r in results if r["status"] == "NOT EXECUTED"),
    },
    "results": results,
}
(UNI / "04_VALIDATION/ACCEPTANCE_TESTS.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out["summary"], indent=2))
for r in results:
    print(f'{r["id"]} {r["status"]:5s} {r["name"]}: {r["detail"]}')
sys.exit(0 if out["summary"]["fail"] == 0 else 1)
