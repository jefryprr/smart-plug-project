from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.utils import simpleSplit
from pathlib import Path

OUT = Path(r"unified-schematic-reconstructed/front_matter_easyeda.pdf")
W, H = A4
c = canvas.Canvas(str(OUT), pagesize=A4)
DARK = HexColor("#111111")
GREY = HexColor("#666666")
RED = HexColor("#8B0000")
LIGHT = HexColor("#F2F2F2")
LINE = HexColor("#B0B0B0")

def text(x, y, s, size=9, color=DARK, bold=False, italic=False):
    c.setFillColor(color)
    c.setFont("Helvetica-Bold" if bold else "Helvetica-Oblique" if italic else "Helvetica", size)
    c.drawString(x, y, s)

# ---------------- COVER ----------------
c.setFillColor(white); c.rect(0, 0, W, H, fill=1, stroke=0)
c.setStrokeColor(LINE); c.setLineWidth(0.8); c.rect(42, 42, W-84, H-84)
text(60, H-92, "SMART-PLUG-V2", 22, DARK, True)
text(60, H-116, "MASTER ELECTRICAL ENGINEERING BOOK", 15, DARK, True)
text(60, H-136, "Native EasyEDA schematic edition", 10.5, GREY)
text(60, H-160, "Complete system electrical schematic, wiring engineering and native EasyEDA project", 9, GREY)
text(60, H-188, "STATUS: PROVISIONAL / ENGINEERING HOLD - NOT FOR ENERGISATION", 9.5, RED, True)

rows = [
    ("Document ID", "SPV2-EE-DOC-A"),
    ("Revision", "DOC-A / hardware REV_D_CORE_ONLY"),
    ("Date", "2026-12-06"),
    ("Boards", "Carrier SELV 100 x 70 mm + PSU 50 x 65 mm"),
    ("Native project", "SMARTPLUG-V2-SYSTEM-EE-R5.eprj3 (EasyEDA Pro 4.1.105)"),
    ("Schematics", "18 native EasyEDA pages, direct vector export (no redraw)"),
    ("Prepared by", "Automated documentation generator"),
    ("Review status", "NOT REVIEWED"),
]
y = H-230
for k, v in rows:
    text(60, y, k, 8.5, GREY, True)
    text(190, y, v, 8.5, DARK)
    c.setStrokeColor(LINE); c.setLineWidth(0.3); c.line(60, y-4, W-60, y-4)
    y -= 24

# safety box
bx, by, bw, bh = 60, 190, W-120, 165
c.setFillColor(HexColor("#FFF6F6")); c.setStrokeColor(HexColor("#C05050")); c.setLineWidth(0.9)
c.rect(bx, by, bw, bh, fill=1, stroke=1)
text(bx+12, by+bh-22, "SAFETY NOTICE", 10, RED, True)
notice = [
    "230 VAC is lethal. This book is a documentation package, not an approval to energize.",
    "Creepage, clearance, hipot, leakage, PE continuity, thermal rise and load tests are NOT performed.",
    "Do not connect to mains without a qualified electrical engineer and a lab safety procedure.",
    "The native EasyEDA netlist matches the verified project connectivity, but module pinouts and",
    "mechanical samples remain HOLD. See S16 and 08_ENGINEERING_ANALYSIS/SAFETY_REVIEW_STATUS.md.",
]
yy = by+bh-40
for line in notice:
    text(bx+12, yy, line, 7.8, DARK)
    yy -= 14
text(60, 160, "Generated from PCB netlist, firmware GPIO map, BOM and harness design intent.", 7.5, GREY)
text(60, 145, "Schematic pages are direct vector exports from the native EasyEDA project; no reconstructed drawing is used for those pages.", 7.5, GREY)
text(60, 75, "Page 1 of 25", 8, GREY)
c.showPage()

# ---------------- INDEX ----------------
text(42, H-60, "DOCUMENT STATUS AND DRAWING INDEX", 16, DARK, True)
text(42, H-78, "All schematic pages are direct vector exports from the native EasyEDA project SMARTPLUG-V2-SYSTEM-EE-R5.", 8.5, GREY)
text(42, H-90, "No redrawn, reconstructed, or static schematic page is used in this edition.", 8.5, GREY)
text(42, H-108, "STATUS: PROVISIONAL / ENGINEERING HOLD - NOT FOR ENERGISATION", 8.5, RED, True)

items = [
    (1, "Cover", "Book front matter"),
    (2, "Document status and drawing index", "This page"),
    (3, "S00_MASTER", "EasyEDA native page 1/18"),
    (4, "S01_AC_INPUT_PROTECTION", "EasyEDA native page 2/18"),
    (5, "S02_PSU_BOARD", "EasyEDA native page 3/18"),
    (6, "S03_DC_DISTRIBUTION", "EasyEDA native page 4/18"),
    (7, "S04_CARRIER_POWER", "EasyEDA native page 5/18"),
    (8, "S05_ESP32_MAPPING", "EasyEDA native page 6/18"),
    (9, "S06_PZEM_MEASUREMENT", "EasyEDA native page 7/18"),
    (10, "S07_UART_LEVEL_INTERFACE", "EasyEDA native page 8/18"),
    (11, "S08_RELAY_DRIVER", "EasyEDA native page 9/18"),
    (12, "S09_OUTPUT_SWITCHING", "EasyEDA native page 10/18"),
    (13, "S10_BUTTON_UI", "EasyEDA native page 11/18"),
    (14, "S11_EXTERNAL_MODULES", "EasyEDA native page 12/18"),
    (15, "S12_INTERBOARD_CONNECTIVITY", "EasyEDA native page 13/18"),
    (16, "S13_CONNECTOR_PINOUT", "EasyEDA native page 14/18"),
    (17, "S14_CABLE_HARNESS", "EasyEDA native page 15/18"),
    (18, "S15_TEST_POINTS", "EasyEDA native page 16/18"),
    (19, "S16_UNRESOLVED_INTERFACES", "EasyEDA native page 17/18"),
    (20, "S17_PROPOSED_EXTENSIONS", "EasyEDA native page 18/18"),
    (21, "Component and connector reference index", "Supporting table (previous E21)"),
    (22, "Validation summary", "Supporting report"),
    (23, "Safety review status", "Supporting report"),
    (24, "Procurement / hardware BOM summary", "Supporting table"),
    (25, "Engineering issue register", "Supporting table"),
]
# header
y = H-134
c.setFillColor(LIGHT); c.rect(42, y-4, W-84, 16, fill=1, stroke=0)
text(48, y+1, "PAGE", 7.5, GREY, True)
text(90, y+1, "CONTENT", 7.5, GREY, True)
text(360, y+1, "SOURCE / NOTE", 7.5, GREY, True)
y -= 18
for pg, name, src in items:
    text(48, y, str(pg), 7.5, DARK, True)
    text(90, y, name, 7.5, DARK)
    text(360, y, src, 7.2, GREY)
    c.setStrokeColor(HexColor("#DDDDDD")); c.setLineWidth(0.25); c.line(42, y-3, W-42, y-3)
    y -= 16.2

text(42, 118, "Native EasyEDA project: 01_EASYEDA_NATIVE_PROJECT/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3", 7.2, GREY)
text(42, 106, "Native netlist: 06_SYSTEM_DATA/easyeda_netlist_reopened.json (46/46 components, 0 mismatches)", 7.2, GREY)
text(42, 94, "Schematic export: 01_EASYEDA_NATIVE_PROJECT/PROJECT_EXPORT/PDF/SP_SYSTEM_EASYEDA.pdf (18 pages, mixed A0/A1)", 7.2, GREY)
text(42, 75, "Page 2 of 25", 8, GREY)
c.showPage()
c.save()
print(OUT)
