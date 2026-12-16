import pymupdf
from pathlib import Path
base=Path(r"C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2")
front=pymupdf.open(base/"unified-schematic-reconstructed/front_matter_easyeda.pdf")
easy=pymupdf.open(base/"system-electrical-documentation/01_EASYEDA_NATIVE_PROJECT/PROJECT_EXPORT/PDF/SP_SYSTEM_EASYEDA.pdf")
old=pymupdf.open(base/"system-electrical-documentation/MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf")
valid=pymupdf.open(base/"unified-schematic-reconstructed/easyeda_validation_page.pdf")
out=pymupdf.open()
out.insert_pdf(front); out.insert_pdf(easy)
# component index old page 23 -> new 21
out.insert_pdf(old, from_page=22, to_page=22)
page=out[-1]
for b in page.get_text("dict")["blocks"]:
    for l in b.get("lines",[]):
        for s in l.get("spans",[]):
            if s["text"].strip().startswith("Page ") and "of 30" in s["text"]:
                r=pymupdf.Rect(s["bbox"]); page.add_redact_annot(r, fill=(1,1,1))
page.apply_redactions()
page.insert_text((816.89,1177.1), "Page 21 of 25", fontsize=7, fontname="helv", color=(0.35,0.35,0.35))
out.insert_pdf(valid)
for old_idx,new_page in [(27,23),(28,24),(29,25)]:
    out.insert_pdf(old, from_page=old_idx, to_page=old_idx)
    page=out[-1]
    hits=[]
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            for s in l.get("spans",[]):
                if s["text"].strip().startswith("Page ") and "of 30" in s["text"]:
                    hits.append(pymupdf.Rect(s["bbox"]))
    for r in hits: page.add_redact_annot(r, fill=(1,1,1))
    if hits:
        page.apply_redactions()
        for r in hits: page.insert_text((r.x0,r.y1-1.5),f"Page {new_page} of 25",fontsize=7,fontname="helv",color=(0.35,0.35,0.35))
out.set_metadata({"title":"SMART-PLUG-V2 — MASTER ELECTRICAL ENGINEERING BOOK — NATIVE EASYEDA EDITION","author":"Automated documentation generator","subject":"Native EasyEDA schematic pages + supporting engineering tables","keywords":"EasyEDA, schematic, Smart Plug, REV_D_CORE_ONLY"})
outpath=base/"unified-schematic-reconstructed/MASTER_ELECTRICAL_ENGINEERING_BOOK_EASYEDA.pdf"
out.save(outpath,garbage=3,deflate=True)
print("pages",len(out),"size",outpath.stat().st_size,outpath)
