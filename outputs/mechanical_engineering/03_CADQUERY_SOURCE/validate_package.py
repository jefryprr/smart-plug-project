"""Validate the mechanical output package and emit machine-readable results."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

import pymupdf
import trimesh

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanical_data as md  # noqa: E402

OUT = ROOT / "outputs" / "mechanical_engineering"
DRAW = OUT / "05_TECHNICAL_DRAWINGS"
PDF = OUT / "07_PDF_GUIDE" / "SMART_PLUG_MECHANICAL_ASSEMBLY_AND_PLACEMENT_GUIDE.pdf"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_pdf():
    doc = pymupdf.open(PDF)
    pages = []
    blank = []
    images = 0
    for i, page in enumerate(doc, 1):
        text = page.get_text().strip()
        dr = len(page.get_drawings())
        imgs = len(page.get_images(full=True))
        images += imgs
        pages.append({"page": i, "width": round(page.rect.width, 2),
                      "height": round(page.rect.height, 2),
                      "text_chars": len(text), "drawings": dr, "images": imgs})
        if len(text) < 300 and dr < 100:
            blank.append(i)
    a3 = [p for p in pages if p["width"] > 1000]
    a4 = [p for p in pages if p["width"] <= 1000]
    # text blocks outside page bounds
    clipped = []
    for i, page in enumerate(doc, 1):
        for b in page.get_text("blocks"):
            x0, y0, x1, y1 = b[:4]
            if x0 < -1 or y0 < -1 or x1 > page.rect.width + 1 or y1 > page.rect.height + 1:
                clipped.append({"page": i, "bbox": [round(v, 1) for v in (x0, y0, x1, y1)],
                                "text": str(b[4])[:80]})
    return {"pages": doc.page_count, "a3_pages": len(a3), "a4_pages": len(a4),
            "blank_pages": blank, "raster_images": images,
            "clipped_blocks": clipped[:20], "page_info": pages}


def check_drawings():
    expected = ["GA-001_GENERAL_ASSEMBLY", "TV-002_TOP_VIEW", "BV-003_BOTTOM_VIEW",
                "FV-004_FRONT_VIEW", "RS-005_REAR_VIEW", "LS-006_LEFT_SIDE",
                "RS-007_RIGHT_SIDE", "SA-008_SECTION_AA", "SB-009_SECTION_BB",
                "EX-010_EXPLODED", "PM-011_PCB_MOUNTING", "OD-012_OLED_DEFERRED",
                "CE-013_CABLE_ENTRY", "FL-014_FASTENERS", "CM-015_CLEARANCE",
                "CS-016_COORDINATE_MASTER"]
    rows = []
    for name in expected:
        p_pdf = DRAW / f"{name}.pdf"
        p_svg = DRAW / f"{name}.svg"
        p_png = DRAW / f"{name}.png"
        ok = p_pdf.exists() and p_svg.exists() and p_png.exists()
        pages = None
        size = None
        if p_pdf.exists():
            d = pymupdf.open(p_pdf)
            pages = d.page_count
            size = [round(d[0].rect.width, 2), round(d[0].rect.height, 2)]
        rows.append({"name": name, "files_ok": ok, "pdf_pages": pages,
                     "page_size_pt": size, "pdf_bytes": p_pdf.stat().st_size if p_pdf.exists() else 0,
                     "svg_bytes": p_svg.stat().st_size if p_svg.exists() else 0,
                     "png_bytes": p_png.stat().st_size if p_png.exists() else 0})
    return rows


def check_tables():
    def count_csv(p):
        with open(p, encoding="utf-8") as f:
            return len(list(csv.DictReader(f)))
    table = OUT / "06_COORDINATE_TABLES"
    return {
        "components_expected": len(md.COMPONENTS),
        "components_csv": count_csv(table / "component_placement.csv"),
        "holes_expected": len(md.HOLES),
        "holes_csv": count_csv(table / "mounting_holes.csv"),
        "fasteners_expected": len(md.FASTENERS),
        "fasteners_csv": count_csv(table / "fastener_schedule.csv"),
        "dimensions_expected": len(md.DIMENSION_SOURCES),
        "dimensions_csv": count_csv(table / "dimension_sources.csv"),
    }


def check_stl():
    rows = []
    for p in sorted((OUT / "09_3D_PRINTING").glob("*.stl")):
        try:
            m = trimesh.load(p, force="mesh")
            rows.append({"file": p.name, "watertight": bool(m.is_watertight),
                         "vertices": len(m.vertices), "faces": len(m.faces),
                         "volume_mm3": round(float(m.volume), 2)})
        except Exception as e:
            rows.append({"file": p.name, "error": str(e)})
    return rows


def main():
    pdf = check_pdf()
    drawings = check_drawings()
    tables = check_tables()
    stl = check_stl()
    source = {
        "parameters.yaml": sha(ROOT / "hardware/mechanical/parameters.yaml"),
        "components.py": sha(ROOT / "hardware/mechanical/source/components.py"),
        "enclosure.py": sha(ROOT / "hardware/mechanical/source/enclosure.py"),
        "bom_master.csv": sha(ROOT / "bom/BOM_MASTER.csv"),
        "main_pdf": sha(PDF),
    }
    failures = []
    if pdf["blank_pages"]:
        failures.append(f"blank pages: {pdf['blank_pages']}")
    if pdf["clipped_blocks"]:
        failures.append(f"clipped text blocks: {len(pdf['clipped_blocks'])}")
    if any(not d["files_ok"] or d["pdf_pages"] != 1 for d in drawings):
        failures.append("drawing file/page mismatch")
    if tables["components_expected"] != tables["components_csv"]:
        failures.append("component CSV count mismatch")
    if tables["holes_expected"] != tables["holes_csv"]:
        failures.append("hole CSV count mismatch")
    if any(not r.get("watertight", False) for r in stl):
        failures.append("STL not watertight")
    result = {
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "pdf": pdf,
        "drawings": drawings,
        "tables": tables,
        "stl": stl,
        "source_hashes": source,
        "limitations": [
            "Digital checks only; no physical fit or mains safety validation.",
            "Many module dimensions are ESTIMATED (socket, relay, PZEM, BLX-A, gland).",
            "AABB clearance is not electrical clearance/creepage.",
            "STL/STEP are in CadQuery centred coordinates; global transform X=x+110, Y=y+60.",
        ],
    }
    out = OUT / "10_VALIDATION_REPORTS" / "validation_results.json"
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"status": result["status"], "failures": failures,
                      "pdf_pages": pdf["pages"], "a3": pdf["a3_pages"], "a4": pdf["a4_pages"],
                      "blank": pdf["blank_pages"], "clipped": len(pdf["clipped_blocks"]),
                      "drawings": len(drawings), "stl": len(stl)}, indent=2))
    return result


if __name__ == "__main__":
    main()
