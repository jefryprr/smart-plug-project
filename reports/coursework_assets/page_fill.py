import fitz
from pathlib import Path
from PIL import Image
import io

folder = Path("LAPORAN MATA KULIAH/HASIL")
for pdf in sorted(folder.glob("*.pdf")):
    doc = fitz.open(pdf)
    print("==", pdf.name)
    for index, page in enumerate(doc, start=1):
        pix = page.get_pixmap(dpi=72, colorspace=fitz.csGRAY)
        image = Image.open(io.BytesIO(pix.tobytes("png")))
        width, height = image.size
        pixels = image.load()
        rows = []
        for y in range(height):
            has_ink = any(pixels[x, y] < 245 for x in range(0, width, 2))
            rows.append(has_ink)
        if not any(rows):
            print(f"  p{index}: empty")
            continue
        first = next(i for i, value in enumerate(rows) if value)
        last = height - 1 - next(i for i, value in enumerate(reversed(rows)) if value)
        bottom_blank = (height - 1 - last) / height
        top_blank = first / height
        ink = sum(rows) / height
        print(f"  p{index}: top={top_blank:.2f} bottom={bottom_blank:.2f} rows_with_ink={ink:.2f}")
