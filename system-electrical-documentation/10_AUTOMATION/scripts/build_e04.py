"""E04 carrier schematic — clean spread layout with net-label stubs."""
from pathlib import Path
import shutil
from drawing_lib import Sheet, PAGE

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
PDF = DOC / "02_ENGINEERING_SCHEMATICS" / "PDF"
SVG = DOC / "02_ENGINEERING_SCHEMATICS" / "SVG"
PNG = DOC / "02_ENGINEERING_SCHEMATICS" / "PNG"


def stub(s, x, y, net, side="right", length=8):
    if side == "right":
        s.line(x, y, x + length, y, 0.3); s.text(x + length + 1, y + 0.7, net, 1.9, "start", color="#000080")
    elif side == "left":
        s.line(x - length, y, x, y, 0.3); s.text(x - length - 1, y + 0.7, net, 1.9, "end", color="#000080")
    elif side == "up":
        s.line(x, y, x, y - length, 0.3); s.text(x, y - length - 1.5, net, 1.9, "middle", color="#000080")
    else:
        s.line(x, y, x, y + length, 0.3); s.text(x, y + length + 3, net, 1.9, "middle", color="#000080")


def e04():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "SELV CARRIER REV_D_CORE_ONLY — COMPONENT SCHEMATIC", 4.6, "start", True)
    s.text(18, 31, "Reconstructed from hardware/kicad/smartplug.kicad_pcb netlist + firmware GPIO map. Not a native designer schematic.", 2.4)
    s.text(18, 37, "SELV ONLY — NO MAINS ON THIS BOARD — 5 V FROM PSU J5 / JP1", 2.4, color="#004000", bold=True)

    # --- ESP32 / sockets
    s.connector(35, 52, 22, 82, "J1A", "DevKit J1 socket",
                [("1", "3V3", "+3V3"), ("2", "3V3", "+3V3"), ("4", "GPIO4", "RELAY_CTRL"),
                 ("5", "GPIO5", "BUTTON"), ("10", "GPIO17", "PZEM_TX_3V3"), ("11", "GPIO18", "PZEM_RX_3V3"),
                 ("17", "GPIO11", "DS18B20_DQ"), ("21", "5V", "+5V"), ("22", "GND", "GND")], side="R")
    s.ic(115, 42, 100, 92, "U1", "ESP32-S3-DevKitC-1 v1.0",
         pins_left=[("1", "3V3"), ("4", "GPIO4"), ("5", "GPIO5"), ("10", "GPIO17"), ("11", "GPIO18"), ("17", "GPIO11"), ("21", "5V"), ("22", "GND")],
         pins_right=[("23", "GND"), ("24", "GND"), ("44", "GND")], pin_len=6, title="ESP32-S3")
    s.connector(250, 52, 22, 50, "J1B", "DevKit J3 socket",
                [("1", "GND", "GND"), ("21", "GND", "GND"), ("22", "GND", "GND")], side="L")

    # --- power input
    s.connector(35, 170, 20, 24, "J8", "5V_IN", [("1", "+5V_IN", "+5V_IN"), ("2", "GND", "GND")], side="R")
    s.connector(85, 170, 20, 20, "JP1", "PSU/USB", [("1", "IN", "+5V_IN"), ("2", "OUT", "+5V")], side="R")
    s.capacitor(140, 185, "C1", "100uF 10V", horiz=False, polarized=True)
    s.capacitor(165, 185, "C2", "100nF", horiz=False)
    s.wire([(55, 178), (85, 178)])
    s.wire([(105, 182), (120, 182), (120, 185)])
    s.wire([(120, 185), (140, 185)])
    s.wire([(140, 185), (165, 185)])
    s.text(60, 174, "+5V_IN", 1.8, "start", color="#000080")
    s.text(108, 178, "+5V", 1.8, "start", color="#000080")

    # --- UART level shifter
    s.ic(330, 60, 80, 58, "U9", "74HCT125D",
         pins_left=[("1", "1OE#"), ("2", "1A"), ("3", "1Y"), ("4", "2OE#"), ("5", "2A"), ("6", "2Y"), ("7", "GND")],
         pins_right=[("8", "3Y"), ("9", "3A"), ("10", "3OE#"), ("11", "4Y"), ("12", "4A"), ("13", "4OE#"), ("14", "VCC")],
         pin_len=5, title="74HCT125")
    s.capacitor(440, 95, "C3", "100nF", horiz=False)
    s.connector(500, 55, 22, 38, "J2", "PZEM_TTL",
                [("2", "RX", "PZEM_RX_5V"), ("3", "TX", "PZEM_TX_5V"), ("4", "GND", "GND")], side="L")
    s.resistor(430, 150, "R4", "10k", horiz=True)
    s.resistor(430, 175, "R5", "20k", horiz=True)
    s.line(414, 150, 422, 150, 0.3); s.text(412, 150.7, "PZEM_TX_5V", 1.8, "end", color="#000080")
    s.line(438, 150, 446, 150, 0.3); s.text(448, 150.7, "PZEM_RX_3V3", 1.8, "start", color="#000080")
    s.line(414, 175, 422, 175, 0.3); s.text(412, 175.7, "PZEM_RX_3V3", 1.8, "end", color="#000080")
    s.line(438, 175, 446, 175, 0.3); s.text(448, 175.7, "GND", 1.8, "start", color="#006000")
    s.wire([(440, 95), (440, 90), (410, 90)])
    s.text(395, 86, "+5V / C3", 1.8, "start", color="#000080")

    # --- button
    s.resistor(35, 235, "R8", "10k", horiz=True)
    s.connector(95, 228, 20, 22, "J6", "BUTTON", [("1", "BTN", "BUTTON"), ("2", "GND", "GND")], side="R")
    s.wire([(43, 235), (55, 235), (55, 220), (115, 220), (115, 228)])
    s.text(60, 231, "+3V3", 1.8, "start", color="#000080")
    s.wire([(51, 235), (95, 235)])
    s.text(70, 239, "BUTTON", 1.8, "start", color="#000080")

    # --- relay driver
    s.resistor(35, 285, "R1", "1k", horiz=True)
    s.resistor(95, 285, "R2", "100k", horiz=True)
    s.capacitor(145, 285, "C4", "100nF", horiz=True)
    s.mosfet(205, 285, "Q1", "AO3400A")
    s.connector(265, 275, 22, 28, "J3", "RELAY", [("2", "GND", "GND"), ("3", "IN1", "RELAY_IN"), ("4", "IN2", "RELAY_IN")], side="L")
    s.wire([(43, 285), (55, 285)])
    s.text(45, 281, "RELAY_CTRL", 1.8, "start", color="#000080")
    s.wire([(51, 285), (87, 285)])
    s.wire([(103, 285), (115, 285), (115, 275), (195, 275), (195, 278)])
    s.wire([(115, 275), (115, 300), (137, 300)])
    s.wire([(153, 300), (175, 300), (175, 292), (195, 292)])
    s.wire([(215, 292), (265, 285)])
    s.wire([(215, 296), (265, 292)])
    s.text(120, 271, "RELAY_GATE", 1.8, "start", color="#000080")
    s.text(220, 300, "RELAY_IN", 1.8, "start", color="#000080")
    s.text(170, 312, "Q1: G=RELAY_GATE, S=GND, D=RELAY_IN", 1.7, "start", color="#333333")
    s.text(35, 315, "R2/C4 return to GND; R2 and C4 are gate pulldown/filter.", 1.7, "start", color="#333333")
    s.text(115, 140, "U1 nets: 1/2 +3V3; 4 RELAY_CTRL; 5 BUTTON; 10 PZEM_TX_3V3; 11 PZEM_RX_3V3;", 1.7, "start", color="#000080")
    s.text(115, 146, "17 DS18B20_DQ; 21 +5V; 22/23/24/44 GND; all other pins NC.", 1.7, "start", color="#000080")
    s.text(330, 122, "U9 nets: 1 GND; 2 PZEM_TX_3V3; 3 PZEM_RX_5V; 4/5/7/9/10/12/13 GND;", 1.7, "start", color="#000080")
    s.text(330, 128, "6/8/11 NC; 14 +5V. C3 at VCC. Gate 1 only.", 1.7, "start", color="#000080")

    # --- test points
    for x, y, name, net in [(35, 345, "TP1", "+5V"), (35, 365, "TP2", "GND"), (320, 345, "TP4", "RELAY_GATE"), (375, 345, "TP5", "BUTTON")]:
        s.circle(x, y, 2.0, width=0.4)
        s.text(x, y - 4, name, 2.0, "middle", True)
        stub(s, x, y, net, "right", 8)

    s.text(18, 380, "NOTES", 2.2, "start", True)
    notes = [
        "1. J1A/J1B are 1x22 sockets, 22.86 mm rows. U1 is off-board; J1A.17 is a soldered DS18B20 wire, not a PCB net.",
        "2. JP1 bridged for PSU, OPEN before USB service power. Do not connect USB with mains energized.",
        "3. U9 gate 1 only: 1OE#=GND, 1A=PZEM_TX_3V3, 1Y=PZEM_RX_5V. Unused inputs GND, outputs NC. C3 at VCC.",
        "4. Q1 pulls J3.3/J3.4 low; relay module active-LOW, two independent channels driven together, not a linked DPST.",
        "5. GPIO48 onboard RGB not a carrier net. GPIO19/20 native USB reserved. N16R8 GPIO26-37 unavailable.",
    ]
    for i, n in enumerate(notes):
        s.text(18, 388 + i * 5, n, 1.8)

    base = DOC / "10_AUTOMATION" / "tmp_drawings" / "E04_CARRIER_BOARD_SCHEMATIC"
    s.frame("CARRIER BOARD SCHEMATIC", "E04", rev="A", status="PROVISIONAL / ENGINEERING HOLD",
            source="PCB netlist + firmware GPIO map", notes="")
    s.save(base)
    for ext, d in zip((".pdf", ".svg", ".png"), (PDF, SVG, PNG)):
        shutil.copy2(base.with_suffix(ext), d / ("E04_CARRIER_BOARD_SCHEMATIC" + ext))
    print("wrote E04")


if __name__ == "__main__":
    e04()
