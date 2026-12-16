"""Generate DOCUMENT_INDEX, PROCUREMENT_REFERENCE and INTERFACE_CONTROL_DOCUMENT PDFs."""
from pathlib import Path
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import csv
import json

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
START = DOC / "00_START_HERE"
PROC = DOC / "07_PROCUREMENT"
AN = DOC / "08_ENGINEERING_ANALYSIS"


def table_pdf(path, title, subtitle, headers, rows, widths, page_size=landscape(A4), font=7, header_font=7.5, footer=""):
    w, h = page_size
    c = canvas.Canvas(str(path), pagesize=page_size)
    c.setFont("Helvetica-Bold", 16); c.drawString(30, h - 40, title)
    c.setFont("Helvetica", 8); c.setFillColor(HexColor("#444444")); c.drawString(30, h - 54, subtitle)
    c.setFillColor(HexColor("#000000"))
    x0, y0 = 30, h - 80
    # header
    c.setFont("Helvetica-Bold", header_font)
    x = x0
    for hdr, wd in zip(headers, widths):
        c.rect(x, y0 - 14, wd, 14, fill=0, stroke=1)
        c.drawString(x + 2, y0 - 10, hdr)
        x += wd
    y = y0 - 28
    c.setFont("Helvetica", font)
    for row in rows:
        if y < 40:
            c.showPage()
            c.setFont("Helvetica-Bold", header_font)
            x = x0
            for hdr, wd in zip(headers, widths):
                c.rect(x, h - 60, wd, 14, fill=0, stroke=1)
                c.drawString(x + 2, h - 56, hdr)
                x += wd
            y = h - 74
            c.setFont("Helvetica", font)
        x = x0
        for cell, wd in zip(row, widths):
            c.rect(x, y - 10, wd, 12, fill=0, stroke=1)
            txt = str(cell)
            c.drawString(x + 2, y - 7, txt[:90])
            x += wd
        y -= 12
    c.setFont("Helvetica", 7); c.setFillColor(HexColor("#666666"))
    c.drawString(30, 20, footer or "SMART-PLUG-V2 / REV_D_CORE_ONLY / DOC-A / PROVISIONAL — ENGINEERING HOLD")
    c.showPage(); c.save()


# Document index
files = []
for p in sorted(DOC.rglob("*")):
    if p.is_file() and p.suffix.lower() in (".pdf", ".svg", ".png", ".csv", ".json", ".md", ".eprj3", ".esch2", ".ecfg", ".yaml"):
        rel = str(p.relative_to(DOC)).replace("\\", "/")
        files.append([rel, p.suffix.lower(), f"{p.stat().st_size/1024:.1f} kB"])
table_pdf(START / "DOCUMENT_INDEX.pdf", "DOCUMENT INDEX",
          "All generated files under system-electrical-documentation/. Native project files included.",
          ["Path", "Type", "Size"], files[:400], [360, 30, 55], font=6.5, header_font=7)

# Procurement reference
bom = list(csv.DictReader((PROC / "COMPLETE_HARDWARE_BOM.csv").open(encoding="utf-8")))
rows = [[r["item"], r["system_id"], r["easyeda_designator"], r["board"], r["value"], r["status"]] for r in bom]
table_pdf(PROC / "PROCUREMENT_REFERENCE.pdf", "PROCUREMENT REFERENCE",
          "Hardware BOM summary. Prices/MPNs are not quoted; see bom/BOM_PROCUREMENT.csv for dated listings.",
          ["Item", "System ID", "EasyEDA", "Board", "Value", "Status"], rows, [35, 70, 70, 55, 115, 85], font=7)

# Interface control document
interfaces = [
    ["IF-01", "AC input -> PSU", "P1 L/N/PE", "TB1/TB2", "3", "230 VAC", "Mains", "HOLD"],
    ["IF-02", "PSU -> carrier", "J5 1/2", "J8 1/2", "2", "+5 V / GND", "SELV", "PROVISIONAL"],
    ["IF-03", "PSU -> relay", "J6 1/2", "K1 VCC/GND", "2", "+5 V / GND", "SELV", "PROVISIONAL"],
    ["IF-04", "PSU -> PZEM", "J7 1/2", "U2 +5V/GND", "2", "+5 V / GND", "SELV conditional", "HOLD"],
    ["IF-05", "Carrier -> relay", "J3 3/4", "K1 IN1/IN2", "2", "0/5 V", "SELV", "PROVISIONAL"],
    ["IF-06", "Carrier -> PZEM", "J2 2/3/4", "U2 RX/TX/GND", "3", "5 V TTL", "SELV", "HOLD"],
    ["IF-07", "PSU -> PZEM sense", "TB2 L/N", "U2 L/N", "2", "230 VAC", "Mains/isolated", "HOLD"],
    ["IF-08", "CT -> PZEM", "CT1 CT_P/N", "U2 CT_P/N", "2", "CT secondary", "Isolated sensor", "HOLD"],
    ["IF-09", "ESP32 -> button", "GPIO5/J6", "SW1", "2", "3.3 V", "SELV", "PROVISIONAL"],
    ["IF-10", "ESP32 -> DS18B20", "GPIO11/J1A.17", "U10", "3", "3.3 V", "SELV", "NOT BUILT"],
    ["IF-11", "Relay contacts -> output", "K1 NO1/NO2", "X1 L/N", "2", "230 VAC", "Mains", "HOLD"],
    ["IF-12", "Protective earth", "P1 PE", "PE1 -> X1 PE", "1", "PE", "Protective earth", "HOLD"],
]
table_pdf(AN / "INTERFACE_CONTROL_DOCUMENT.pdf", "INTERFACE CONTROL DOCUMENT",
          "Subsystem interfaces, pin mapping, domain and verification status. This is not a safety approval.",
          ["ID", "Interface", "Side A", "Side B", "Pins", "Nominal", "Domain", "Status"], interfaces,
          [35, 90, 60, 70, 25, 65, 70, 60], font=7)
print("wrote support PDFs", len(files), "index rows")
