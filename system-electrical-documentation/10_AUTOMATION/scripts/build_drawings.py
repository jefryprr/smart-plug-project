"""Generate the static engineering drawings E01-E24 (PDF/SVG/PNG)."""
from __future__ import annotations

import shutil
from pathlib import Path

from drawing_lib import Sheet, PAGE, iso_field

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
PDF = DOC / "02_ENGINEERING_SCHEMATICS" / "PDF"
SVG = DOC / "02_ENGINEERING_SCHEMATICS" / "SVG"
PNG = DOC / "02_ENGINEERING_SCHEMATICS" / "PNG"
WPDF = DOC / "03_WIRING_DIAGRAMS" / "PDF"
WSVG = DOC / "03_WIRING_DIAGRAMS" / "SVG"
WPNG = DOC / "03_WIRING_DIAGRAMS" / "PNG"
CPDF = DOC / "04_CONNECTOR_PINOUTS" / "PDF"
CSVG = DOC / "04_CONNECTOR_PINOUTS" / "SVG"
CPNG = DOC / "04_CONNECTOR_PINOUTS" / "PNG"
for d in (PDF, SVG, PNG, WPDF, WSVG, WPNG, CPDF, CSVG, CPNG):
    d.mkdir(parents=True, exist_ok=True)


def emit(sheet: Sheet, number: str, title: str, out="sch"):
    base = DOC / "10_AUTOMATION" / "tmp_drawings" / f"{number}_{title.replace(' ', '_')}"
    base.parent.mkdir(parents=True, exist_ok=True)
    sheet.frame(title, number, rev="A", status="PROVISIONAL / ENGINEERING HOLD",
                source="PCB netlist + firmware + harness design intent", notes="")
    sheet.save(base)
    if out == "wiring":
        dirs = (WPDF, WSVG, WPNG)
    elif out == "conn":
        dirs = (CPDF, CSVG, CPNG)
    else:
        dirs = (PDF, SVG, PNG)
    stem = f"{number}_{title.replace(' ', '_')}"
    for ext, d in zip((".pdf", ".svg", ".png"), dirs):
        shutil.copy2(base.with_suffix(ext), d / (stem + ext))
    return stem


def label(sheet, x, y, text, anchor="start", size=2.0, color="#000080"):
    sheet.text(x, y, text, size, anchor, color=color)


def stub(sheet, x, y, net, side="right", length=7, anchor=None):
    if side == "right":
        sheet.line(x, y, x + length, y, 0.3)
        label(sheet, x + length + 1, y + 0.7, net, "start")
    elif side == "left":
        sheet.line(x - length, y, x, y, 0.3)
        label(sheet, x - length - 1, y + 0.7, net, "end")
    elif side == "up":
        sheet.line(x, y, x, y - length, 0.3)
        label(sheet, x, y - length - 1.5, net, "middle")
    else:
        sheet.line(x, y, x, y + length, 0.3)
        label(sheet, x, y + length + 3, net, "middle")


# ---------------------------------------------------------------- E01
def e01():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "SMART-PLUG-V2 — COMPLETE SYSTEM ELECTRICAL SCHEMATIC", 5.0, "start", True)
    s.text(18, 31, "REV_D_CORE_ONLY / DOC-A — reconstructed from PCB, firmware, BOM and harness evidence", 2.6)
    s.text(18, 37, "MAINS DOMAIN — 230 VAC — NOT A SAFETY APPROVAL — QUALIFIED ENGINEERING REVIEW REQUIRED", 2.6, color="#800000", bold=True)

    # device blocks
    def block(x, y, w, h, name, sub="", fill="#f7f7f7"):
        s.rect(x, y, w, h, width=0.4, fill=fill)
        s.text(x + w / 2, y + h / 2 - 2, name, 2.6, "middle", True)
        if sub:
            s.text(x + w / 2, y + h / 2 + 4, sub, 2.0, "middle")

    block(30, 60, 50, 30, "P1", "Type F plug L/N/PE")
    block(110, 60, 60, 30, "TB1", "KF129-2P 25A")
    block(200, 60, 50, 30, "F1", "6.3A fuse")
    block(280, 60, 50, 30, "MOV1", "10D271K")
    block(360, 60, 50, 30, "TF1", "TCO 96C")
    block(440, 60, 50, 30, "TB2", "KF129-2P 25A")
    block(520, 60, 55, 30, "K1", "2CH relay module")
    block(30, 120, 60, 35, "PE1", "Chassis PE stud")
    block(110, 120, 60, 35, "X1", "Type F socket")
    block(200, 120, 70, 45, "PS1", "HLK-5M05 5V 1A")
    block(300, 120, 60, 35, "F2", "1.0A PTC")
    block(380, 120, 60, 35, "D1/C1/C2", "+5V TVS/bulk")
    block(460, 120, 50, 35, "J5/J6/J7", "5V outputs")
    block(30, 200, 90, 55, "CARRIER", "SELV 100x70")
    block(150, 200, 90, 55, "U1 ESP32-S3", "DevKitC-1 v1.0")
    block(270, 200, 70, 45, "U9", "74HCT125 + divider")
    block(360, 200, 80, 55, "U2 PZEM-004T", "V4 + 100A CT")
    block(460, 200, 60, 45, "K1 contacts", "L/N switching")
    block(460, 270, 60, 35, "X1 socket", "LOAD L/N/PE")
    block(30, 280, 70, 35, "SW1", "Button GPIO5")
    block(120, 280, 70, 35, "U10 DS18B20", "GPIO11")

    # main mains path
    s.wire([(80, 75), (110, 75)])
    s.wire([(170, 75), (200, 75)])
    s.wire([(250, 75), (280, 75)])
    s.wire([(330, 75), (360, 75)])
    s.wire([(410, 75), (440, 75)])
    s.wire([(490, 75), (520, 75)])
    s.wire([(575, 75), (575, 95), (460, 95), (460, 90)])
    for x, txt in [(95, "L_IN"), (185, "L_IN"), (265, "L_FUSED"), (345, "L_FUSED"), (425, "L_LOAD"), (505, "L_LOAD")]:
        s.text(x, 71, txt, 1.9, "middle", color="#000080")
    s.text(545, 63, "COM/NO", 1.8, "middle", color="#000080")

    # N path
    s.wire([(80, 82), (80, 105), (575, 105), (575, 90)])
    s.text(120, 102, "N_MAINS", 1.9, "start", color="#000080")

    # PE path
    s.wire([(55, 90), (55, 120)])
    s.wire([(60, 137), (110, 137)])
    s.wire([(170, 137), (200, 137), (200, 165), (460, 165), (460, 200)])
    s.text(75, 117, "PE", 2.0, "start", color="#006000", bold=True)
    s.text(240, 162, "PE — never switched or fused", 2.0, "start", color="#006000")

    # DC path
    s.wire([(270, 142), (300, 142)])
    s.wire([(360, 142), (380, 142)])
    s.wire([(440, 142), (460, 142)])
    s.text(285, 138, "+5V_PRE", 1.9, "middle", color="#000080")
    s.text(370, 138, "+5V", 1.9, "middle", color="#000080")
    s.wire([(235, 165), (235, 190), (75, 190), (75, 200)])
    s.wire([(75, 230), (40, 230), (40, 280)])
    s.text(80, 187, "+5V to carrier J8", 1.8, "start", color="#000080")
    s.text(80, 245, "+5V to relay J6 / PZEM J7", 1.8, "start", color="#000080")

    # control / signal
    s.wire([(120, 200), (120, 190), (270, 190), (270, 200)])
    s.text(140, 187, "GPIO4 RELAY_CTRL -> R1/Q1 -> K1 IN1/IN2", 1.8, "start", color="#000080")
    s.wire([(240, 230), (270, 230)])
    s.text(242, 226, "PZEM UART 3V3/5V", 1.7, "start", color="#000080")
    s.wire([(340, 230), (360, 230)])
    s.wire([(440, 220), (460, 220)])
    s.text(445, 216, "TTL", 1.7, "start", color="#000080")
    s.wire([(360, 245), (360, 270), (460, 270)])
    s.text(370, 266, "L/N sense + CT", 1.7, "start", color="#000080")
    s.wire([(80, 280), (80, 260), (30, 260), (30, 255)])
    s.text(85, 276, "GPIO5 BUTTON", 1.7, "start", color="#000080")
    s.wire([(155, 280), (155, 260), (260, 260), (260, 255)])
    s.text(160, 276, "GPIO11 1-Wire (soldered wire)", 1.7, "start", color="#000080")

    s.text(18, 340, "NOTES", 2.4, "start", True)
    notes = [
        "1. This is a system-level wiring/block schematic, not a component-level PSU or carrier schematic. See E03/E04.",
        "2. Mains L/N/PE colours are proposed; physical harness colours and lengths are not verified.",
        "3. PE path is P1 PE -> chassis stud PE1 -> X1 PE. PE is not switched, fused or relayed.",
        "4. Relay module is active-LOW, two independent channels driven together, NOT a mechanically linked DPST.",
        "5. PZEM L/N sense is at TB2 (after fuse/MOV/TCO, before relay). CT clamps L only.",
        "6. Status: PROVISIONAL / ENGINEERING HOLD. Do not energize from mains. See E23 for unresolved items.",
    ]
    for i, n in enumerate(notes):
        s.text(18, 348 + i * 6, n, 2.0)
    return emit(s, "E01", "COMPLETE_SYSTEM_ELECTRICAL_SCHEMATIC")


# ---------------------------------------------------------------- E03 PSU
def e03():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "PSU BOARD REV_D_CORE_ONLY — COMPONENT SCHEMATIC", 4.6, "start", True)
    s.text(18, 31, "Reconstructed from hardware/kicad/psu_rev_d.kicad_pcb netlist. Not a native designer schematic.", 2.4)
    s.text(18, 37, "MAINS + SELV — 230 VAC — DO NOT ENERGIZE WITHOUT QUALIFIED REVIEW AND HIPOT/LEAKAGE TEST", 2.4, color="#800000", bold=True)

    # AC input terminal
    s.connector(55, 170, 20, 26, "TB1", "KF129-2P IN", [("1", "N", "N_MAINS"), ("2", "L", "L_IN")], side="R")
    # fuse F1
    s.fuse(115, 180, "F1", "6.3A 5x20", "F", horiz=True, length=16)
    # MOV
    s.mov(115, 240, "MOV1", "10D271K", horiz=False)
    # TCO
    s.fuse(185, 180, "TF1", "TCO 96C 10A", "T", horiz=True, length=16)
    # TB2
    s.connector(255, 170, 20, 26, "TB2", "KF129-2P OUT", [("1", "N", "N_MAINS"), ("2", "L", "L_LOAD")], side="R")
    # PS1
    s.ic(330, 150, 80, 60, "PS1", "HLK-5M05 5V 1A",
         pins_left=[("1", "AC(N)"), ("2", "AC(L)")],
         pins_right=[("3", "-VO"), ("4", "+VO")], pin_len=8, title="HLK-5M05")
    # F2
    s.fuse(445, 200, "F2", "1.0A PTC", "F", horiz=True, length=14)
    # D1
    s.diode(445, 260, "D1", "SMBJ5.0A", tvS=True, horiz=False)
    # C1/C2
    s.capacitor(485, 225, "C1", "100uF 10V", horiz=False, polarized=True)
    s.capacitor(515, 225, "C2", "100nF", horiz=False)
    # outputs
    s.connector(540, 145, 18, 22, "J5", "OUT1 CARRIER", [("1", "+5V", "+5V"), ("2", "GND", "GND")], side="L")
    s.connector(540, 180, 18, 22, "J6", "OUT2 RELAY", [("1", "+5V", "+5V"), ("2", "GND", "GND")], side="L")
    s.connector(540, 215, 18, 22, "J7", "OUT3 PZEM", [("1", "+5V", "+5V"), ("2", "GND", "GND")], side="L")

    # L path: TB1.2 -> F1 -> node -> TF1 -> node -> TB2.2 / PS1.1
    s.wire([(75, 186), (107, 186)])
    s.wire([(123, 186), (177, 186)])
    s.wire([(193, 186), (220, 186)])
    s.junction(220, 186)
    s.wire([(220, 186), (255, 186)])
    s.wire([(220, 186), (220, 200), (330, 200)])
    s.text(80, 182, "L_IN", 2.0, "start", color="#000080")
    s.text(130, 182, "L_FUSED", 2.0, "start", color="#000080")
    s.text(225, 182, "L_LOAD", 2.0, "start", color="#000080")
    # MOV across L_FUSED / N_MAINS
    s.wire([(115, 225), (115, 220), (115, 186)])
    s.junction(115, 186)
    s.wire([(115, 255), (115, 285), (80, 285), (80, 196)])
    # N path
    s.wire([(75, 178), (75, 285)])
    s.wire([(75, 285), (450, 285)])
    s.junction(255, 285)
    s.wire([(255, 285), (255, 196)])
    s.wire([(330, 210), (330, 285)])
    s.junction(330, 285)
    s.text(340, 282, "N_MAINS", 2.0, "start", color="#000080")
    # PS1 GND / +5V_PRE
    s.wire([(410, 210), (430, 210)])
    s.wire([(410, 180), (430, 180), (437, 180), (437, 200)])
    s.wire([(437, 200), (453, 200)])
    s.junction(437, 200)
    s.wire([(437, 200), (437, 260), (445, 260)])
    s.wire([(437, 200), (485, 200)])
    s.wire([(485, 200), (515, 200)])
    s.wire([(485, 200), (540, 225)])
    s.wire([(515, 200), (540, 190)])
    s.wire([(485, 200), (540, 155)])
    s.text(415, 176, "+5V_PRE", 1.9, "start", color="#000080")
    s.text(455, 196, "+5V", 1.9, "start", color="#000080")
    # GND bus
    s.wire([(410, 240), (430, 240), (430, 300), (550, 300)])
    s.ground(430, 235, "GND")
    s.text(445, 297, "GND", 2.0, "start", color="#006000")
    # output connectors GND
    s.wire([(540, 160), (530, 160), (530, 300)])
    s.wire([(530, 300), (550, 300)])
    s.wire([(540, 195), (530, 195)])
    s.wire([(540, 230), (530, 230)])
    s.junction(530, 195)
    s.junction(530, 230)
    s.text(465, 145, "OUT1/2/3 share +5V/GND", 1.9, "start", color="#333333")

    # notes
    s.text(18, 340, "NOTES", 2.4, "start", True)
    notes = [
        "1. HLK-5M05 AC input is non-polarized. PCB maps L_LOAD to pin 1 (library name AC(N)) and N_MAINS to pin 2 (AC(L)). Verify module marking.",
        "2. F1 is a BLX-A holder with a 6.3 A time-lag fuse; continuous rating is derated to 6 A. A 10 A fuse is NOT acceptable.",
        "3. TF1 is a generic 96 C one-shot TCO, NOT SEFUSE SF96E. It is in the L path after MOV1.",
        "4. F2 is a 1.0 A PTC on the total 5 V output; D1 is SMBJ5.0A, cathode to +5V, anode to GND.",
        "5. J7 OUT3 is conditional on PZEM batch isolation/hipot/leakage (ADR-016).",
        "6. Creepage/clearance, hipot, leakage, thermal rise and PE continuity are NOT tested.",
    ]
    for i, n in enumerate(notes):
        s.text(18, 348 + i * 6, n, 2.0)
    return emit(s, "E03", "PSU_BOARD_SCHEMATIC")


# ---------------------------------------------------------------- E04 carrier
def e04():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "SELV CARRIER REV_D_CORE_ONLY — COMPONENT SCHEMATIC", 4.6, "start", True)
    s.text(18, 31, "Reconstructed from hardware/kicad/smartplug.kicad_pcb netlist + firmware GPIO map.", 2.4)
    s.text(18, 37, "SELV ONLY — NO MAINS ON THIS BOARD — 5 V FROM PSU J5 / JP1", 2.4, color="#004000", bold=True)

    # power input left
    s.connector(35, 130, 18, 22, "J8", "5V_IN", [("1", "+5V_IN", "+5V_IN"), ("2", "GND", "GND")], side="R")
    s.connector(80, 130, 18, 18, "JP1", "PSU/USB", [("1", "IN", "+5V_IN"), ("2", "OUT", "+5V")], side="R")
    s.capacitor(120, 155, "C1", "100uF", horiz=False, polarized=True)
    s.capacitor(145, 155, "C2", "100nF", horiz=False)
    # ESP32 sockets and module
    s.connector(60, 55, 18, 55, "J1A", "DevKit J1", [("1", "3V3", "+3V3"), ("2", "3V3", "+3V3"), ("4", "GPIO4", "RELAY_CTRL"),
                                                       ("5", "GPIO5", "BUTTON"), ("10", "GPIO17", "PZEM_TX_3V3"), ("11", "GPIO18", "PZEM_RX_3V3"),
                                                       ("17", "GPIO11", "DS18B20_DQ"), ("21", "5V", "+5V"), ("22", "GND", "GND")], side="R")
    s.ic(150, 45, 80, 70, "U1", "ESP32-S3 DevKitC-1 v1.0",
         pins_left=[("1", "3V3"), ("4", "GPIO4"), ("5", "GPIO5"), ("10", "GPIO17"), ("11", "GPIO18"), ("17", "GPIO11"), ("21", "5V"), ("22", "GND")],
         pins_right=[("23", "GND"), ("24", "GND"), ("44", "GND")], pin_len=6, title="ESP32-S3")
    s.connector(270, 55, 18, 55, "J1B", "DevKit J3", [("1", "GND", "GND"), ("21", "GND", "GND"), ("22", "GND", "GND")], side="L")
    # UART level shifter
    s.ic(150, 150, 60, 45, "U9", "74HCT125D",
         pins_left=[("1", "1OE#"), ("2", "1A"), ("3", "1Y"), ("4", "2OE#"), ("5", "2A"), ("6", "2Y"), ("7", "GND")],
         pins_right=[("8", "3Y"), ("9", "3A"), ("10", "3OE#"), ("11", "4Y"), ("12", "4A"), ("13", "4OE#"), ("14", "VCC")],
         pin_len=5, title="74HCT125")
    s.capacitor(230, 165, "C3", "100nF", horiz=False)
    # PZEM connector/divider
    s.connector(300, 150, 18, 30, "J2", "PZEM_TTL", [("2", "RX", "PZEM_RX_5V"), ("3", "TX", "PZEM_TX_5V"), ("4", "GND", "GND")], side="L")
    s.resistor(270, 190, "R4", "10k", horiz=True)
    s.resistor(270, 215, "R5", "20k", horiz=True)
    # Relay driver
    s.resistor(150, 230, "R1", "1k", horiz=True)
    s.resistor(190, 250, "R2", "100k", horiz=True)
    s.capacitor(230, 250, "C4", "100nF", horiz=True)
    s.mosfet(285, 240, "Q1", "AO3400A")
    s.connector(330, 230, 18, 26, "J3", "RELAY", [("2", "GND", "GND"), ("3", "IN1", "RELAY_IN"), ("4", "IN2", "RELAY_IN")], side="L")
    # Button
    s.resistor(80, 230, "R8", "10k", horiz=True)
    s.connector(125, 230, 18, 20, "J6", "BUTTON", [("1", "BTN", "BUTTON"), ("2", "GND", "GND")], side="R")
    # Test points
    for i, (x, y, name, net) in enumerate([(35, 270, "TP1", "+5V"), (35, 300, "TP2", "GND"), (330, 285, "TP4", "RELAY_GATE"), (80, 285, "TP5", "BUTTON")]):
        s.circle(x, y, 2.0, width=0.4)
        s.text(x, y - 4, name, 2.0, "middle", True)
        stub(s, x, y, net, "right", 8)

    # local wires
    s.wire([(53, 140), (80, 140)])
    s.wire([(98, 140), (110, 140), (110, 155)])
    s.wire([(110, 155), (120, 155)])
    s.wire([(120, 155), (145, 155)])
    s.wire([(145, 155), (160, 155), (160, 150)])
    s.text(60, 136, "+5V_IN", 1.8, "start", color="#000080")
    s.text(100, 136, "+5V", 1.8, "start", color="#000080")
    # ESP32 GPIO nets to UART/relay
    s.wire([(78, 75), (110, 75), (110, 115), (150, 115), (150, 150)])
    s.text(112, 72, "GPIO4 RELAY_CTRL", 1.7, "start", color="#000080")
    s.wire([(78, 82), (100, 82), (100, 195), (130, 195), (130, 230)])
    s.text(82, 79, "GPIO5 BUTTON", 1.7, "start", color="#000080")
    s.wire([(78, 95), (95, 95), (95, 135), (210, 135), (210, 150)])
    s.text(100, 92, "GPIO17/18 PZEM UART", 1.7, "start", color="#000080")
    s.wire([(78, 105), (88, 105), (88, 125), (225, 125), (225, 165)])
    s.text(92, 102, "GPIO11 DS18B20", 1.7, "start", color="#000080")
    # U9 to PZEM/divider
    s.wire([(210, 160), (240, 160), (240, 165), (270, 165)])
    s.wire([(270, 190), (300, 190)])
    s.wire([(270, 215), (300, 215)])
    s.text(242, 157, "1Y -> PZEM_RX_5V", 1.7, "start", color="#000080")
    s.text(272, 186, "PZEM_TX_5V", 1.7, "start", color="#000080")
    s.text(272, 211, "PZEM_RX_3V3", 1.7, "start", color="#000080")
    # relay chain
    s.wire([(130, 230), (142, 230)])
    s.wire([(158, 230), (170, 230), (170, 240), (274, 240)])
    s.wire([(170, 240), (170, 250), (182, 250)])
    s.wire([(198, 250), (220, 250)])
    s.wire([(230, 250), (274, 250)])
    s.junction(170, 240)
    s.wire([(296, 245), (330, 245)])
    s.text(175, 226, "RELAY_CTRL", 1.7, "start", color="#000080")
    s.text(180, 246, "RELAY_GATE", 1.7, "start", color="#000080")
    s.text(300, 241, "RELAY_IN", 1.7, "start", color="#000080")

    s.text(18, 340, "NOTES", 2.4, "start", True)
    notes = [
        "1. J1A/J1B are 1x22 sockets, 22.86 mm row spacing. U1 is the off-board DevKit; pin 17 is a soldered DS18B20 wire, not a PCB net.",
        "2. JP1 must be bridged for PSU operation and OPEN before USB service power. Do not connect USB with mains energized.",
        "3. U9 gate 1 only: 1OE#=GND, 1A=PZEM_TX_3V3, 1Y=PZEM_RX_5V. Unused inputs GND, outputs NC. C3 at VCC.",
        "4. Q1 pulls both J3.3/J3.4 low; relay module is active-LOW, two independent channels driven together, not a linked DPST.",
        "5. R8 10k pull-up; button to GND. TP1/TP2/TP4/TP5 are low-voltage test points only.",
        "6. GPIO48 onboard RGB is not a carrier net. GPIO19/20 native USB reserved. N16R8 GPIO26-37 unavailable.",
    ]
    for i, n in enumerate(notes):
        s.text(18, 348 + i * 6, n, 2.0)
    return emit(s, "E04", "CARRIER_BOARD_SCHEMATIC")


def main():
    print(e01())
    print(e03())
    print(e04())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
