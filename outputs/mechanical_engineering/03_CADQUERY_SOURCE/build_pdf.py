"""Build the main mechanical assembly and placement PDF with ReportLab.

Drawings are embedded as vector SVG (svglib); no HTML/CSS/browser print.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, A3, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, PageBreak, NextPageTemplate, Table,
                                TableStyle, LongTable, KeepTogether, Flowable)
from reportlab.platypus.tableofcontents import TableOfContents
from svglib.svglib import svg2rlg

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanical_data as md  # noqa: E402

OUT = ROOT / "outputs" / "mechanical_engineering"
DRAW = OUT / "05_TECHNICAL_DRAWINGS"
PDF = OUT / "07_PDF_GUIDE" / "SMART_PLUG_MECHANICAL_ASSEMBLY_AND_PLACEMENT_GUIDE.pdf"
PDF.parent.mkdir(parents=True, exist_ok=True)

PAGE_A4 = A4
PAGE_A3 = landscape(A3)
MARGIN = 16 * mm

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold",
                          fontSize=26, leading=32, alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontName="Helvetica",
                          fontSize=13, leading=18, alignment=TA_CENTER, textColor=colors.HexColor("#333333")))
styles.add(ParagraphStyle(name="H1", parent=styles["Heading1"], fontName="Helvetica-Bold",
                          fontSize=16, leading=20, spaceBefore=8, spaceAfter=8,
                          textColor=colors.HexColor("#0b3b5a")))
styles.add(ParagraphStyle(name="H2", parent=styles["Heading2"], fontName="Helvetica-Bold",
                          fontSize=11, leading=14, spaceBefore=6, spaceAfter=4,
                          textColor=colors.HexColor("#14507a")))
styles.add(ParagraphStyle(name="Body", parent=styles["BodyText"], fontName="Helvetica",
                          fontSize=9, leading=12, spaceAfter=4))
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontName="Helvetica",
                          fontSize=7.5, leading=9.5, spaceAfter=2))
styles.add(ParagraphStyle(name="Warn", parent=styles["BodyText"], fontName="Helvetica-Bold",
                          fontSize=9, leading=12, textColor=colors.HexColor("#8a1c1c"), spaceAfter=4))
styles.add(ParagraphStyle(name="Cell", parent=styles["BodyText"], fontName="Helvetica",
                          fontSize=6.2, leading=7.4))
styles.add(ParagraphStyle(name="CellB", parent=styles["BodyText"], fontName="Helvetica-Bold",
                          fontSize=6.2, leading=7.4))
styles.add(ParagraphStyle(name="TOC1", parent=styles["Normal"], fontName="Helvetica-Bold",
                          fontSize=10, leading=14, spaceBefore=4))
styles.add(ParagraphStyle(name="TOC2", parent=styles["Normal"], fontName="Helvetica",
                          fontSize=8.5, leading=11, leftIndent=10))
styles.add(ParagraphStyle(name="Note", parent=styles["BodyText"], fontName="Helvetica-Oblique",
                          fontSize=8, leading=10, textColor=colors.HexColor("#444444")))


class DrawingPage(Flowable):
    """Full-page A3 vector drawing."""
    def __init__(self, filename, title, number):
        super().__init__()
        self.filename = filename
        self.title = title
        self.number = number
        self.drawing = svg2rlg(str(filename))
        self.width = PAGE_A3[0]
        self.height = PAGE_A3[1]

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        d = self.drawing
        sx = self.width / d.width
        sy = self.height / d.height
        c.saveState()
        c.scale(sx, sy)
        d.drawOn(c, 0, 0)
        c.restoreState()


def P(text, style="Body"):
    return Paragraph(text, styles[style])


def H1(text):
    return Paragraph(text, styles["H1"])


def H2(text):
    return Paragraph(text, styles["H2"])


def warn(text):
    return Paragraph(text, styles["Warn"])


def table(rows, widths, header=True, font=6.2, repeat=1):
    data = []
    for i, row in enumerate(rows):
        r = []
        for cell in row:
            s = escape(str(cell))
            r.append(Paragraph(s, styles["CellB" if header and i == 0 else "Cell"]))
        data.append(r)
    t = LongTable(data, colWidths=widths, repeatRows=repeat if header else 0)
    cmds = [("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#888888")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 1.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5)]
    if header:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dce8f0"))]
    t.setStyle(TableStyle(cmds))
    return t


def drawing_block(number, filename, title):
    return [NextPageTemplate("A3Draw"), PageBreak(),
            DrawingPage(DRAW / filename, title, number)]


def on_a4(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(MARGIN, PAGE_A4[1] - 10 * mm,
                      "SMART-PLUG-V2  |  MECHANICAL ASSEMBLY & PLACEMENT GUIDE  |  MECH_R2 / REV_D_CORE_ONLY")
    canvas.drawRightString(PAGE_A4[0] - MARGIN, PAGE_A4[1] - 10 * mm,
                           "PROVISIONAL - MEASUREMENT REQUIRED")
    canvas.setStrokeColor(colors.HexColor("#bbbbbb"))
    canvas.line(MARGIN, PAGE_A4[1] - 11.5 * mm, PAGE_A4[0] - MARGIN, PAGE_A4[1] - 11.5 * mm)
    canvas.drawString(MARGIN, 8 * mm, "NOT FOR MAINS - prototype mechanical concept")
    canvas.drawRightString(PAGE_A4[0] - MARGIN, 8 * mm, f"Page {doc.page}")
    canvas.restoreState()


def on_a3(canvas, doc):
    pass


class Doc(BaseDocTemplate):
    def __init__(self, filename, **kw):
        super().__init__(filename, **kw)

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style in ("H1", "H2"):
                text = flowable.getPlainText()
                level = 0 if style == "H1" else 1
                key = "toc_" + re.sub(r"[^A-Za-z0-9]+", "_", text)[:50]
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, level, 0)
                self.notify("TOCEntry", (level, text, self.page, key))
        elif isinstance(flowable, DrawingPage):
            text = f"{flowable.number}  {flowable.title}"
            key = "toc_" + re.sub(r"[^A-Za-z0-9]+", "_", text)[:50]
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, 1, 0)
            self.notify("TOCEntry", (1, text, self.page, key))


def build():
    doc = Doc(str(PDF), pagesize=PAGE_A4,
              leftMargin=MARGIN, rightMargin=MARGIN, topMargin=20 * mm, bottomMargin=16 * mm,
              title="Smart Plug Mechanical Assembly and Placement Guide",
              author="OpenCode Mechanical Engineering Automation",
              subject="REV_D_CORE_ONLY / MECH_R2 mechanical assembly documentation",
              creator="ReportLab + CadQuery")
    a4_frame = Frame(MARGIN, 16 * mm, PAGE_A4[0] - 2 * MARGIN, PAGE_A4[1] - 36 * mm,
                     id="a4", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    a3_frame = Frame(0, 0, PAGE_A3[0], PAGE_A3[1], id="a3",
                     leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id="A4", frames=[a4_frame], onPage=on_a4),
        PageTemplate(id="A3Draw", frames=[a3_frame], pagesize=PAGE_A3, onPage=on_a3),
    ])

    story = []
    # ---------------- Cover ----------------
    story.append(Spacer(1, 35 * mm))
    story.append(P("SMART-PLUG-V2", "CoverTitle"))
    story.append(P("ESP32-S3 IoT Smart Plug", "CoverSub"))
    story.append(Spacer(1, 8 * mm))
    story.append(P("MECHANICAL ASSEMBLY &<br/>COMPONENT PLACEMENT GUIDE", "CoverTitle"))
    story.append(Spacer(1, 8 * mm))
    story.append(P("Precision enclosure placement, coordinate tables, assembly drawings,<br/>and inspection criteria", "CoverSub"))
    story.append(Spacer(1, 18 * mm))
    cover_data = [
        ["Document number", "SP-MECH-ASSY-001"],
        ["Revision", "MECH_R2 / REV_D_CORE_ONLY"],
        ["Date", "2026-12-09"],
        ["Status", "PROVISIONAL - MEASUREMENT REQUIRED"],
        ["Safety status", "HARDWARE_VALIDATION_REQUIRED / HOLD"],
        ["CAD source", "hardware/mechanical/source (CadQuery 2.8.0)"],
        ["Coordinate system", "Global XYZ, mm, left-bottom-front origin"],
    ]
    t = Table([[P(a, "CellB"), P(b, "Cell")] for a, b in cover_data],
              colWidths=[50 * mm, 100 * mm])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
                           ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef4f8")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 4),
                           ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    story.append(t)
    story.append(Spacer(1, 18 * mm))
    story.append(warn("PROTOTYPE MECHANICAL CONCEPT. NOT A CERTIFIED ELECTRICAL ENCLOSURE. "
                      "Do not energize 230 VAC, assemble for mains use, or release for fabrication "
                      "without competent engineering review, measured samples, and physical testing."))
    story.append(Spacer(1, 6 * mm))
    story.append(P("Prepared by: OpenCode Mechanical Engineering Automation<br/>"
                   "Source revision: MECH_R2_2026-11-27<br/>"
                   "Document scope: mechanical fit, placement, assembly, and inspection only.", "Small"))
    story.append(PageBreak())

    # ---------------- Document control ----------------
    story.append(H1("1. Document Identity, Revision, and Status"))
    story.append(P("This document defines the mechanical assembly and component placement for the "
                   "REV_D_CORE_ONLY Smart Plug. It is generated from the same parametric data model "
                   "as the CSV/JSON coordinate tables and the CAD assembly. It is not a certified "
                   "electrical enclosure drawing."))
    rows = [
        ["Item", "Value"],
        ["Project", "SMART-PLUG-V2 - ESP32-S3 IoT Smart Plug"],
        ["Design revision", "REV_D_CORE_ONLY"],
        ["Mechanical revision", "MECH_R2_2026-11-27"],
        ["Enclosure", "220 x 120 x 70 mm, FDM prototype, 2.5 mm wall, R4"],
        ["Actual BOM", "CORE_ONLY: PZEM-004T V4, HLK-5M05, 2-channel relay, ESP32-S3 DevKitC, button, onboard RGB"],
        ["Deferred / not fitted", "OLED, RTC, external NeoPixel, HLW8012, HLK-10M05, ISO7742, internal NTC"],
        ["Coordinate system", "Global XYZ, mm; origin at left-bottom-front outer corner"],
        ["Datums", "A = bottom Z=0; B = left X=0; C = front Y=0"],
        ["Document status", "PROVISIONAL - MEASUREMENT REQUIRED"],
        ["Digital status", "DIGITAL_COMPLETE for drawing generation; ENGINEERING_REVIEW_REQUIRED"],
        ["Safety status", "HARDWARE_VALIDATION_REQUIRED / HOLD"],
    ]
    story.append(table(rows, [42 * mm, 120 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(warn("The generic task prompt lists OLED, HLW8012, HLK-10M05, ISO7742, and NTC. "
                      "Those parts are NOT in the current REV_D_CORE_ONLY BOM. This document does not "
                      "invent their placement. See the deferred-items sheet OD-012 and the source audit."))
    story.append(PageBreak())

    # ---------------- Static contents ----------------
    story.append(H1("2. Table of Contents"))
    toc_rows = [
        ["Section", "Content"],
        ["1", "Document identity, revision, and status"],
        ["2", "Table of contents"],
        ["3", "Source audit and design basis"],
        ["4", "Coordinate system, datums, and reading the drawings"],
        ["5", "Enclosure specification"],
        ["6", "General assembly and orthographic views (16 A3 sheets)"],
        ["7", "Component placement tables, holes, fasteners, clearance, dimension sources"],
        ["8", "Assembly procedure"],
        ["9", "Inspection and quality control"],
        ["10", "Mechanical BOM"],
        ["11", "Known limitations, unverified dimensions, and engineer actions"],
        ["12", "Final mechanical engineering report"],
    ]
    story.append(table(toc_rows, [18 * mm, 144 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(P("Drawing index", "H2"))
    draw_rows = [["No.", "Drawing"]]
    for no, title in [
        ("GA-001", "General assembly - isometric"),
        ("TV-002", "Top view - component layout"),
        ("BV-003", "Bottom view - mounting features"),
        ("FV-004", "Front view - USB service cover"),
        ("RS-005", "Rear view - cable entry"),
        ("LS-006", "Left side - internal height view"),
        ("RS-007", "Right side - socket / PSU / relay"),
        ("SA-008", "Section A-A - Y=60"),
        ("SB-009", "Section B-B - X=196.25"),
        ("EX-010", "Exploded assembly"),
        ("PM-011", "PCB mounting detail"),
        ("OD-012", "OLED mounting detail - deferred"),
        ("CE-013", "Cable entry detail"),
        ("FL-014", "Fastener location map"),
        ("CM-015", "Clearance and keepout map"),
        ("CS-016", "Coordinate master sheet"),
    ]:
        draw_rows.append([no, title])
    story.append(table(draw_rows, [22 * mm, 140 * mm]))
    story.append(PageBreak())

    # ---------------- Source audit ----------------
    story.append(H1("3. Source Audit and Design Basis"))
    story.append(P("The audit identified the following source hierarchy. Conflicts are recorded; the "
                   "mechanical CAD and BOM_FIT_VERIFICATION are used for placement, while procurement "
                   "quantities remain open where they conflict."))
    rows = [
        ["Source", "Revision / value", "Status", "Use in this document"],
        ["hardware/mechanical/parameters.yaml", "MECH_R2_2026-11-27", "DESIGN_DEFINED / ESTIMATED", "Primary parametric dimensions"],
        ["hardware/mechanical/source/enclosure.py", "MECH_R2", "DESIGN_DEFINED", "Enclosure, lid, gasket, covers, key, plunger"],
        ["hardware/mechanical/source/components.py", "MECH_R2", "ESTIMATED envelopes", "Module placement and AABB fit"],
        ["hardware/mechanical/BOM_FIT_VERIFICATION.md", "2026-11-27", "PROTOTYPE_ONLY", "Fit findings and hardware count"],
        ["hardware/mechanical/COMPONENT_DIMENSION_RESEARCH.md", "2026-11-27", "MIXED / ESTIMATED", "Dimension provenance"],
        ["bom/BOM_MASTER.csv", "REV_D_CORE_ONLY", "PROVISIONAL", "Actual component scope"],
        ["bom/BOM_MECHANICAL.csv", "REV_D", "PARTIAL / BLOCKED", "Procurement conflict source"],
        ["PRD.md", "REV_D_CORE_ONLY", "REFERENCE", "Product scope; OLED/UI deferred"],
    ]
    story.append(table(rows, [52 * mm, 36 * mm, 30 * mm, 44 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(P("<b>Conflict 1 - insert quantity.</b> BOM_MECHANICAL.csv lists 4 M3 inserts; "
                   "parameters.yaml and BOM_FIT_VERIFICATION require 10 (4 lid + 4 carrier + 2 USB cover). "
                   "This document uses 10 for placement. Procurement must reconcile before buying."))
    story.append(P("<b>Conflict 2 - enclosure.</b> BOM_MECHANICAL.csv lists a 220 x 120 x 70 ABS/IP65 "
                   "junction box as BLOCKED. The CAD is a 3D-printed prototype. The printed enclosure is "
                   "not a certified electrical enclosure and is not a drop-in equivalent."))
    story.append(P("<b>Conflict 3 - standoffs.</b> BOM_MECHANICAL.csv lists M3 nylon standoffs; the CAD "
                   "uses direct M3 heat-set inserts plus 1 mm printed spacers. The CAD/BOM_FIT stack is used here."))
    story.append(P("<b>Conflict 4 - size target.</b> The generic prompt suggests 10-15 cm length. The actual "
                   "socket + PZEM + PSU + relay + clearances require 220 mm. The 150 x 100 and 180 x 120 "
                   "variants were rejected in the existing study; 220 x 120 x 70 is the current confirmed target."))
    story.append(PageBreak())

    # ---------------- Coordinate system ----------------
    story.append(H1("4. Coordinate System, Datums, and Reading the Drawings"))
    story.append(P("All coordinates in this document are global millimetres. The origin (0,0,0) is the "
                   "left-bottom-front outer corner of the enclosure, viewed from the front."))
    rows = [
        ["Axis / datum", "Definition", "Positive direction"],
        ["X", "Left outer face = 0", "Left to right; right outer face = 220"],
        ["Y", "Front outer face = 0", "Front to rear; rear outer face = 120"],
        ["Z", "Bottom outer face = 0", "Bottom to top; lid top = 70"],
        ["Datum A", "Bottom outer plane", "Z = 0"],
        ["Datum B", "Left outer plane", "X = 0"],
        ["Datum C", "Front outer plane", "Y = 0"],
    ]
    story.append(table(rows, [30 * mm, 70 * mm, 62 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(P("The CadQuery source uses a centred system: x_cad in [-110,+110], y_cad in [-60,+60], "
                   "z_cad in [0,70]. The transform is X = x_cad + 110; Y = y_cad + 60; Z = z_cad. "
                   "All tables and drawings use the global system."))
    story.append(P("Rotation convention: Rx, Ry, Rz are right-handed rotations about the global axes. "
                   "The current module envelopes are axis-aligned; no module is rotated in the current "
                   "mechanical model. The socket is a round can on the right wall; its axis is X."))
    story.append(P("Dimensions are in mm. Do not scale from the PDF. Use the stated dimensions and the "
                   "coordinate CSV/JSON for inspection. Drawings are third-angle projection unless noted."))
    story.append(PageBreak())

    # ---------------- Enclosure spec ----------------
    story.append(H1("5. Enclosure Specification"))
    rows = [
        ["Parameter", "Value", "Status", "Source"],
        ["Outer envelope", "220 x 120 x 70 mm", "DESIGN_DEFINED", "parameters.yaml"],
        ["Body height / lid height", "60 / 10 mm", "DESIGN_DEFINED", "parameters.yaml"],
        ["Wall thickness", "2.5 mm", "DESIGN_DEFINED", "parameters.yaml"],
        ["Corner radius", "4 mm", "DESIGN_DEFINED", "parameters.yaml"],
        ["Carrier PCB", "100 x 70 x 1.6 mm; bottom Z=8.0", "DESIGN_DEFINED", "parameters.yaml"],
        ["Lid joint", "Z=60; gasket 3.0 x 1.0 mm in 3.2 x 0.6 groove", "DESIGN_DEFINED", "parameters.yaml"],
        ["Socket", "DV DSMS-2P-16A; 45.4 can x 45 deep; 50x50 flange; 38x38 fixing", "ESTIMATED", "research 2.1"],
        ["Cable gland", "M16, 5-10 mm cable; boss 22 x 4; thread 16.3", "DATASHEET", "KSS AG-16"],
        ["PE stud", "M4 through-floor; 12 boss; 9 x 2.5 counterbore", "DESIGN_DEFINED", "parameters.yaml"],
        ["Material", "ABS/PC FR UL94 V-0 target", "BLOCKED", "not selected/verified"],
        ["Manufacturing", "FDM prototype; 300 x 300 mm bed assumed", "PROVISIONAL", "parameters.yaml"],
    ]
    story.append(table(rows, [48 * mm, 74 * mm, 24 * mm, 32 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(warn("The printed enclosure is a mechanical prototype. It is not a certified electrical "
                      "enclosure. Material flame rating, impact, IP, thermal, creepage, and PE fault "
                      "performance are unverified."))
    story.append(PageBreak())

    # ---------------- Drawing pages ----------------
    story.append(H1("6. General Assembly and Orthographic Views"))
    story.append(P("The following 16 sheets are A3 landscape engineering drawings generated from the "
                   "parametric CAD data. Each sheet has its own title block, revision, scale, and status. "
                   "Read the drawing with the coordinate table; do not scale dimensions from the page."))
    story.append(P("Sheet order: GA-001 general assembly; TV-002 top; BV-003 bottom; FV-004 front; "
                   "RS-005 rear; LS-006 left; RS-007 right; SA-008 section A-A; SB-009 section B-B; "
                   "EX-010 exploded; PM-011 PCB; OD-012 OLED deferred; CE-013 cable entry; FL-014 fasteners; "
                   "CM-015 clearance; CS-016 coordinate master."))
    story += drawing_block("GA-001", "GA-001_GENERAL_ASSEMBLY.svg", "General Assembly - Isometric")
    story += drawing_block("TV-002", "TV-002_TOP_VIEW.svg", "Top View - Component Layout")
    story += drawing_block("BV-003", "BV-003_BOTTOM_VIEW.svg", "Bottom View - Mounting Features")
    story += drawing_block("FV-004", "FV-004_FRONT_VIEW.svg", "Front View - USB Service Cover")
    story += drawing_block("RS-005", "RS-005_REAR_VIEW.svg", "Rear View - Cable Entry")
    story += drawing_block("LS-006", "LS-006_LEFT_SIDE.svg", "Left Side - Internal Height View")
    story += drawing_block("RS-007", "RS-007_RIGHT_SIDE.svg", "Right Side - Socket / PSU / Relay")
    story += drawing_block("SA-008", "SA-008_SECTION_AA.svg", "Section A-A - Y=60")
    story += drawing_block("SB-009", "SB-009_SECTION_BB.svg", "Section B-B - X=196.25")
    story += drawing_block("EX-010", "EX-010_EXPLODED.svg", "Exploded Assembly")
    story += drawing_block("PM-011", "PM-011_PCB_MOUNTING.svg", "PCB Mounting Detail")
    story += drawing_block("OD-012", "OD-012_OLED_DEFERRED.svg", "OLED Mounting Detail - Deferred")
    story += drawing_block("CE-013", "CE-013_CABLE_ENTRY.svg", "Cable Entry Detail")
    story += drawing_block("FL-014", "FL-014_FASTENERS.svg", "Fastener Location Map")
    story += drawing_block("CM-015", "CM-015_CLEARANCE.svg", "Clearance & Keepout Map")
    story += drawing_block("CS-016", "CS-016_COORDINATE_MASTER.svg", "Coordinate Master Sheet")
    story.append(NextPageTemplate("A4"))
    story.append(PageBreak())

    # ---------------- Component placement tables ----------------
    story.append(H1("7. Component Placement Tables"))
    story.append(P("All values are global mm. Status codes: DESIGN_DEFINED = parametric design value; "
                   "DATASHEET = vendor drawing; ESTIMATED = approximate envelope; UNVERIFIED/BLOCKED = "
                   "not ready for fabrication. Qty is per unit."))
    rows = [["ID", "Name", "X", "Y", "Z", "Size X x Y x Z", "Domain", "Status"]]
    for c in md.COMPONENTS:
        rows.append([c["id"], c["name"], f"{c['center_global_mm'][0]:.1f}",
                     f"{c['center_global_mm'][1]:.1f}", f"{c['center_global_mm'][2]:.1f}",
                     f"{c['size_mm'][0]:.1f} x {c['size_mm'][1]:.1f} x {c['size_mm'][2]:.1f}",
                     c["domain"], c["status"]])
    story.append(table(rows, [18 * mm, 52 * mm, 11 * mm, 11 * mm, 11 * mm, 26 * mm, 14 * mm, 31 * mm]))
    story.append(Spacer(1, 2 * mm))
    story.append(P("Bounding boxes and rotations are in component_placement.csv/json. The socket and "
                   "the PZEM/PSU/relay envelopes are approximate; measure the purchased samples.", "Note"))
    story.append(PageBreak())

    # Mounting holes
    story.append(H2("7.1 Mounting Holes and Features"))
    rows = [["ID", "Feature", "X", "Y", "Z", "Dia", "Depth", "Type", "Fastener", "Status"]]
    for h in md.HOLES:
        rows.append([h["id"], h["feature"], f"{h['x']:.1f}", f"{h['y']:.1f}", f"{h['z']:.1f}",
                     f"{h['diameter_mm']:.1f}", f"{h['depth_mm']:.1f}", h["type"], h["fastener"], h["status"]])
    story.append(table(rows, [16 * mm, 34 * mm, 11 * mm, 11 * mm, 11 * mm, 9 * mm, 10 * mm, 20 * mm, 18 * mm, 24 * mm]))
    story.append(PageBreak())

    # Fasteners
    story.append(H2("7.2 Fastener Schedule"))
    rows = [["ID", "Description", "Size", "Qty", "Locations", "Status"]]
    for f in md.FASTENERS:
        rows.append([f["id"], f["description"], f["size"], f["qty"], f["locations"], f["status"]])
    story.append(table(rows, [14 * mm, 55 * mm, 20 * mm, 10 * mm, 55 * mm, 20 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(warn("Insert quantity conflict: BOM_MECHANICAL.csv says 4; the design uses 10. "
                      "Procurement must reconcile. PE hardware is BLOCKED pending continuity/fault review."))
    story.append(PageBreak())

    # Clearance table
    story.append(H2("7.3 Clearance and Collision Report (Coarse AABB)"))
    story.append(P("This is a coarse axis-aligned bounding-box check, not electrical clearance or creepage. "
                   "EXEMPT_INTENDED_CONTACT means the pair is intended to touch or the envelope is lumped. "
                   "MARGINAL/REVIEW items require measurement and engineering review."))
    clear, known = md.compute_clearances()
    rows = [["A", "B", "Min AABB (mm)", "Verdict", "Note"]]
    for r in clear + known:
        rows.append([r["a"], r["b"], f"{r['min_aabb_mm']:.2f}", r["verdict"], r.get("note", "")])
    story.append(table(rows, [24 * mm, 26 * mm, 24 * mm, 38 * mm, 50 * mm]))
    story.append(PageBreak())

    # Dimension sources
    story.append(H2("7.4 Dimension Source Register"))
    rows = [["Parameter", "Value", "Unit", "Source", "Status", "Note"]]
    for d in md.DIMENSION_SOURCES:
        rows.append([d["parameter"], d["value"], d["unit"], d["source"], d["status"], d["note"]])
    story.append(table(rows, [36 * mm, 22 * mm, 9 * mm, 34 * mm, 22 * mm, 51 * mm]))
    story.append(PageBreak())

    # ---------------- Assembly procedure ----------------
    story.append(H1("8. Assembly Procedure"))
    story.append(warn("Mains work is restricted to competent personnel with a lab procedure. "
                      "The mechanical steps below are zero-volt assembly steps. Do not energize."))
    steps = [
        ("1", "Incoming inspection", "Measure the socket can diameter/depth, flange thickness, relay height, "
         "PZEM hole spacing, BLX-A height/cover swing, gland thread, gasket thickness, and PCB outline. "
         "Record actual values and update parameters.yaml before printing the final body."),
        ("2", "Print the socket test coupon", "Use the 46.0 mm bore, 50 x 50 flange recess, 38 x 38 M4 pattern, "
         "one M3 insert hole, and one M3 pilot. Verify the purchased socket fits before printing the body."),
        ("3", "Print body, lid, and parts", "Print body, lid, gasket (or cut 1 mm silicone sheet), USB cover, "
         "DevKit key, button plunger, RGB light pipe, relay shelf, PZEM/PSU brackets, and four M3 spacers. "
         "Record the print orientation and measured dimensions."),
        ("4", "Install heat-set inserts", "Install 10 x M3x5 inserts: 4 lid, 4 carrier, 2 USB cover. "
         "Keep the insert flush and do not melt through the boss. Verify insert depth 5.5 mm."),
        ("5", "Install PE stud", "Insert the M4 screw from below through the 9 x 2.5 counterbore, add the "
         "silicone sealing washer, ring terminal, star washer, and M4 nut inside. PE must not be switched "
         "or fused. Continuity/fault current is UNVERIFIED."),
        ("6", "Mount the carrier PCB", "Place the four 1 mm spacers on the carrier bosses. Lower the PCB "
         "with the USB end toward the front USB opening. Install 4 x M3x8 through the PCB into the inserts. "
         "Do not overtighten; the spacer prevents bottoming."),
        ("7", "Mount PZEM and PSU", "Attach the PZEM bracket and PSU bracket with 4 x M3x8 and 3 x M3x8 "
         "respectively. Keep the mains side right of the barrier. Route the CT cable away from the SELV side."),
        ("8", "Mount the relay shelf", "Install the L-shelf with 2 x M3x8 at Z=44. Fit the relay module and "
         "retain it with four 2.5 x 100 mm cable ties through the 3 x 8 mm slots. The relay top is at Z=55.5; "
         "the lid underside is Z=60."),
        ("9", "Mount the socket", "Insert the DV socket can through the 46.0 mm cutout from the right wall. "
         "Seat the 50 x 50 flange in the 0.8 mm recess. Install 4 x M4x16 at 38 x 38 into the 12 mm bosses. "
         "Verify the can does not hit the rear wall (current nominal clearance 0.3 mm)."),
        ("10", "Install the cable gland", "Install the M16 gland in the back-wall boss. Verify the cable "
         "outer diameter is 5-10 mm. Provide strain relief; the cable must not load the PCB or terminals."),
        ("11", "Install the DevKit key", "Attach the left-wall L-key with 2 x M3x8. The arm at Z=20-23 sits "
         "above the antenna end. A correctly oriented DevKit clears; a reversed board brings the USB-C "
         "bodies into the arm. Verify before power."),
        ("12", "Install button and RGB pipe", "Fit the printed plunger in the 16/6.4 mm lid guide boss. "
         "Fit the 5.8 mm light pipe in the 6 mm lid port if used. Verify the plunger moves freely and the "
         "pipe does not touch the LED."),
        ("13", "Fit gasket and lid", "Place the 3.0 x 1.0 mm gasket in the 3.2 x 0.6 mm groove. Lower the lid. "
         "Install 4 x M3x16 counterbored screws. Tighten evenly; target 0.4 mm gasket compression. "
         "Leak/IP performance is UNVERIFIED."),
        ("14", "Inspection", "Complete the checklist in Section 9. Verify no wire is pinched, no screw "
         "penetrates a conductor, the PE path is continuous, and the lid does not contact the relay or "
         "the button plunger binds."),
    ]
    for n, title, text in steps:
        story.append(H2(f"Step {n} - {title}"))
        story.append(P(text))
        story.append(P("<b>Acceptance:</b> the step is complete only when the stated measurement/visual check "
                       "is recorded. <b>Common error:</b> forcing a screw or connector; stop and measure.", "Small"))
    story.append(PageBreak())

    # ---------------- Inspection ----------------
    story.append(H1("9. Inspection and Quality Control"))
    checks = [
        ("3D print dimensions", "Measure outer 220 x 120 x 70; wall 2.5; lid fit; no warp > 0.5 mm."),
        ("Lid screw pattern", "200 x 100 mm; 4 x 4.2 inserts; counterbore 6.5 x 1.8."),
        ("Carrier pattern", "93 x 63 mm; 4 x 4.2 inserts; PCB 100 x 70 x 1.6 fits."),
        ("PZEM pattern", "23 x 65 mm; 4 x 2.5 pilots; measure actual PZEM."),
        ("PSU pattern", "44 x 39 mm; 3 x 2.5 pilots; board 50 x 65 fits."),
        ("Socket", "46.0 cutout; 50 x 50 flange; 38 x 38 M4; can clear rear wall."),
        ("Cable gland", "16.3 thread; 22 boss; cable 5-10 mm; strain relief."),
        ("PE", "M4 through-floor; ring/star/nut; continuity and fault current UNVERIFIED."),
        ("Clearance", "No unintended AABB overlap; socket/rear 0.3; shelf/socket 0.8; PSU/shelf UNVERIFIED."),
        ("Service access", "USB cover removable; fuse shelf removable; relay ties accessible."),
        ("Label", "PROTOTYPE - NOT FOR USE; no CE/SNI/UL mark; rating BLOCKED."),
        ("Safety", "No mains energization until competent review and lab tests."),
    ]
    rows = [["#", "Check", "Acceptance / note"]]
    for i, (a, b) in enumerate(checks, 1):
        rows.append([str(i), a, b])
    story.append(table(rows, [8 * mm, 40 * mm, 114 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(warn("A digital PASS in this document is not a physical PASS. The acceptance report must "
                      "record actual measurements, instrument IDs, and inspector initials."))
    story.append(PageBreak())

    # ---------------- BOM / appendices ----------------
    story.append(H1("10. Mechanical BOM (Actual CORE_ONLY Scope)"))
    rows = [["Item", "Description", "Qty", "Status / note"]]
    bom = [
        ("ENC1", "3D printed body 220 x 120 x 60, ABS/PC FR target", "1", "PROTOTYPE; material BLOCKED"),
        ("LID1", "3D printed lid 220 x 120 x 10", "1", "PROTOTYPE"),
        ("GSK1", "Silicone gasket 218 x 118 x 1.0", "1", "cut sheet; leak UNVERIFIED"),
        ("USBC1", "USB cover 40 x 26 x 3 + lip", "1", "PROTOTYPE"),
        ("KEY1", "DevKit reverse-insertion key", "1", "PROTOTYPE"),
        ("PLG1", "Button plunger 56.9 mm", "1", "PROTOTYPE"),
        ("RGBP1", "RGB light pipe 5.8 x 47", "1", "optional; optical UNVERIFIED"),
        ("SHELF1", "Relay L-shelf 56 x 60.5 x 3", "1", "PROTOTYPE"),
        ("BRK1/2", "PZEM/PSU brackets", "2", "PROTOTYPE"),
        ("SP1-4", "M3 x 1.0 carrier spacers", "4", "PROTOTYPE"),
        ("FST-01", "M3x16 lid screws", "4", "PROVISIONAL"),
        ("FST-02", "M3x8 module screws", "17", "PROVISIONAL"),
        ("FST-03", "M3x5 heat-set inserts", "10", "conflict: BOM says 4"),
        ("FST-04", "M4x16 socket screws", "4", "PROVISIONAL"),
        ("FST-05", "M4x12 PE screw/nut/washer/ring", "1 set", "BLOCKED"),
        ("FST-07", "M16 cable gland 5-10 mm", "1", "PROVISIONAL"),
        ("FST-08", "2.5 x 100 cable ties", "4", "PROVISIONAL"),
    ]
    for b in bom:
        rows.append(list(b))
    story.append(table(rows, [18 * mm, 70 * mm, 14 * mm, 60 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(P("This is the mechanical BOM only. The electrical BOM is in bom/BOM_MASTER.csv. "
                   "The OLED, RTC, external RGB, HLW8012, HLK-10M05, ISO7742, and internal NTC are not "
                   "fitted in REV_D_CORE_ONLY.", "Note"))
    story.append(PageBreak())

    story.append(H1("11. Known Limitations, Unverified Dimensions, and Engineer Actions"))
    story.append(P("<b>Unverified / estimated dimensions:</b> socket can depth/flange thickness; relay "
                   "body height/terminal position; PZEM V4 batch and hole spacing; BLX-A holder height and "
                   "cover swing; M16 gland thread/nut; gasket compression/leak; material flame rating; "
                   "thermal rise; creepage/clearance; PE continuity/fault current; hipot/leakage."))
    story.append(P("<b>Marginal clearances:</b> socket can to rear wall 0.3 mm; relay shelf to socket 0.8 mm; "
                   "PSU envelope to relay shelf overlap (lumped 30 mm envelope, UNVERIFIED); relay shelf to "
                   "BLX-A 4.4 mm with fuse service requiring shelf removal."))
    story.append(P("<b>Conflict:</b> BOM_MECHANICAL.csv lists 4 inserts and a purchased ABS enclosure; the "
                   "CAD uses 10 inserts and a printed prototype. Procurement and engineering must reconcile."))
    story.append(P("<b>Deferred scope:</b> OLED (DS1), RTC (U5), external WS2812B (LED1), and their connectors "
                   "are deferred. No OLED opening, bracket, window, or coordinate exists in MECH_R2. Do not "
                   "infer one from the generic prompt."))
    story.append(P("<b>Engineer actions before print:</b> measure every purchased module; update "
                   "parameters.yaml/components.py; rerun the fit/collision script; print the socket coupon; "
                   "verify the PE path and gasket; review material/flame/thermal; then reissue this document."))
    story.append(Spacer(1, 4 * mm))
    story.append(warn("Status: PROVISIONAL - MEASUREMENT REQUIRED. Not READY_FOR_FABRICATION. "
                      "Not READY_FOR_MAINS_OPERATION. Safety HOLD remains."))
    story.append(PageBreak())

    story.append(H1("12. Final Mechanical Engineering Report"))
    story.append(P("The digital package contains 16 A3 drawing sheets, a 21-row component placement table, "
                   "32 mounting/feature holes, 9 fastener lines, 105 AABB clearance pairs plus 5 known "
                   "clearances, and the full dimension source register. The CAD source and STEP/STL exports "
                   "are included in the output tree."))
    rows = [
        ["Gate", "Result", "Evidence"],
        ["CAD source runs", "PASS", "CadQuery 2.8.0; body/lid/parts exported"],
        ["Enclosure solid", "PASS (digital)", "watertight per BOM_FIT_VERIFICATION; physical print unverified"],
        ["Component count", "PASS", "21 placement entries (13 functional + brackets/enclosure parts)"],
        ["Mounting holes", "PASS (digital)", "32 entries; coordinates generated from parameters"],
        ["Collision check", "PASS WITH NOTES", "0 unintended AABB penetration; 3 MARGINAL, 4 REVIEW"],
        ["Drawings", "PASS (digital)", "16 A3 sheets generated"],
        ["PDF", "PASS (digital)", "this document; vector drawings, A4/A3"],
        ["Measured samples", "BLOCKED", "socket/relay/PZEM/BLX-A/gland/gasket not measured"],
        ["Material/flame/thermal", "UNVERIFIED", "no material test or thermal test"],
        ["PE/hipot/leakage", "BLOCKED", "competent-person lab testing required"],
    ]
    story.append(table(rows, [40 * mm, 40 * mm, 82 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(P("Read first: this PDF, then the 16 drawing sheets in 05_TECHNICAL_DRAWINGS, then "
                   "06_COORDINATE_TABLES/component_placement.csv and mounting_holes.csv. The engineer "
                   "handoff and measurement request are in 11_ENGINEER_HANDOFF/.", "Small"))
    story.append(PageBreak())

    doc.build(story)
    print("wrote", PDF)
    print("pages", doc.page)
    return PDF


if __name__ == "__main__":
    build()
