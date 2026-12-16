"""Final package inventory and consistency check."""
import hashlib
import json
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
checks = {}

# drawings
drawing_dirs = [DOC / "02_ENGINEERING_SCHEMATICS", DOC / "03_WIRING_DIAGRAMS", DOC / "04_CONNECTOR_PINOUTS"]
pdfs = []
for d in drawing_dirs:
    pdfs.extend(sorted((d / "PDF").glob("E*.pdf")))
expected = [f"E{i:02d}" for i in range(1, 25)]
found = {p.stem.split("_")[0] for p in pdfs}
checks["drawings"] = {
    "expected": 24, "pdf_found": len([p for p in pdfs if p.stem.split('_')[0] in expected]),
    "missing": sorted(set(expected) - found),
    "svg_found": sum(1 for d in drawing_dirs for p in (d / "SVG").glob("E*.svg")),
    "png_found": sum(1 for d in drawing_dirs for p in (d / "PNG").glob("E*.png")),
}

# master book
book = pymupdf.open(DOC / "MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf")
checks["master_book"] = {"pages": len(book), "toc": len(book.get_toc())}

# native project
proj = DOC / "01_EASYEDA_NATIVE_PROJECT" / "SMARTPLUG-V2-SYSTEM-EE-R5.eprj3"
sch = proj / "sch" / "Schematic1"
checks["native_project"] = {
    "folder_exists": proj.exists(),
    "esch2_pages": len(list(sch.glob("*.esch2"))) if sch.exists() else 0,
    "index_exists": (proj / "SMARTPLUG-V2-SYSTEM-EE-R5.eprj3").exists(),
    "netlist": (DOC / "06_SYSTEM_DATA" / "easyeda_netlist_reopened.json").exists(),
    "netlist_components": len(json.loads((DOC / "06_SYSTEM_DATA" / "easyeda_netlist_reopened.json").read_text(encoding="utf-8")).get("components", {})),
}

# source hashes
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
checks["source_integrity"] = {
    "carrier": sha(ROOT / "hardware/kicad/smartplug.kicad_pcb"),
    "psu": sha(ROOT / "hardware/kicad/psu_rev_d.kicad_pcb"),
    "carrier_ok": sha(ROOT / "hardware/kicad/smartplug.kicad_pcb").lower().startswith("baeef30f"),
    "psu_ok": sha(ROOT / "hardware/kicad/psu_rev_d.kicad_pcb").lower().startswith("b02657fe"),
}

# inventory
all_files = [p for p in DOC.rglob("*") if p.is_file()]
checks["inventory"] = {
    "files": len(all_files),
    "bytes": sum(p.stat().st_size for p in all_files),
    "pdfs": sum(1 for p in all_files if p.suffix.lower() == ".pdf"),
    "html": sum(1 for p in all_files if p.suffix.lower() in (".html", ".htm")),
    "svg": sum(1 for p in all_files if p.suffix.lower() == ".svg"),
    "png": sum(1 for p in all_files if p.suffix.lower() == ".png"),
    "csv": sum(1 for p in all_files if p.suffix.lower() == ".csv"),
    "json": sum(1 for p in all_files if p.suffix.lower() == ".json"),
}

# drawing validation
dv = json.loads((DOC / "09_VALIDATION" / "DRAWING_VALIDATION.json").read_text(encoding="utf-8"))
checks["drawing_validation"] = {"all_pdf_ok": dv["all_pdf_ok"], "all_svg_ok": dv["all_svg_ok"], "missing": dv["missing"]}

print(json.dumps(checks, indent=2))
(DOC / "09_VALIDATION" / "FINAL_INVENTORY.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
