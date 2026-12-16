import pymupdf
from pathlib import Path

ROOT = Path(r"unified-system-electrical-documentation" if False else r".")
base = Path(r"C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2")
front = pymupdf.open(base/"unified-schematic-reconstructed/front_matter_easyeda.pdf")
easy = pymupdf.open(base/"system-electrical-documentation/01_EASYEDA_NATIVE_PROJECT/PROJECT_EXPORT/PDF/SP_SYSTEM_EASYEDA.pdf")
old = pymupdf.open(base/"system-electrical-documentation/MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf")

out = pymupdf.open()
out.insert_pdf(front)
out.insert_pdf(easy)
old_map = [(22, 21), (26, 22), (27, 23), (28, 24), (29, 25)]
for old_idx, new_page in old_map:
    out.insert_pdf(old, from_page=old_idx, to_page=old_idx)
    page = out[-1]
    # replace old footer page number
    hits = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                if s["text"].strip().startswith("Page ") and "of 30" in s["text"]:
                    hits.append((pymupdf.Rect(s["bbox"]), s["text"]))
    for rect, txt in hits:
        page.add_redact_annot(rect, fill=(1,1,1))
    if hits:
        page.apply_redactions()
        for rect, txt in hits:
            page.insert_text((rect.x0, rect.y1-1.5), f"Page {new_page} of 25", fontsize=7, fontname="helv", color=(0.35,0.35,0.35))

out.set_metadata({
    "title": "SMART-PLUG-V2 — MASTER ELECTRICAL ENGINEERING BOOK — NATIVE EASYEDA EDITION",
    "author": "Automated documentation generator",
    "subject": "Native EasyEDA schematic pages + supporting engineering tables",
    "keywords": "EasyEDA, schematic, Smart Plug, REV_D_CORE_ONLY",
})
out_path = base/"unified-schematic-reconstructed/MASTER_ELECTRICAL_ENGINEERING_BOOK_EASYEDA.pdf"
out.save(out_path, garbage=3, deflate=True)
print("pages", len(out), "size", out_path.stat().st_size, out_path)
