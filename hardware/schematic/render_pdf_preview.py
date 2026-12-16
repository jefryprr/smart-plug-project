import fitz
from pathlib import Path

pdf = fitz.open('hardware/schematic/SYSTEM_SCHEMATIC.pdf')
out = Path('hardware/schematic/system')
for i, page in enumerate(pdf):
    pix = page.get_pixmap(dpi=100)
    p = out / f'pdf_preview_{i+1}.png'
    pix.save(p)
    print(p, pix.width, pix.height)
