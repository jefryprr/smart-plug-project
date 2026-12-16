"""Build the Master Electrical Engineering Book and document index."""
from __future__ import annotations

import json
from pathlib import Path

import pymupdf
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
TMP = DOC / "10_AUTOMATION" / "tmp_book"
TMP.mkdir(parents=True, exist_ok=True)


def text_pdf(path, title, lines, subtitle="", page_size=A4, footer="SMART-PLUG-V2 / REV_D_CORE_ONLY / DOC-A"):
    w, h = page_size
    c = rl_canvas.Canvas(str(path), pagesize=page_size)
    c.setFillColor(HexColor("#000000"))
    c.setFont("Helvetica-Bold", 18)
    c.drawString(42, h - 55, title)
    if subtitle:
        c.setFont("Helvetica", 10)
        c.setFillColor(HexColor("#444444"))
        c.drawString(42, h - 72, subtitle)
        c.setFillColor(HexColor("#000000"))
    c.setFont("Helvetica", 9)
    y = h - 100
    for line in lines:
        if y < 55:
            c.showPage()
            c.setFont("Helvetica", 9)
            y = h - 55
        c.drawString(42, y, line[:150])
        y -= 12
    c.setFont("Helvetica", 7)
    c.setFillColor(HexColor("#666666"))
    c.drawString(42, 28, footer)
    c.drawRightString(w - 42, 28, f"Page 1")
    c.showPage()
    c.save()


cover = TMP / "00_cover.pdf"
w, h = A4
c = rl_canvas.Canvas(str(cover), pagesize=A4)
c.setFillColor(HexColor("#ffffff")); c.rect(0, 0, w, h, fill=1, stroke=0)
c.setFillColor(HexColor("#111111")); c.setFont("Helvetica-Bold", 26)
c.drawString(48, h - 90, "SMART-PLUG-V2")
c.setFont("Helvetica-Bold", 16); c.drawString(48, h - 118, "MASTER ELECTRICAL ENGINEERING BOOK")
c.setFont("Helvetica", 10); c.setFillColor(HexColor("#444444"))
c.drawString(48, h - 140, "Complete system electrical schematic, wiring engineering and native EasyEDA project")
c.setFillColor(HexColor("#800000")); c.setFont("Helvetica-Bold", 12)
c.drawString(48, h - 175, "STATUS: PROVISIONAL / ENGINEERING HOLD — NOT FOR ENERGISATION")
c.setFillColor(HexColor("#000000")); c.setFont("Helvetica", 9)
meta = [
    ("Document ID", "SPV2-EE-DOC-A"),
    ("Revision", "DOC-A / hardware REV_D_CORE_ONLY"),
    ("Date", "2026-12-06"),
    ("Boards", "Carrier SELV 100 x 70 mm + PSU 50 x 65 mm"),
    ("Native project", "SMARTPLUG-V2-SYSTEM-EE-R5.eprj3 (EasyEDA Pro 4.1.105)"),
    ("Prepared by", "Automated documentation generator"),
    ("Review status", "NOT REVIEWED"),
]
y = h - 210
for k, v in meta:
    c.setFont("Helvetica-Bold", 9); c.drawString(48, y, k)
    c.setFont("Helvetica", 9); c.drawString(150, y, v)
    y -= 16
c.setFont("Helvetica-Bold", 10)
c.drawString(48, 160, "SAFETY NOTICE")
c.setFont("Helvetica", 9)
notice = [
    "230 VAC is lethal. This book is a documentation package, not an approval to energize.",
    "Creepage, clearance, hipot, leakage, PE continuity, thermal rise and load tests are NOT performed.",
    "Do not connect to mains without a qualified electrical engineer and a lab safety procedure.",
    "The native EasyEDA netlist matches the verified project connectivity, but module pinouts and",
    "mechanical samples remain HOLD. See E23 and 08_ENGINEERING_ANALYSIS/SAFETY_REVIEW_STATUS.md.",
]
for i, line in enumerate(notice):
    c.drawString(48, 142 - i * 13, line)
c.setFont("Helvetica", 8); c.setFillColor(HexColor("#666666"))
c.drawString(48, 40, "Generated from PCB netlist, firmware GPIO map, BOM and harness design intent.")
c.showPage(); c.save()

# index with page numbers
index_lines = [
    "DOCUMENT MAP",
    "",
    "1  Cover",
    "2  Document status and drawing index",
    "3  E01 Complete System Electrical Schematic",
    "4  E02 Full System Point-to-Point Wiring Diagram",
    "5  E03 PSU Board Circuit Schematic",
    "6  E04 Carrier Board Circuit Schematic",
    "7  E05 AC Power Path Diagram",
    "8  E06 DC Power Distribution Diagram",
    "9  E07 ESP32-S3 Full Pin Mapping",
    "10 E08 PZEM Measurement System",
    "11 E09 UART Logic-Level Interface",
    "12 E10 Relay Driver Circuit",
    "13 E11 Relay Module and Output Interface",
    "14 E12 Input Button and Indicators",
    "15 E13 Inter-Board Connection Diagram",
    "16 E14 Complete Connector Pinout Book",
    "17 E15 Individual Cable Assembly Drawings",
    "18 E16 Wire Termination Reference",
    "19 E17 Physical Wiring Overview",
    "20 E18 Signal Flow Engineering Diagram",
    "21 E19 Ground and Isolation Domain Diagram",
    "22 E20 Test Point Reference Drawing",
    "23 E21 Component and Connector Reference Index",
    "24 E22 Electrical Integration Overview",
    "25 E23 Unresolved Connection Register",
    "26 E24 Proposed Modification Drawing (NOT AS-BUILT)",
    "27 Validation summary",
    "28 Safety review status",
    "29 Procurement / hardware BOM summary",
    "30 Engineering issue register",
    "",
    "Native EasyEDA project: 01_EASYEDA_NATIVE_PROJECT/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3",
    "Native netlist: 06_SYSTEM_DATA/easyeda_netlist_reopened.json (46/46 components, 0 mismatches)",
    "Drawing master files: 02_ENGINEERING_SCHEMATICS, 03_WIRING_DIAGRAMS, 04_CONNECTOR_PINOUTS",
]
index = TMP / "01_index.pdf"
text_pdf(index, "DOCUMENT STATUS AND DRAWING INDEX", index_lines,
         "Every drawing is PDF vector + SVG + PNG 300 DPI. The native EasyEDA project is editable and was reopened.",
         page_size=A4)

# report pages
val = json.loads((DOC / "09_VALIDATION" / "VALIDATION_RESULTS.json").read_text(encoding="utf-8"))
val_lines = [
    "Documentation status: GENERATED",
    "Native EasyEDA: 18 pages, 46/46 components, 134/134 mapped pins, 0 netlist mismatches.",
    f"EasyEDA DRC: {val['erc']['errors']} errors, {val['erc']['warnings']} warnings (documented).",
    "Drawing validation: 24/24 PDFs, 24/24 SVG XML valid, 24/24 PNG at 300 DPI, no blank pages.",
    "Source integrity: carrier and PSU PCB SHA-256 unchanged.",
    "",
    "HOLD items:",
    "  - Mains safety: creepage, clearance, hipot, leakage, PE continuity, thermal/load — NOT TESTED.",
    "  - PZEM module pin order, CT orientation, internal isolation — UNVERIFIED.",
    "  - Relay module pinout, active level, contact rating — UNVERIFIED.",
    "  - Type F plug/socket, PE stud, enclosure samples — NOT MEASURED.",
    "  - PSU native schematic/ERC — NOT AVAILABLE.",
    "  - 8 A product rating vs 6.3 A fuse holder — CONFLICT.",
    "  - Populated 3D model — NOT AVAILABLE.",
]
validation_pdf = TMP / "02_validation.pdf"
text_pdf(validation_pdf, "VALIDATION SUMMARY", val_lines,
         "See 09_VALIDATION/VALIDATION_REPORT.md and DRAWING_VALIDATION.md for the full scorecard.", page_size=A4)

safety_pdf = TMP / "03_safety.pdf"
safety_lines = [
    "Status: HOLD — NOT RELEASED FOR ENERGISATION.",
    "",
    "Documented: mains input path, PE path, SELV path, isolation boundaries (claimed).",
    "NOT proven: creepage/clearance to IEC 60664-1, hipot, leakage, PE continuity, thermal rise,",
    "fuse/MOV/TCO/terminal ratings, relay lifecycle, PZEM batch isolation, enclosure flame/IP.",
    "",
    "Before energisation: qualified engineering review, PE continuity/bonding test, mains-to-SELV",
    "hipot/leakage test, creepage measurement, thermal/load test, relay/socket torque and strain relief.",
    "",
    "Do not probe mains with ordinary test leads. Mains work is qualified-personnel and lab-only.",
]
safety = TMP / "04_safety.pdf"
text_pdf(safety, "SAFETY REVIEW STATUS", safety_lines,
         "See 08_ENGINEERING_ANALYSIS/SAFETY_REVIEW_STATUS.md.", page_size=A4)

bom_pdf = TMP / "05_bom.pdf"
bom_lines = ["Item, System ID, EasyEDA, Board, Value, Status"]
import csv
with open(DOC / "07_PROCUREMENT" / "COMPLETE_HARDWARE_BOM.csv", encoding="utf-8") as f:
    for i, row in enumerate(csv.DictReader(f)):
        if i >= 46:
            break
        bom_lines.append(f"{row['item']}, {row['system_id']}, {row['easyeda_designator']}, {row['board']}, {row['value']}, {row['status']}")
text_pdf(bom_pdf, "HARDWARE BOM SUMMARY", bom_lines,
         "Full files: 07_PROCUREMENT/COMPLETE_HARDWARE_BOM.csv and OFFLINE/WIRING/CONNECTOR BOMs.", page_size=A4)

issues_pdf = TMP / "06_issues.pdf"
issue_lines = ["ID, Item, Severity, Status, Description"]
with open(DOC / "08_ENGINEERING_ANALYSIS" / "ENGINEERING_ISSUES.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        issue_lines.append(f"{row['issue_id']}, {row['affected_item']}, {row['severity']}, {row['status']}, {row['description'][:80]}")
text_pdf(issues_pdf, "ENGINEERING ISSUE REGISTER", issue_lines,
         "Full file: 08_ENGINEERING_ANALYSIS/ENGINEERING_ISSUES.csv.", page_size=A4)

# merge in order
order = [cover, index,
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E01_COMPLETE_SYSTEM_ELECTRICAL_SCHEMATIC.pdf",
         DOC / "03_WIRING_DIAGRAMS/PDF/E02_FULL_SYSTEM_POINT_TO_POINT_WIRING_DIAGRAM.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E03_PSU_BOARD_SCHEMATIC.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E04_CARRIER_BOARD_SCHEMATIC.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E05_AC_POWER_PATH_DIAGRAM.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E06_DC_POWER_DISTRIBUTION_DIAGRAM.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E07_ESP32_S3_FULL_PIN_MAPPING.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E08_PZEM_MEASUREMENT_SYSTEM.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E09_UART_LEVEL_INTERFACE.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E10_RELAY_DRIVER_CIRCUIT.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E11_RELAY_MODULE_AND_OUTPUT_INTERFACE.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E12_INPUT_BUTTON_AND_INDICATORS.pdf",
         DOC / "03_WIRING_DIAGRAMS/PDF/E13_INTER_BOARD_CONNECTION_DIAGRAM.pdf",
         DOC / "04_CONNECTOR_PINOUTS/PDF/E14_COMPLETE_CONNECTOR_PINOUT_BOOK.pdf",
         DOC / "03_WIRING_DIAGRAMS/PDF/E15_INDIVIDUAL_CABLE_ASSEMBLY_DRAWINGS.pdf",
         DOC / "03_WIRING_DIAGRAMS/PDF/E16_WIRE_TERMINATION_REFERENCE.pdf",
         DOC / "03_WIRING_DIAGRAMS/PDF/E17_PHYSICAL_WIRING_OVERVIEW.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E18_SIGNAL_FLOW_ENGINEERING_DIAGRAM.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E19_GROUND_AND_ISOLATION_DOMAIN_DIAGRAM.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E20_TEST_POINT_REFERENCE_DRAWING.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E21_COMPONENT_AND_CONNECTOR_REFERENCE_INDEX.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E22_ELECTRICAL_INTEGRATION_OVERVIEW.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E23_UNRESOLVED_CONNECTION_REGISTER.pdf",
         DOC / "02_ENGINEERING_SCHEMATICS/PDF/E24_PROPOSED_MODIFICATION_DRAWING.pdf",
         validation_pdf, safety, bom_pdf, issues_pdf]

out = pymupdf.open()
for p in order:
    src = pymupdf.open(p)
    out.insert_pdf(src)
    src.close()

# page numbers
for i, page in enumerate(out):
    rect = page.rect
    page.insert_text((rect.width / 2 - 25, rect.height - 14), f"Page {i+1} of {len(out)}",
                     fontsize=7, color=(0.4, 0.4, 0.4))

toc = [
    [1, "Cover", 1],
    [1, "Document status and drawing index", 2],
    [1, "E01 Complete System Electrical Schematic", 3],
    [1, "E02 Full System Point-to-Point Wiring Diagram", 4],
    [1, "E03 PSU Board Circuit Schematic", 5],
    [1, "E04 Carrier Board Circuit Schematic", 6],
    [1, "E05 AC Power Path Diagram", 7],
    [1, "E06 DC Power Distribution Diagram", 8],
    [1, "E07 ESP32-S3 Full Pin Mapping", 9],
    [1, "E08 PZEM Measurement System", 10],
    [1, "E09 UART Logic-Level Interface", 11],
    [1, "E10 Relay Driver Circuit", 12],
    [1, "E11 Relay Module and Output Interface", 13],
    [1, "E12 Input Button and Indicators", 14],
    [1, "E13 Inter-Board Connection Diagram", 15],
    [1, "E14 Complete Connector Pinout Book", 16],
    [1, "E15 Individual Cable Assembly Drawings", 17],
    [1, "E16 Wire Termination Reference", 18],
    [1, "E17 Physical Wiring Overview", 19],
    [1, "E18 Signal Flow Engineering Diagram", 20],
    [1, "E19 Ground and Isolation Domain Diagram", 21],
    [1, "E20 Test Point Reference Drawing", 22],
    [1, "E21 Component and Connector Reference Index", 23],
    [1, "E22 Electrical Integration Overview", 24],
    [1, "E23 Unresolved Connection Register", 25],
    [1, "E24 Proposed Modification Drawing", 26],
    [1, "Validation summary", 27],
    [1, "Safety review status", 28],
    [1, "Hardware BOM summary", 29],
    [1, "Engineering issue register", 30],
]
out.set_toc(toc)
out.set_metadata({
    "title": "SMART-PLUG-V2 Master Electrical Engineering Book",
    "author": "Automated documentation generator",
    "subject": "REV_D_CORE_ONLY complete system electrical documentation",
    "keywords": "SMART-PLUG-V2, schematic, wiring, EasyEDA, REV_D_CORE_ONLY",
})
out.save(DOC / "MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf", deflate=True, garbage=3)
out.close()
print("book pages", len(pymupdf.open(DOC / "MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf")))
