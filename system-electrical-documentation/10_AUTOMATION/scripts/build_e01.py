"""E01 corrected system block/wiring schematic: MOV shunt, not series."""
from pathlib import Path
import shutil
from drawing_lib import Sheet, PAGE

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
PDF = DOC / "02_ENGINEERING_SCHEMATICS" / "PDF"
SVG = DOC / "02_ENGINEERING_SCHEMATICS" / "SVG"
PNG = DOC / "02_ENGINEERING_SCHEMATICS" / "PNG"


def e01():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "SMART-PLUG-V2 — COMPLETE SYSTEM ELECTRICAL SCHEMATIC", 5.0, "start", True)
    s.text(18, 31, "REV_D_CORE_ONLY / DOC-A — reconstructed from PCB, firmware, BOM and harness evidence", 2.6)
    s.text(18, 37, "MAINS DOMAIN — 230 VAC — NOT A SAFETY APPROVAL — QUALIFIED ENGINEERING REVIEW REQUIRED", 2.6, color="#800000", bold=True)

    def block(x, y, w, h, name, sub=""):
        s.rect(x, y, w, h, width=0.4, fill="#f7f7f7")
        s.text(x + w / 2, y + h / 2 - 2, name, 2.6, "middle", True)
        if sub:
            s.text(x + w / 2, y + h / 2 + 4, sub, 1.9, "middle")

    # mains row
    block(30, 60, 50, 30, "P1", "Type F plug L/N/PE")
    block(110, 60, 60, 30, "TB1", "KF129-2P 25A")
    block(200, 60, 50, 30, "F1", "6.3A fuse")
    block(280, 60, 50, 30, "TF1", "TCO 96C")
    block(360, 60, 50, 30, "TB2", "KF129-2P 25A")
    block(440, 60, 55, 30, "K1", "2CH relay module")
    # MOV shunt below F1
    block(200, 125, 50, 30, "MOV1", "10D271K (shunt L-N)")

    # L path
    for a, b in [((80, 75), (110, 75)), ((170, 75), (200, 75)), ((250, 75), (280, 75)),
                 ((330, 75), (360, 75)), ((410, 75), (440, 75))]:
        s.wire([a, b])
    s.wire([(495, 75), (515, 75)])
    s.text(95, 71, "L_IN", 1.9, "middle", color="#000080")
    s.text(185, 71, "L_IN", 1.9, "middle", color="#000080")
    s.text(265, 71, "L_FUSED", 1.9, "middle", color="#000080")
    s.text(345, 71, "L_LOAD", 1.9, "middle", color="#000080")
    s.text(425, 71, "L_LOAD", 1.9, "middle", color="#000080")
    s.text(505, 71, "LOAD_L", 1.9, "middle", color="#000080")

    # N bus (below mains row, above MOV)
    s.wire([(80, 82), (80, 105), (470, 105)])
    s.wire([(385, 82), (385, 105)])
    s.junction(385, 105)
    s.wire([(470, 82), (470, 105)])
    s.text(120, 102, "N_MAINS", 1.9, "start", color="#000080")
    s.text(390, 102, "N_MAINS", 1.9, "start", color="#000080")

    # MOV shunt: L_FUSED node -> MOV top; MOV bottom -> N bus (route left)
    s.wire([(265, 75), (265, 125)])
    s.junction(265, 75)
    s.wire([(225, 155), (225, 165), (180, 165), (180, 105)])
    s.junction(180, 105)
    s.text(230, 121, "MOV clamps L-N", 1.8, "start", color="#333333")

    # PE path
    block(30, 120, 60, 35, "PE1", "Chassis PE stud")
    block(110, 120, 60, 35, "X1", "Type F socket")
    s.wire([(55, 90), (55, 120)])
    s.wire([(60, 137), (110, 137)])
    s.text(75, 117, "PE", 2.0, "start", color="#006000", bold=True)
    s.text(240, 167, "PE — never switched or fused", 2.0, "start", color="#006000")

    # DC path
    block(200, 200, 70, 45, "PS1", "HLK-5M05 5V 1A")
    block(300, 200, 60, 35, "F2", "1.0A PTC")
    block(380, 200, 60, 35, "D1/C1/C2", "+5V TVS/bulk")
    block(460, 200, 50, 35, "J5/J6/J7", "5V outputs")
    s.wire([(270, 222), (300, 222)])
    s.wire([(360, 222), (380, 222)])
    s.wire([(440, 222), (460, 222)])
    s.text(285, 218, "+5V_PRE", 1.9, "middle", color="#000080")
    s.text(370, 218, "+5V", 1.9, "middle", color="#000080")
    s.wire([(235, 200), (235, 190), (75, 190), (75, 230), (40, 230), (40, 280)])
    s.text(80, 187, "+5V to carrier J8", 1.8, "start", color="#000080")
    s.text(80, 245, "+5V to relay J6 / PZEM J7", 1.8, "start", color="#000080")

    # control / signal blocks
    block(30, 280, 90, 55, "CARRIER", "SELV 100x70")
    block(150, 280, 90, 55, "U1 ESP32-S3", "DevKitC-1 v1.0")
    block(270, 280, 70, 45, "U9", "74HCT125 + divider")
    block(360, 280, 80, 55, "U2 PZEM-004T", "V4 + 100A CT")
    block(460, 280, 60, 45, "K1 contacts", "L/N switching")
    block(30, 350, 70, 35, "SW1", "Button GPIO5")
    block(120, 350, 70, 35, "U10 DS18B20", "GPIO11")

    s.wire([(75, 280), (75, 260), (30, 260), (30, 255)])
    s.text(80, 276, "GPIO5 BUTTON", 1.7, "start", color="#000080")
    s.wire([(120, 280), (120, 270), (270, 270), (270, 280)])
    s.text(140, 267, "GPIO4 RELAY_CTRL -> R1/Q1 -> K1 IN1/IN2", 1.7, "start", color="#000080")
    s.wire([(240, 300), (270, 300)])
    s.text(242, 296, "PZEM UART 3V3/5V", 1.7, "start", color="#000080")
    s.wire([(340, 300), (360, 300)])
    s.wire([(440, 300), (460, 300)])
    s.text(445, 296, "TTL", 1.7, "start", color="#000080")
    s.text(465, 273, "LOAD_L / LOAD_N -> X1", 1.7, "start", color="#000080")
    s.text(115, 112, "X1 L/N <- K1 NO", 1.7, "start", color="#000080")
    s.wire([(360, 320), (360, 340), (460, 340)])
    s.text(370, 336, "L/N sense + CT", 1.7, "start", color="#000080")
    s.wire([(155, 350), (155, 335), (260, 335), (260, 325)])
    s.text(160, 346, "GPIO11 1-Wire (soldered wire)", 1.7, "start", color="#000080")

    s.text(18, 370, "NOTES", 2.4, "start", True)
    notes = [
        "1. System-level block/wiring schematic. Component-level PSU/carrier: E03/E04.",
        "2. Mains L/N/PE colours are proposed; physical harness colours and lengths are not verified.",
        "3. PE path is P1 PE -> chassis stud PE1 -> X1 PE. PE is not switched, fused or relayed.",
        "4. Relay module is active-LOW, two independent channels driven together, NOT a mechanically linked DPST.",
        "5. PZEM L/N sense is at TB2 (after fuse/MOV/TCO, before relay). CT clamps L only.",
        "6. Status: PROVISIONAL / ENGINEERING HOLD. Do not energize from mains. See E23.",
    ]
    for i, n in enumerate(notes):
        s.text(18, 378 + i * 5, n, 1.8)

    base = DOC / "10_AUTOMATION" / "tmp_drawings" / "E01_COMPLETE_SYSTEM_ELECTRICAL_SCHEMATIC"
    s.frame("COMPLETE SYSTEM ELECTRICAL SCHEMATIC", "E01", rev="A", status="PROVISIONAL / ENGINEERING HOLD",
            source="PCB netlist + firmware + harness", notes="")
    s.save(base)
    for ext, d in zip((".pdf", ".svg", ".png"), (PDF, SVG, PNG)):
        shutil.copy2(base.with_suffix(ext), d / ("E01_COMPLETE_SYSTEM_ELECTRICAL_SCHEMATIC" + ext))
    print("wrote E01")


if __name__ == "__main__":
    e01()
