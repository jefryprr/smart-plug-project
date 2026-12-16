import fitz
from pathlib import Path

names = [
    "Proposal - Smart Plug ESP32-S3",
    "Laporan Project - Smart Plug ESP32-S3",
    "MOM 1 - 18-November-2026",
    "MOM 2 - 2-Desember-2026",
    "MOM 3 - 16-Desember-2026",
    "MOM 4 - 13-Januari-2027",
]
patterns = [
    "tidak hanya", "bukan hanya", "bukan sekadar", "lebih dari sekadar",
    "tidak sekadar", "di sinilah", "pada akhirnya", "krusial",
    "patut dicatat", "penting untuk dicatat", "momen", "menjadi saksi",
    "landskap", "lanskap", "\u2014", "\u2013", "--",
]
for name in names:
    path = Path("LAPORAN MATA KULIAH/HASIL") / (name + ".pdf")
    text = "\n".join(page.get_text() for page in fitz.open(path))
    hits = {}
    for pattern in patterns:
        count = text.lower().count(pattern.lower())
        if count:
            hits[pattern] = count
    print(name, hits)
