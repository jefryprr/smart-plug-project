"""Validate generated engineering drawings: PDF pages, ink, SVG XML, PNG size."""
import json
from pathlib import Path

import pymupdf
from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
FOLDERS = [
    DOC / "02_ENGINEERING_SCHEMATICS",
    DOC / "03_WIRING_DIAGRAMS",
    DOC / "04_CONNECTOR_PINOUTS",
]
EXPECTED = [f"E{i:02d}" for i in range(1, 25)]
results = []
pdfs = []
for folder in FOLDERS:
    pdfs.extend(sorted((folder / "PDF").glob("*.pdf")))
for p in pdfs:
    doc = pymupdf.open(p)
    pages = len(doc)
    ink = 0
    text_len = 0
    for page in doc:
        pix = page.get_pixmap(dpi=50, colorspace=pymupdf.csRGB)
        samples = pix.samples
        nonwhite = 0
        for i in range(0, len(samples), 3 * 17):
            if samples[i] < 245 or samples[i + 1] < 245 or samples[i + 2] < 245:
                nonwhite += 1
        total = max(1, len(samples) // (3 * 17))
        ink = max(ink, nonwhite / total)
        text_len += len(page.get_text())
    svg = p.parent.parent / "SVG" / (p.stem + ".svg")
    png = p.parent.parent / "PNG" / (p.stem + ".png")
    svg_ok = False
    svg_text = 0
    if svg.exists():
        try:
            tree = etree.parse(str(svg))
            svg_ok = True
            svg_text = len(tree.getroot().xpath("//*[local-name()='text']"))
        except Exception:
            svg_ok = False
    png_size = None
    png_dpi = None
    if png.exists():
        im = Image.open(png)
        png_size = im.size
        # page size from PDF in inches
        r = doc[0].rect
        png_dpi = round(im.size[0] / (r.width / 72.0), 0)
    results.append({
        "drawing": p.stem.split("_")[0],
        "file": p.name,
        "pages": pages,
        "ink_ratio": round(ink, 4),
        "text_chars": text_len,
        "svg_ok": svg_ok,
        "svg_text_nodes": svg_text,
        "png_size": png_size,
        "png_dpi_estimate": png_dpi,
        "pdf_ok": pages >= 1 and ink > 0.001 and text_len > 50,
    })

found = {r["drawing"] for r in results}
missing = [e for e in EXPECTED if e not in found]
report = {
    "date": "2026-12-06",
    "drawings_expected": len(EXPECTED),
    "drawings_found": len(results),
    "missing": missing,
    "all_pdf_ok": all(r["pdf_ok"] for r in results),
    "all_svg_ok": all(r["svg_ok"] for r in results),
    "results": results,
}
(DOC / "09_VALIDATION" / "DRAWING_VALIDATION.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

lines = ["# Drawing Validation Report", "", "Date: 2026-12-06", "",
         f"- Drawings expected: {len(EXPECTED)}", f"- Drawings found: {len(results)}",
         f"- Missing: {', '.join(missing) if missing else 'none'}", "",
         "| Drawing | Pages | Ink | Text chars | SVG | PNG | DPI | Status |",
         "|---|---|---|---|---|---|---|---|"]
for r in results:
    status = "PASS" if r["pdf_ok"] and r["svg_ok"] else "FAIL"
    lines.append(f"| {r['drawing']} | {r['pages']} | {r['ink_ratio']:.3f} | {r['text_chars']} | "
                 f"{'OK' if r['svg_ok'] else 'BAD'} | {r['png_size']} | {r['png_dpi_estimate']} | {status} |")
lines += ["", "Ink is sampled at 50 DPI; a non-zero value proves the page is not blank. "
              "SVG is checked as XML. PNG DPI is estimated from the PDF page size."]
(DOC / "09_VALIDATION" / "DRAWING_VALIDATION.md").write_text("\n".join(lines), encoding="utf-8")
print("found", len(results), "missing", missing, "all_pdf_ok", report["all_pdf_ok"], "all_svg_ok", report["all_svg_ok"])
