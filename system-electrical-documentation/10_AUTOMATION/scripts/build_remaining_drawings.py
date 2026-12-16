"""Generate E02, E05-E24 static engineering drawings."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from drawing_lib import Sheet, PAGE

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
GEN = DOC / "10_AUTOMATION" / "generated"
DATA = DOC / "06_SYSTEM_DATA"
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

plan = json.loads((GEN / "build_plan.json").read_text(encoding="utf-8"))
comps = json.loads((DATA / "COMPONENT_REGISTRY.json").read_text(encoding="utf-8"))
pins = json.loads((DATA / "PIN_REGISTRY.json").read_text(encoding="utf-8"))
nets = json.loads((DATA / "NET_REGISTRY.json").read_text(encoding="utf-8"))
connectors = json.loads((DATA / "CONNECTOR_REGISTRY.json").read_text(encoding="utf-8"))
cables = json.loads((DATA / "CABLE_REGISTRY.json").read_text(encoding="utf-8"))


def emit(s, number, title, out="sch"):
    base = DOC / "10_AUTOMATION" / "tmp_drawings" / f"{number}_{title.replace(' ', '_')}"
    s.frame(title, number, rev="A", status="PROVISIONAL / ENGINEERING HOLD",
            source="PCB netlist + firmware + harness", notes="")
    s.save(base)
    dirs = {"sch": (PDF, SVG, PNG), "wiring": (WPDF, WSVG, WPNG), "conn": (CPDF, CSVG, CPNG)}[out]
    stem = f"{number}_{title.replace(' ', '_')}"
    for ext, d in zip((".pdf", ".svg", ".png"), dirs):
        shutil.copy2(base.with_suffix(ext), d / (stem + ext))
    print(stem)


def table(s, x, y, widths, rows, row_h=6.0, size=1.9, header_bold=True, header_fill="#eeeeee"):
    # rows[0] is header
    yy = y
    for ri, row in enumerate(rows):
        h = row_h
        xx = x
        for ci, (w, cell) in enumerate(zip(widths, row)):
            if ri == 0:
                s.rect(xx, yy, w, h, width=0.25, fill=header_fill)
            else:
                s.rect(xx, yy, w, h, width=0.2)
            s.text(xx + 1.0, yy + h * 0.62, str(cell)[:80], size, "start", bold=(ri == 0 and header_bold))
            xx += w
        yy += h
    return yy


def block(s, x, y, w, h, name, sub="", fill="#f7f7f7", color="#000000"):
    s.rect(x, y, w, h, width=0.4, fill=fill, color=color)
    s.text(x + w / 2, y + h / 2 - 1.5, name, 2.5, "middle", True)
    if sub:
        s.text(x + w / 2, y + h / 2 + 4, sub, 1.8, "middle")


def arrow(s, x1, y1, x2, y2, text=""):
    s.line(x1, y1, x2, y2, 0.35)
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    for a in (ang + 2.6, ang - 2.6):
        s.line(x2, y2, x2 + 4 * math.cos(a), y2 + 4 * math.sin(a), 0.35)
    if text:
        s.text((x1 + x2) / 2, (y1 + y2) / 2 - 2, text, 1.7, "middle", color="#000080")


# ---------------------------------------------------------------- E02 point-to-point
def e02():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "FULL SYSTEM POINT-TO-POINT WIRING DIAGRAM", 4.8, "start", True)
    s.text(18, 31, "Physical conductors and connector pins. Wire IDs match the wire schedule (E14/E16).", 2.4)
    s.text(18, 37, "MAINS WIRING IS NOT AN ENERGISATION PROCEDURE — QUALIFIED PERSONNEL ONLY", 2.4, color="#800000", bold=True)
    # device blocks
    block(s, 30, 60, 80, 45, "P1 Type F plug", "L / N / PE")
    block(s, 150, 60, 90, 45, "PSU TB1/TB2", "KF129-2P")
    block(s, 280, 60, 90, 45, "K1 relay module", "COM/NO L/N")
    block(s, 410, 60, 80, 45, "X1 socket", "L / N / PE")
    block(s, 30, 150, 80, 45, "PE1 chassis stud", "PE")
    block(s, 150, 150, 90, 45, "PSU J5/J6/J7", "5V outputs")
    block(s, 280, 150, 90, 45, "Carrier J8/JP1", "+5V_IN/+5V")
    block(s, 410, 150, 80, 45, "Carrier J3/J2", "relay/PZEM")
    block(s, 30, 240, 80, 45, "U2 PZEM", "L/N/CT/TTL")
    block(s, 150, 240, 90, 45, "CT1", "CT_P/CT_N")
    block(s, 280, 240, 90, 45, "Button SW1", "BUTTON/GND")
    block(s, 410, 240, 80, 45, "U10 DS18B20", "3.3V/DQ/GND")
    # wires with IDs
    wires = [
        (110, 75, 150, 75, "WL  L_IN"),
        (110, 90, 150, 90, "WN  N_MAINS"),
        (240, 75, 280, 75, "WL_OUT  L_LOAD"),
        (240, 90, 280, 90, "WN_OUT  N_MAINS"),
        (370, 75, 410, 75, "WOUT_L  LOAD_L"),
        (370, 90, 410, 90, "WOUT_N  LOAD_N"),
        (70, 105, 70, 150, "WPE_IN  PE"),
        (70, 195, 70, 240, "WPE_OUT  PE"),
        (240, 165, 280, 165, "W5V_CARRIER  +5V/GND"),
        (240, 180, 280, 180, "W5V_RELAY  +5V/GND"),
        (370, 165, 410, 165, "WRELAY  RELAY_IN"),
        (370, 180, 410, 180, "W_TTL  PZEM_TX/RX"),
        (110, 240, 150, 240, "W_CT  CT_P/CT_N"),
        (240, 255, 280, 255, "SW1  BUTTON/GND"),
        (370, 255, 410, 255, "DS18B20  3.3V/DQ/GND"),
    ]
    for x1, y1, x2, y2, txt in wires:
        arrow(s, x1, y1, x2, y2, txt)
    s.text(18, 320, "CONDUCTOR NOTES", 2.4, "start", True)
    notes = [
        "Mains: WL/WN 1.5 mm2 0.20 m; WPE 1.5 mm2 0.20/0.15 m; WL_OUT/WN_OUT 1.5 mm2 0.15 m; WOUT_L/WOUT_N 1.5 mm2 0.10 m.",
        "SELV: W5V_CARRIER/W5V_RELAY 0.5 mm2 0.20 m; WRELAY 0.25 mm2 0.15 m; W_TTL 0.25 mm2 0.20 m; W_CT 0.25 mm2 0.20 m.",
        "Colours are PROPOSED (brown L, blue N, green/yellow PE, red +5V, black GND). Physical colours are not verified.",
        "Wire lengths are TO BE CONFIRMED FROM MECHANICAL DESIGN. Do not cut mains wires without an approved harness drawing.",
        "PE is continuous P1 PE -> PE1 -> X1 PE; never switched, fused or relayed.",
    ]
    for i, n in enumerate(notes):
        s.text(18, 328 + i * 6, n, 2.0)
    return emit(s, "E02", "FULL_SYSTEM_POINT_TO_POINT_WIRING_DIAGRAM", "wiring")


# ---------------------------------------------------------------- E05 AC path
def e05():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "AC POWER PATH DIAGRAM", 4.6, "start", True)
    s.text(18, 31, "Verified PCB nets + harness design intent. Not a creepage/clearance approval.", 2.3)
    s.text(18, 37, "230 VAC — LETHAL — QUALIFIED PERSONNEL ONLY", 2.3, color="#800000", bold=True)
    block(s, 30, 60, 60, 30, "P1 plug", "L/N/PE")
    block(s, 110, 60, 60, 30, "TB1", "N/L")
    block(s, 190, 60, 55, 30, "F1", "6.3A")
    block(s, 265, 60, 55, 30, "MOV1", "L-N shunt")
    block(s, 340, 60, 55, 30, "TF1", "TCO 96C")
    block(s, 415, 60, 55, 30, "TB2", "N/L")
    block(s, 490, 60, 55, 30, "K1", "COM/NO")
    block(s, 565, 60, 45, 30, "X1", "L/N/PE")
    s.wire([(90, 75), (110, 75)]); s.wire([(170, 75), (190, 75)]); s.wire([(245, 75), (265, 75)])
    s.wire([(320, 75), (340, 75)]); s.wire([(395, 75), (415, 75)]); s.wire([(470, 75), (490, 75)]); s.wire([(545, 75), (565, 75)])
    for x, t in [(100, "L_IN"), (180, "L_IN"), (255, "L_FUSED"), (330, "L_FUSED"), (405, "L_LOAD"), (480, "L_LOAD"), (555, "LOAD_L")]:
        s.text(x, 71, t, 1.8, "middle", color="#000080")
    s.wire([(80, 90), (80, 110), (585, 110)])
    for x in (140, 280, 440, 520):
        s.wire([(x, 90), (x, 110)])
    s.text(100, 107, "N_MAINS", 1.9, "start", color="#000080")
    s.text(300, 107, "N_MAINS", 1.9, "start", color="#000080")
    s.text(480, 107, "N_MAINS", 1.9, "start", color="#000080")
    s.text(540, 107, "LOAD_N", 1.9, "start", color="#000080")
    # MOV shunt
    s.wire([(280, 75), (280, 120)])
    block(s, 255, 120, 50, 25, "MOV1", "10D271K")
    s.wire([(280, 145), (280, 160), (200, 160), (200, 110)])
    s.junction(200, 110)
    # PE
    s.wire([(50, 90), (50, 160), (80, 160)])
    block(s, 30, 160, 55, 30, "PE1", "chassis stud")
    s.wire([(85, 175), (565, 175)])
    s.text(120, 171, "PE — never switched or fused", 2.0, "start", color="#006000")
    s.text(500, 171, "X1 PE", 2.0, "start", color="#006000")
    # isolation boundary
    s.line(235, 45, 235, 210, 0.5, color="#800000", dash=(3, 2))
    s.text(238, 50, "mains/SELV boundary is NOT proven", 1.8, "start", color="#800000")
    s.text(18, 240, "NOTES", 2.4, "start", True)
    notes = [
        "F1 is a 6.3 A time-lag fuse in a BLX-A holder; continuous rating is derated to 6 A, not 8 A.",
        "MOV1 is across L-N after F1, before TF1. A failed MOV is cleared by F1.",
        "TF1 is a one-shot 96 C TCO in the L path after MOV1; it removes both load and HLK input.",
        "TB2 L/N feed K1 COM1/COM2 and the PZEM L/N sense. K1 NO1/NO2 feed X1 L/N.",
        "PE is a dedicated chassis stud, not on the PSU PCB. PE continuity and hipot are not tested.",
    ]
    for i, n in enumerate(notes):
        s.text(18, 248 + i * 6, n, 2.0)
    return emit(s, "E05", "AC_POWER_PATH_DIAGRAM")


# ---------------------------------------------------------------- E06 DC distribution
def e06():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "DC POWER DISTRIBUTION DIAGRAM", 4.6, "start", True)
    s.text(18, 31, "5 V rails, return paths and JP1 source selection. Load budget is not measured.", 2.3)
    block(s, 30, 60, 70, 35, "PS1 HLK-5M05", "5V 1A")
    block(s, 130, 60, 55, 30, "F2 PTC", "1.0A")
    block(s, 215, 60, 55, 30, "D1 TVS", "SMBJ5.0A")
    block(s, 300, 60, 70, 35, "C1/C2 bulk", "100uF/100nF")
    block(s, 400, 60, 55, 30, "J5", "carrier")
    block(s, 480, 60, 55, 30, "J6", "relay")
    block(s, 560, 60, 55, 30, "J7", "PZEM")
    s.wire([(100, 75), (130, 75)]); s.wire([(185, 75), (215, 75)]); s.wire([(270, 75), (300, 75)])
    s.wire([(370, 75), (400, 75)]); s.wire([(455, 75), (480, 75)]); s.wire([(535, 75), (560, 75)])
    s.text(110, 71, "+5V_PRE", 1.8, "middle", color="#000080")
    s.text(200, 71, "+5V", 1.8, "middle", color="#000080")
    s.text(330, 71, "+5V", 1.8, "middle", color="#000080")
    # GND bus
    s.wire([(65, 95), (65, 130), (590, 130)])
    for x in (155, 240, 330, 430, 510, 590):
        s.wire([(x, 90), (x, 130)])
    s.text(100, 126, "GND", 1.9, "start", color="#006000")
    # carrier branch
    block(s, 30, 165, 80, 40, "J8 +5V_IN", "carrier input")
    block(s, 140, 165, 60, 40, "JP1", "PSU/USB")
    block(s, 230, 165, 70, 40, "Carrier +5V", "ESP32/relay/PZEM")
    s.wire([(400, 90), (400, 145), (60, 145), (60, 165)])
    s.wire([(110, 185), (140, 185)]); s.wire([(200, 185), (230, 185)])
    s.text(70, 161, "from PSU J5", 1.8, "start", color="#000080")
    s.text(145, 161, "bridge for PSU", 1.8, "start", color="#800000")
    # table
    s.text(330, 160, "RAIL / LOAD", 2.2, "start", True)
    rows = [["Rail", "Source", "Nominal", "Protection", "Status"],
            ["L_IN/L_FUSED/L_LOAD", "P1/TB1/F1/TF1", "230 VAC", "F1/TF1", "HOLD"],
            ["+5V_PRE", "HLK-5M05", "5 VDC", "HLK", "PROVISIONAL"],
            ["+5V", "F2 PTC", "5 VDC", "F2/D1", "PROVISIONAL"],
            ["+5V_IN", "PSU J5 cable", "5 VDC", "F2", "PROVISIONAL"],
            ["+3V3", "DevKit LDO", "3.3 VDC", "DevKit", "PROVISIONAL"],
            ["GND", "HLK -Vo", "0 V", "—", "PROVISIONAL"]]
    table(s, 330, 168, [55, 55, 35, 40, 40], rows, row_h=7, size=1.7)
    s.text(18, 240, "NOTES", 2.4, "start", True)
    notes = [
        "HLK-5M05 is 5 V / 1 A / 5 W. Total load must stay below 1 A with margin; no load measurement exists.",
        "JP1 selects PSU or USB. Do not connect USB while mains is energized; backfeed is not tested.",
        "J5/J6/J7 are JST-XH 2-pin, 3 A class claim. F2 is a 1.0 A PTC on the total output.",
        "PZEM OUT3 (J7) is conditional on PZEM batch isolation/hipot/leakage (ADR-016).",
    ]
    for i, n in enumerate(notes):
        s.text(18, 248 + i * 6, n, 2.0)
    return emit(s, "E06", "DC_POWER_DISTRIBUTION_DIAGRAM")


# ---------------------------------------------------------------- E07 ESP32 pin map
def e07():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "ESP32-S3-DEVKITC-1 FULL PIN MAPPING", 4.6, "start", True)
    s.text(18, 31, "DevKit v1.0, 44-pin headers J1/J3. GPIO numbers are not physical pin numbers.", 2.3)
    s.text(18, 37, "GPIO48 onboard RGB is not a carrier net. N16R8 uses GPIO26-37 for flash/PSRAM.", 2.3, color="#800000")
    # U1 pins from build result
    u1 = next((c for c in comps if c["easyeda_designator"] == "U1"), None)
    rows = [["J1/J3 pin", "GPIO / name", "Net", "Function / status"]]
    # manual mapping from the known v1.0 header
    header = {
        1: ("3V3", "+3V3", "DevKit 3.3 V"), 2: ("3V3", "+3V3", "DevKit 3.3 V"), 3: ("RST", "", "NC / reset"),
        4: ("GPIO4", "RELAY_CTRL", "Relay control"), 5: ("GPIO5", "BUTTON", "Button input"), 6: ("GPIO6", "", "NC"),
        7: ("GPIO7", "", "NC"), 8: ("GPIO15", "", "NC"), 9: ("GPIO16", "", "NC"), 10: ("GPIO17", "PZEM_TX_3V3", "UART TX"),
        11: ("GPIO18", "PZEM_RX_3V3", "UART RX"), 12: ("GPIO8", "", "NC"), 13: ("GPIO3", "", "NC / strapping"),
        14: ("GPIO46", "", "NC / strapping"), 15: ("GPIO9", "", "NC"), 16: ("GPIO10", "", "NC"),
        17: ("GPIO11", "DS18B20_DQ", "1-Wire (soldered wire)"), 18: ("GPIO12", "", "NC"), 19: ("GPIO13", "", "NC"),
        20: ("GPIO14", "", "NC"), 21: ("5V", "+5V", "5 V input"), 22: ("GND", "GND", "Ground"),
        23: ("GND", "GND", "Ground"), 24: ("GND", "GND", "Ground"), 25: ("GPIO19", "", "USB D- reserved"),
        26: ("GPIO20", "", "USB D+ reserved"), 27: ("GPIO21", "", "NC"), 28: ("GPIO47", "", "NC"),
        29: ("GPIO48", "", "Onboard RGB, not a net"), 30: ("GPIO45", "", "NC / strapping"), 31: ("GPIO0", "", "NC / strapping"),
        32: ("GPIO35", "", "NC / flash-PSRAM"), 33: ("GPIO36", "", "NC / flash-PSRAM"), 34: ("GPIO37", "", "NC / flash-PSRAM"),
        35: ("GPIO38", "", "NC / RGB v1.1"), 36: ("GPIO39", "", "NC"), 37: ("GPIO40", "", "NC"), 38: ("GPIO41", "", "NC"),
        39: ("GPIO42", "", "NC"), 40: ("GPIO2", "", "NC"), 41: ("GPIO1", "", "NC"), 42: ("RX", "", "UART0 console"),
        43: ("TX", "", "UART0 console"), 44: ("GND", "GND", "Ground"),
    }
    for n in range(1, 45):
        name, net, func = header[n]
        rows.append([str(n), name, net, func])
    table(s, 20, 50, [28, 55, 55, 90], rows, row_h=4.3, size=1.6)
    s.text(270, 50, "SOCKET MAPPING", 2.4, "start", True)
    s.text(270, 58, "J1A = DevKit J1; J1B = DevKit J3; 22.86 mm row spacing.", 2.0)
    s.text(270, 65, "Pin 1 is left; USB end is right. Reverse insertion can destroy the DevKit.", 2.0, color="#800000")
    s.text(270, 78, "J1A used pins:", 2.0, "start", True)
    for i, line in enumerate(["1/2 +3V3", "4 RELAY_CTRL (GPIO4)", "5 BUTTON (GPIO5)", "10 PZEM_TX_3V3 (GPIO17)",
                              "11 PZEM_RX_3V3 (GPIO18)", "17 DS18B20_DQ (GPIO11)", "21 +5V", "22 GND"]):
        s.text(275, 86 + i * 6, line, 2.0)
    s.text(270, 145, "J1B used pins:", 2.0, "start", True)
    for i, line in enumerate(["1 GND", "21 GND", "22 GND"]):
        s.text(275, 153 + i * 6, line, 2.0)
    s.text(270, 180, "Firmware mapping:", 2.0, "start", True)
    for i, line in enumerate(["PIN_RELAY_CTRL 4", "PIN_BUTTON 5", "PIN_PZEM_TX 17", "PIN_PZEM_RX 18",
                              "PIN_TEMP_DS18B20 11", "PIN_STATUS_RGB 48 (onboard)"]):
        s.text(275, 188 + i * 6, line, 2.0)
    s.text(270, 235, "All other J1A/J1B pins are NC in this build.", 2.0, color="#800000")
    return emit(s, "E07", "ESP32_S3_FULL_PIN_MAPPING")


# ---------------------------------------------------------------- E08 PZEM
def e08():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "PZEM MEASUREMENT SYSTEM", 4.6, "start", True)
    s.text(18, 31, "PZEM-004T V4 + 100 A CT. Measurement and communication are separate functions.", 2.3)
    s.text(18, 37, "HOLD: module pin order, CT ratio/orientation, internal isolation and hipot are unverified.", 2.3, color="#800000")
    block(s, 40, 70, 90, 45, "PSU TB2", "L_LOAD / N_MAINS")
    block(s, 180, 70, 100, 55, "U2 PZEM-004T V4", "L/N sense + CT + TTL")
    block(s, 330, 70, 80, 45, "CT1 100A", "clamp L only")
    block(s, 460, 70, 90, 45, "Carrier J2", "TTL 4-pin")
    block(s, 460, 150, 90, 45, "U9/R4/R5", "3.3V/5V interface")
    block(s, 330, 150, 80, 45, "ESP32 U1", "GPIO17/18")
    block(s, 180, 170, 100, 40, "PSU J7", "5V/GND, conditional")
    s.wire([(130, 85), (180, 85)]); s.text(145, 81, "L/N sense", 1.8, "start", color="#000080")
    s.wire([(280, 85), (330, 85)]); s.text(290, 81, "CT_P/CT_N", 1.8, "start", color="#000080")
    s.wire([(280, 105), (460, 105)]); s.text(340, 101, "TTL TX/RX/GND", 1.8, "start", color="#000080")
    s.wire([(280, 190), (180, 190)]); s.text(200, 186, "5V/GND", 1.8, "start", color="#000080")
    s.wire([(460, 172), (330, 172)]); s.text(350, 168, "PZEM_TX/RX 3V3", 1.8, "start", color="#000080")
    s.wire([(330, 195), (280, 195)]); s.text(300, 191, "level shift", 1.8, "start", color="#000080")
    s.text(18, 235, "MEASUREMENT PATH", 2.3, "start", True)
    lines = [
        "L/N voltage sense: TB2 L_LOAD/N_MAINS (after fuse/MOV/TCO, before relay).",
        "Current: CT1 clamps the L conductor only. Arrow toward load. CT ratio/orientation unverified.",
        "Communication: PZEM TX 5 V -> R4 10k -> PZEM_RX_3V3 -> R5 20k -> GND -> ESP32 GPIO18.",
        "ESP32 GPIO17 3.3 V -> 74HCT125 (5 V) -> PZEM RX. Never connect 5 V directly to ESP32.",
        "Power: PSU J7 +5V/GND, conditional on batch inspection and hipot/leakage (ADR-016).",
        "The PZEM internal optocouplers are the only UART barrier. A PZEM failure can expose the carrier to mains.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 243 + i * 6, line, 2.0)
    return emit(s, "E08", "PZEM_MEASUREMENT_SYSTEM")


# ---------------------------------------------------------------- E09 UART
def e09():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "UART LOGIC-LEVEL INTERFACE", 4.6, "start", True)
    s.text(18, 31, "74HCT125 gate 1 + 10k/20k divider. This is a level shifter, not a galvanic barrier.", 2.3)
    block(s, 30, 70, 70, 45, "ESP32 U1", "GPIO17 / GPIO18")
    block(s, 140, 70, 90, 55, "U9 74HCT125", "1OE#=GND, 1A, 1Y")
    block(s, 280, 70, 70, 45, "J2 PZEM_TTL", "pin 2/3/4")
    block(s, 390, 70, 70, 45, "R4/R5 divider", "10k / 20k")
    block(s, 500, 70, 60, 45, "PZEM U2", "TX / RX")
    s.wire([(100, 82), (140, 82)]); s.text(105, 78, "GPIO17 3V3", 1.8, "start", color="#000080")
    s.wire([(230, 82), (280, 82)]); s.text(240, 78, "1Y -> PZEM_RX_5V", 1.8, "start", color="#000080")
    s.wire([(350, 82), (390, 82)]); s.text(355, 78, "PZEM_TX_5V", 1.8, "start", color="#000080")
    s.wire([(460, 82), (500, 82)]); s.text(465, 78, "PZEM_RX_5V", 1.8, "start", color="#000080")
    s.wire([(390, 100), (330, 100), (330, 115), (100, 115), (100, 115)]); s.text(200, 111, "PZEM_RX_3V3 -> GPIO18", 1.8, "start", color="#000080")
    s.text(18, 160, "SIGNAL DIRECTION", 2.3, "start", True)
    lines = [
        "ESP32 GPIO17 (3.3 V TX) -> U9 1A -> U9 1Y (5 V) -> J2.2 -> PZEM RX.",
        "PZEM TX (5 V) -> J2.3 -> R4 10k -> PZEM_RX_3V3 -> R5 20k -> GND -> ESP32 GPIO18.",
        "U9 gate 1 only: 1OE# = GND, 1A = PZEM_TX_3V3, 1Y = PZEM_RX_5V.",
        "Unused gates: 2A/3A/4A and 2OE#/3OE#/4OE# tied GND; 2Y/3Y/4Y open.",
        "C3 100 nF at U9 VCC. No external ADuM/B0505S; PZEM internal optocouplers are the only barrier.",
        "Nominal divider output is 3.33 V unloaded; check PZEM TX high level and ESP32 RX absolute maximum.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 168 + i * 6, line, 2.0)
    return emit(s, "E09", "UART_LEVEL_INTERFACE")


# ---------------------------------------------------------------- E10 relay driver
def e10():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "RELAY DRIVER CIRCUIT", 4.6, "start", True)
    s.text(18, 31, "GPIO4 -> R1 1k -> Q1 gate; R2 100k pulldown and C4 100nF keep OFF at boot.", 2.3)
    block(s, 30, 70, 70, 45, "ESP32 U1", "GPIO4")
    block(s, 130, 70, 55, 45, "R1 1k", "series")
    block(s, 215, 70, 55, 45, "Q1 AO3400A", "G/S/D")
    block(s, 300, 70, 60, 45, "J3 RELAY", "pin 2/3/4")
    block(s, 390, 70, 60, 45, "K1 module", "IN1/IN2")
    block(s, 130, 150, 55, 40, "R2 100k", "pulldown")
    block(s, 215, 150, 55, 40, "C4 100nF", "gate-source")
    block(s, 300, 150, 60, 40, "GND", "return")
    s.wire([(100, 82), (130, 82)]); s.text(105, 78, "RELAY_CTRL", 1.8, "start", color="#000080")
    s.wire([(185, 82), (215, 82)]); s.text(190, 78, "RELAY_GATE", 1.8, "start", color="#000080")
    s.wire([(270, 82), (300, 82)]); s.text(275, 78, "RELAY_IN", 1.8, "start", color="#000080")
    s.wire([(360, 82), (390, 82)]); s.text(365, 78, "IN1/IN2", 1.8, "start", color="#000080")
    s.wire([(240, 95), (240, 150)]); s.wire([(185, 170), (215, 170)]); s.wire([(270, 170), (300, 170)])
    s.text(242, 120, "gate node", 1.8, "start", color="#000080")
    s.text(18, 210, "NOTES", 2.3, "start", True)
    lines = [
        "Q1 is an N-channel MOSFET low-side switch. Source = GND, drain = RELAY_IN, gate = RELAY_GATE.",
        "R1 1k limits gate current. R2 100k to GND is mandatory for boot-safe OFF. C4 slows the gate edge.",
        "J3 pins 3/4 are tied together on the carrier; both relay module inputs are driven together.",
        "K1 is active-LOW: pulling IN1/IN2 low turns the channel ON. Verify module input current and pinout.",
        "The module is two independent SPDT channels, NOT a mechanically linked DPST. Do not assume L/N break together.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 218 + i * 6, line, 2.0)
    return emit(s, "E10", "RELAY_DRIVER_CIRCUIT")


# ---------------------------------------------------------------- E11 relay/output
def e11():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "RELAY MODULE AND OUTPUT INTERFACE", 4.6, "start", True)
    s.text(18, 31, "K1 contacts switch L and N independently. COM1/NO1 = L, COM2/NO2 = N.", 2.3)
    s.text(18, 37, "HOLD: module pinout, contact rating, weld/lifecycle and 6 A thermal rise are unverified.", 2.3, color="#800000")
    block(s, 60, 70, 90, 55, "PSU TB2", "L_LOAD / N_MAINS")
    block(s, 200, 70, 90, 55, "K1 COM", "COM1 L / COM2 N")
    block(s, 340, 70, 90, 55, "K1 NO", "NO1 L / NO2 N")
    block(s, 480, 70, 70, 55, "X1 socket", "L / N / PE")
    s.wire([(150, 85), (200, 85)]); s.text(160, 81, "L_LOAD", 1.8, "start", color="#000080")
    s.wire([(150, 105), (200, 105)]); s.text(160, 101, "N_MAINS", 1.8, "start", color="#000080")
    s.wire([(290, 85), (340, 85)]); s.text(300, 81, "NO1 -> LOAD_L", 1.8, "start", color="#000080")
    s.wire([(290, 105), (340, 105)]); s.text(300, 101, "NO2 -> LOAD_N", 1.8, "start", color="#000080")
    s.wire([(430, 85), (480, 85)]); s.text(440, 81, "L", 1.8, "start", color="#000080")
    s.wire([(430, 105), (480, 105)]); s.text(440, 101, "N", 1.8, "start", color="#000080")
    s.wire([(550, 85), (550, 150), (60, 150)]); s.text(400, 146, "PE — separate, never switched", 1.8, "start", color="#006000")
    s.text(18, 190, "CONTACT / SAFETY NOTES", 2.3, "start", True)
    lines = [
        "K1 is a 2-channel 5 V optocoupler module, active-LOW. VCC/GND from PSU J6; IN1/IN2 from carrier J3.",
        "Both inputs are driven together by Q1, but the contacts are two independent channels, not a linked DPST.",
        "COM1/NO1 switch L; COM2/NO2 switch N. Verify COM/NO/NC marking on the received module.",
        "Contact rating is a module claim (10 A class), not a system rating. The 6.3 A fuse holder limits the load.",
        "Do not use the relay as a safety disconnect. PE is never switched. Mains load testing is HOLD.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 198 + i * 6, line, 2.0)
    return emit(s, "E11", "RELAY_MODULE_AND_OUTPUT_INTERFACE")


# ---------------------------------------------------------------- E12 button
def e12():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "INPUT BUTTON AND INDICATORS", 4.6, "start", True)
    s.text(18, 31, "GPIO5 active-LOW button, 10k pull-up to +3V3, 30-50 ms firmware debounce.", 2.3)
    block(s, 50, 70, 80, 45, "+3V3", "3.3 V rail")
    block(s, 170, 70, 70, 45, "R8 10k", "pull-up")
    block(s, 280, 70, 70, 45, "J6 BUTTON", "pin 1/2")
    block(s, 390, 70, 80, 45, "SW1", "panel button to GND")
    s.wire([(130, 82), (170, 82)]); s.wire([(240, 82), (280, 82)]); s.wire([(350, 82), (390, 82)])
    s.text(145, 78, "+3V3", 1.8, "start", color="#000080")
    s.text(250, 78, "BUTTON", 1.8, "start", color="#000080")
    s.text(355, 78, "to GND", 1.8, "start", color="#006000")
    s.wire([(210, 115), (210, 150), (430, 150), (430, 115)])
    s.ground(210, 150, "GND")
    s.text(18, 190, "BEHAVIOUR", 2.3, "start", True)
    lines = [
        "Idle: R8 pulls BUTTON to +3V3 (HIGH). Press: SW1 connects BUTTON to GND (LOW).",
        "Firmware debounce 30-50 ms. Short press toggles; long press reset requires confirmation.",
        "A broken button wire leaves BUTTON HIGH (inactive) because of the pull-up.",
        "Onboard DevKitC-1 v1.0 RGB is GPIO48; v1.1 is GPIO38. It is not a carrier net.",
        "No external RGB/OLED/RTC is part of REV_D_CORE_ONLY.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 198 + i * 6, line, 2.0)
    return emit(s, "E12", "INPUT_BUTTON_AND_INDICATORS")


# ---------------------------------------------------------------- E13 inter-board
def e13():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "INTER-BOARD CONNECTION DIAGRAM", 4.6, "start", True)
    s.text(18, 31, "PSU J5/J6/J7 to carrier/relay/PZEM. Pin 1 and latch orientation must be verified.", 2.3)
    block(s, 30, 60, 100, 60, "PSU BOARD", "REV_D_CORE_ONLY")
    block(s, 250, 60, 100, 60, "CARRIER", "SELV 100x70")
    block(s, 470, 60, 90, 60, "K1 RELAY", "off-board")
    block(s, 470, 160, 90, 60, "U2 PZEM", "off-board")
    block(s, 30, 160, 100, 60, "X1 SOCKET", "L/N/PE")
    # connections
    s.wire([(130, 75), (250, 75)]); s.text(160, 71, "J5 +5V/GND -> J8 +5V_IN/GND  (W5V_CARRIER)", 1.8, "start", color="#000080")
    s.wire([(130, 95), (470, 95)]); s.text(300, 91, "J6 +5V/GND -> K1 VCC/GND  (W5V_RELAY)", 1.8, "start", color="#000080")
    s.wire([(130, 110), (470, 110)]); s.text(300, 106, "J7 +5V/GND -> U2 +5V/GND  (W_PZEM_5V)", 1.8, "start", color="#000080")
    s.wire([(350, 120), (350, 160)]); s.text(355, 138, "J3 RELAY_IN -> K1 IN1/IN2", 1.8, "start", color="#000080")
    s.wire([(350, 120), (470, 160)]); s.text(380, 150, "J2 TTL -> U2 TX/RX", 1.8, "start", color="#000080")
    s.wire([(130, 180), (250, 180)]); s.text(150, 176, "TB2 L/N -> K1 COM1/COM2 + U2 L/N sense", 1.8, "start", color="#000080")
    s.wire([(130, 200), (250, 200)]); s.text(150, 196, "PE P1 -> PE1 -> X1 (not on PSU board)", 1.8, "start", color="#006000")
    # table
    rows = [["Link", "Connector A", "Pins", "Connector B", "Cable", "Status"],
            ["PSU -> carrier", "J5", "1 +5V / 2 GND", "J8", "W5V_CARRIER", "PROVISIONAL"],
            ["PSU -> relay", "J6", "1 +5V / 2 GND", "K1 VCC/GND", "W5V_RELAY", "PROVISIONAL"],
            ["PSU -> PZEM", "J7", "1 +5V / 2 GND", "U2 +5V/GND", "W_PZEM_5V", "PROVISIONAL"],
            ["Carrier -> relay", "J3", "3/4 RELAY_IN", "K1 IN1/IN2", "WRELAY", "PROVISIONAL"],
            ["Carrier -> PZEM", "J2", "2 RX / 3 TX / 4 GND", "U2 RX/TX/GND", "W_TTL", "PROVISIONAL"],
            ["PSU -> PZEM sense", "TB2", "L/N", "U2 L/N", "W_PZEM_L/N", "HOLD"],
            ["CT -> PZEM", "CT1", "CT_P/CT_N", "U2 CT_P/CT_N", "W_CT", "HOLD"],
            ["Mains output", "TB2", "L/N", "K1 COM1/COM2", "WL_OUT/WN_OUT", "HOLD"],
            ["Relay output", "K1 NO1/NO2", "L/N", "X1 L/N", "WOUT_L/WOUT_N", "HOLD"]]
    table(s, 30, 230, [55, 55, 55, 60, 55, 40], rows, row_h=5.5, size=1.6)
    return emit(s, "E13", "INTER_BOARD_CONNECTION_DIAGRAM", "wiring")


# ---------------------------------------------------------------- E14 connector pinout
def e14():
    s = Sheet(*PAGE["A1"], {})
    s.text(18, 24, "COMPLETE CONNECTOR PINOUT BOOK", 4.6, "start", True)
    s.text(18, 31, "PCB pad numbers, net names and verification status. Pin 1 is marked on the PCB silkscreen.", 2.3)
    s.text(18, 37, "K1 and U2 pin order is a project assumption and must be confirmed on the received modules.", 2.3, color="#800000")
    # Build connector pin tables from plan
    tables = []
    for page in plan["pages"]:
        for c in page["components"]:
            if c["ref"] in {"P1", "X1", "PE1", "TB1", "TB2", "J5_PSU", "J6_PSU", "J7_PSU", "J8", "J2", "J3", "J6", "J1A", "J1B", "K1", "U2", "CT1"}:
                rows = [["Pin", "Net", "Note"]]
                for pin, net in sorted(c["pins"].items(), key=lambda kv: int(kv[0])):
                    rows.append([pin, net, "connected"])
                for pin in c.get("nc", []):
                    rows.append([pin, "NC", "not connected"])
                tables.append((c["ref"], c["orig"], rows))
    # 3 columns
    col_w = 180
    x0 = 20
    for idx, (ref, orig, rows) in enumerate(tables):
        col = idx % 3
        row = idx // 3
        x = x0 + col * 195
        y = 55 + row * 120
        s.text(x, y, f"{ref} — {orig}", 2.4, "start", True)
        table(s, x, y + 5, [18, 55, 85], rows[:18], row_h=5.2, size=1.6)
    return emit(s, "E14", "COMPLETE_CONNECTOR_PINOUT_BOOK", "conn")


# ---------------------------------------------------------------- E15 cable assembly
def e15():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "INDIVIDUAL CABLE ASSEMBLY DRAWINGS", 4.6, "start", True)
    s.text(18, 31, "Design intent. Lengths are TO BE CONFIRMED FROM MECHANICAL DESIGN. Colours are PROPOSED.", 2.3)
    panels = [
        ("W5V_CARRIER", "PSU J5 -> carrier J8", "2 x 0.5 mm2, 0.20 m", ["1 +5V -> +5V_IN", "2 GND -> GND"], "RD/BK"),
        ("W5V_RELAY", "PSU J6 -> K1 VCC/GND", "2 x 0.5 mm2, 0.20 m", ["1 +5V -> VCC", "2 GND -> GND"], "RD/BK"),
        ("WRELAY", "Carrier J3 -> K1 IN1/IN2", "2 x 0.25 mm2, 0.15 m", ["3 RELAY_IN -> IN1", "4 RELAY_IN -> IN2"], "WH/GN"),
        ("W_TTL", "Carrier J2 -> PZEM U2", "2 x 0.25 mm2, 0.20 m", ["2 PZEM_RX_5V -> RX", "3 PZEM_TX_5V -> TX"], "WH/GN"),
        ("W_CT", "CT1 -> PZEM U2", "2 x 0.25 mm2, 0.20 m", ["1 CT_P -> CT_P", "2 CT_N -> CT_N"], "WH/BK"),
        ("W_PZEM_5V", "PSU J7 -> PZEM U2", "2 x 0.25 mm2, 0.20 m", ["1 +5V -> +5V", "2 GND -> GND"], "RD/BK"),
    ]
    for i, (name, path, spec, wires, colors) in enumerate(panels):
        col = i % 3
        row = i // 3
        x = 25 + col * 130
        y = 60 + row * 100
        s.rect(x, y, 115, 80, width=0.35)
        s.text(x + 4, y + 7, name, 2.4, "start", True)
        s.text(x + 4, y + 13, path, 1.9)
        s.text(x + 4, y + 19, spec, 1.8)
        s.text(x + 4, y + 25, "Proposed colours: " + colors, 1.8)
        for j, w in enumerate(wires):
            s.line(x + 8, y + 38 + j * 8, x + 55, y + 38 + j * 8, 0.4)
            s.text(x + 58, y + 38 + j * 8 + 1, w, 1.8)
        s.text(x + 4, y + 70, "Status: DOCUMENTED-EXTERNAL / NOT BUILT", 1.7, color="#800000")
    s.text(18, 260, "NOTES", 2.3, "start", True)
    lines = [
        "Mains cables WL/WN/WPE/WL_OUT/WN_OUT/WOUT_L/WOUT_N are 1.5 mm2 design intent; lengths 0.10-0.20 m.",
        "Mains wire gauge, insulation, terminals and strain relief require a qualified review.",
        "PE uses green/yellow only; never use green/yellow for another function.",
        "Do not populate both the J2.4/J3.2 spare GND and the PSU GND wire without a ground-loop review.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 268 + i * 6, line, 2.0)
    return emit(s, "E15", "INDIVIDUAL_CABLE_ASSEMBLY_DRAWINGS", "wiring")


# ---------------------------------------------------------------- E16 termination
def e16():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "WIRE TERMINATION REFERENCE", 4.6, "start", True)
    s.text(18, 31, "Connector families, mating hardware and termination method. Samples not measured.", 2.3)
    rows = [["Circuit", "PCB connector", "Mating / termination", "Wire", "Status"],
            ["Mains input", "TB1 KF129-2P 5.08", "screw terminal, 1.5 mm2", "WL/WN", "PROVISIONAL"],
            ["Mains output", "TB2 KF129-2P 5.08", "screw terminal, 1.5 mm2", "WL_OUT/WN_OUT", "PROVISIONAL"],
            ["PE", "PE1 chassis stud M4", "ring terminal + star washer", "WPE_IN/WPE_OUT", "HOLD"],
            ["5V carrier", "PSU J5 / carrier J8 JST-XH 2", "JST-XH crimp", "W5V_CARRIER", "PROVISIONAL"],
            ["5V relay", "PSU J6 JST-XH 2", "JST-XH crimp", "W5V_RELAY", "PROVISIONAL"],
            ["5V PZEM", "PSU J7 JST-XH 2", "JST-XH crimp", "W_PZEM_5V", "PROVISIONAL"],
            ["Relay input", "Carrier J3 JST-XH 4", "JST-XH crimp", "WRELAY", "PROVISIONAL"],
            ["PZEM TTL", "Carrier J2 JST-XH 4", "JST-XH crimp", "W_TTL", "PROVISIONAL"],
            ["CT", "U2 CT terminals", "screw terminal / CT leads", "W_CT", "HOLD"],
            ["Button", "Carrier J6 JST-XH 2", "JST-XH crimp", "button cable", "PROVISIONAL"],
            ["DS18B20", "J1A pins 1/2/17/22", "soldered 3-wire cable", "sensor cable", "NOT BUILT"]]
    table(s, 20, 55, [55, 80, 85, 55, 40], rows, row_h=10, size=1.8)
    s.text(18, 200, "NOTES", 2.3, "start", True)
    lines = [
        "Terminal blocks: verify screw torque, wire gauge, ferrule and strain relief. KF129 body/rating is unverified.",
        "JST-XH: verify 3 A class claim, crimp tool, latch, pin 1 orientation and pull test.",
        "PE: ring terminal, star washer, M4 stud, torque per enclosure/PE test procedure.",
        "Do not solder stranded mains wire into a screw terminal; use a ferrule or approved terminal.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 208 + i * 6, line, 2.0)
    return emit(s, "E16", "WIRE_TERMINATION_REFERENCE", "wiring")


# ---------------------------------------------------------------- E17 physical wiring
def e17():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "PHYSICAL WIRING OVERVIEW", 4.6, "start", True)
    s.text(18, 31, "Logical physical arrangement, not an actual mechanical layout. Enclosure not final.", 2.3)
    block(s, 40, 60, 100, 70, "P1 / PE stud", "mains inlet + PE")
    block(s, 180, 60, 130, 70, "PSU board", "50 x 65 mm")
    block(s, 350, 60, 100, 70, "Relay K1", "on shelf")
    block(s, 490, 60, 80, 70, "X1 socket", "output")
    block(s, 40, 180, 100, 70, "PZEM U2 + CT", "mains zone")
    block(s, 180, 180, 130, 70, "Carrier board", "100 x 70 mm")
    block(s, 350, 180, 100, 70, "ESP32 U1", "socketed")
    block(s, 490, 180, 80, 70, "Button SW1", "panel")
    # cable routes
    s.wire([(140, 95), (180, 95)]); s.text(145, 91, "WL/WN", 1.7, "start", color="#000080")
    s.wire([(310, 80), (350, 80)]); s.text(315, 76, "TB2 L/N", 1.7, "start", color="#000080")
    s.wire([(450, 80), (490, 80)]); s.text(455, 76, "NO L/N", 1.7, "start", color="#000080")
    s.wire([(90, 130), (90, 180)]); s.text(95, 155, "PE", 1.7, "start", color="#006000")
    s.wire([(230, 130), (230, 180)]); s.text(235, 155, "J5 5V", 1.7, "start", color="#000080")
    s.wire([(300, 130), (400, 180)]); s.text(330, 160, "J6 5V", 1.7, "start", color="#000080")
    s.wire([(300, 120), (55, 180)]); s.text(120, 150, "J7 5V / L-N sense", 1.7, "start", color="#000080")
    s.wire([(180, 215), (140, 215)]); s.text(145, 211, "CT/TTL", 1.7, "start", color="#000080")
    s.wire([(310, 215), (350, 215)]); s.text(315, 211, "J1A/J1B", 1.7, "start", color="#000080")
    s.text(18, 280, "NOTES", 2.3, "start", True)
    lines = [
        "This is a logical arrangement. Enclosure is 220 x 120 x 70 mm target; mains/SELV zones must be separated.",
        "PSU board is mounted on 3 standoffs; relay sits on a printed shelf above the PSU board.",
        "PZEM and CT are in the mains zone, accessible only during service. CT clamps L only.",
        "USB service access must be restricted while mains is connected. JP1 must be open for USB.",
        "PE stud is a dedicated chassis bonding point; PE is not on the PSU PCB.",
        "Final wire routing, bend radius, strain relief and creepage must be checked on the physical build.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 288 + i * 6, line, 2.0)
    return emit(s, "E17", "PHYSICAL_WIRING_OVERVIEW", "wiring")


# ---------------------------------------------------------------- E18 signal flow
def e18():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "SIGNAL FLOW ENGINEERING DIAGRAM", 4.6, "start", True)
    s.text(18, 31, "Complementary view: sensor -> interface -> MCU -> control -> driver -> actuator -> output.", 2.3)
    blocks = [
        (30, 70, "CT1 / PZEM U2", "measurement"),
        (150, 70, "U9 + R4/R5", "3.3V/5V interface"),
        (280, 70, "ESP32 U1", "control"),
        (410, 70, "R1/Q1", "driver"),
        (520, 70, "K1", "relay"),
        (520, 160, "X1", "load"),
        (30, 160, "SW1", "button"),
        (150, 160, "R8/J6", "pull-up"),
        (280, 160, "U1 GPIO5", "input"),
        (410, 160, "U10 DS18B20", "temperature"),
    ]
    for x, y, n, sub in blocks:
        block(s, x, y, 90, 50, n, sub)
    arrow(s, 120, 95, 150, 95, "UART")
    arrow(s, 240, 95, 280, 95, "3V3/5V")
    arrow(s, 370, 95, 410, 95, "GPIO4")
    arrow(s, 500, 95, 520, 95, "IN1/2")
    arrow(s, 565, 120, 565, 160, "contacts")
    arrow(s, 120, 185, 150, 185, "BUTTON")
    arrow(s, 240, 185, 280, 185, "GPIO5")
    arrow(s, 410, 185, 410, 120, "1-Wire")
    s.text(18, 250, "NOTES", 2.3, "start", True)
    lines = [
        "PZEM measurement and UART communication are separate: L/N/CT on the mains side, TTL on the SELV side.",
        "U9/R4/R5 convert 3.3 V <-> 5 V; they do not isolate. PZEM internal optocouplers are the only barrier.",
        "Relay control is GPIO4 -> R1 -> Q1 gate -> J3 -> K1 IN1/IN2. K1 contacts switch L/N to X1.",
        "Button is GPIO5 active-LOW with R8 pull-up. DS18B20 is GPIO11 1-Wire, monitoring only.",
        "This diagram is not a wiring diagram; use E02/E13/E14 for pins and cables.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 258 + i * 6, line, 2.0)
    return emit(s, "E18", "SIGNAL_FLOW_ENGINEERING_DIAGRAM")


# ---------------------------------------------------------------- E19 ground/isolation
def e19():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "GROUND AND ISOLATION DOMAIN DIAGRAM", 4.6, "start", True)
    s.text(18, 31, "Domains and barriers that can be evidenced. Creepage/hipot are NOT proven.", 2.3)
    block(s, 40, 70, 120, 70, "MAINS DOMAIN", "L/N, F1, MOV1, TF1, TB2, K1 contacts")
    block(s, 220, 70, 120, 70, "SELV DOMAIN", "Carrier, ESP32, relay driver, PZEM TTL")
    block(s, 400, 70, 120, 70, "PROTECTIVE EARTH", "P1 PE -> PE1 -> X1 PE")
    block(s, 220, 170, 120, 50, "ISOLATED SENSOR", "CT secondary / PZEM measurement")
    s.line(200, 60, 200, 160, 0.7, color="#800000", dash=(3, 2))
    s.text(203, 65, "HLK-5M05 isolation (claimed)", 1.8, "start", color="#800000")
    s.line(380, 60, 380, 160, 0.7, color="#800000", dash=(3, 2))
    s.text(383, 65, "PZEM internal optocouplers (claimed)", 1.8, "start", color="#800000")
    s.text(18, 230, "RULES", 2.3, "start", True)
    lines = [
        "PE is not connected to AC neutral or DC GND. PE is a dedicated chassis stud.",
        "Mains and SELV are separated by the HLK-5M05 and PZEM barriers; both are batch-unverified.",
        "PZEM TTL GND is SELV GND. A PZEM internal failure can expose the carrier to mains.",
        "Do not add a second ground reference or an external isolated supply without a new design review.",
        "Creepage/clearance, hipot, leakage and PE continuity are HOLD. This diagram is not a safety approval.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 238 + i * 6, line, 2.0)
    return emit(s, "E19", "GROUND_AND_ISOLATION_DOMAIN_DIAGRAM")


# ---------------------------------------------------------------- E20 test points
def e20():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "TEST POINT REFERENCE DRAWING", 4.6, "start", True)
    s.text(18, 31, "Low-voltage diagnostic points only. Do NOT probe mains. Reference ground is TP2/GND.", 2.3)
    rows = [["TP", "Net", "Function", "Location", "Status"],
            ["TP1", "+5V", "5 V rail", "Carrier", "PROVISIONAL"],
            ["TP2", "GND", "Ground reference", "Carrier", "PROVISIONAL"],
            ["TP4", "RELAY_GATE", "MOSFET gate", "Carrier", "PROVISIONAL"],
            ["TP5", "BUTTON", "Button signal", "Carrier", "PROVISIONAL"]]
    table(s, 30, 60, [30, 50, 60, 50, 50], rows, row_h=10, size=2.0)
    block(s, 300, 60, 70, 40, "TP1", "+5V")
    block(s, 300, 110, 70, 40, "TP2", "GND")
    block(s, 300, 160, 70, 40, "TP4", "RELAY_GATE")
    block(s, 300, 210, 70, 40, "TP5", "BUTTON")
    s.text(18, 160, "SAFETY", 2.3, "start", True)
    lines = [
        "Use a differential/isolated probe and the approved lab procedure for any mains measurement.",
        "Do not use ordinary test leads on 230 VAC. Do not probe live mains with the enclosure open.",
        "TP1/TP2/TP4/TP5 are SELV only. They do not prove signal integrity or safety.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 168 + i * 6, line, 2.0)
    return emit(s, "E20", "TEST_POINT_REFERENCE_DRAWING")


# ---------------------------------------------------------------- E21 index
def e21():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "COMPONENT AND CONNECTOR REFERENCE INDEX", 4.6, "start", True)
    s.text(18, 31, "Original reference -> EasyEDA designator -> page -> device. Board prefixes are preserved.", 2.3)
    rows = [["Original ref", "EasyEDA", "Board", "Page", "Device", "Status"]]
    for c in comps:
        rows.append([c["system_id"], c["easyeda_designator"], c["board"], c["page"].replace("_", " "), c["device"], c["status"]])
    # split into 2 tables side by side
    half = (len(rows) + 1) // 2
    table(s, 20, 55, [65, 45, 40, 65, 55, 45], rows[:half], row_h=6, size=1.5)
    table(s, 320, 55, [65, 45, 40, 65, 55, 45], rows[half:], row_h=6, size=1.5)
    return emit(s, "E21", "COMPONENT_AND_CONNECTOR_REFERENCE_INDEX")


# ---------------------------------------------------------------- E22 integration
def e22():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "ELECTRICAL INTEGRATION OVERVIEW", 4.6, "start", True)
    s.text(18, 31, "How the two PCBs and external modules form one system. Overview only; use E01/E02 for wiring.", 2.3)
    block(s, 40, 70, 100, 60, "PSU BOARD", "mains input/protection/5V")
    block(s, 190, 70, 100, 60, "CARRIER", "SELV control")
    block(s, 340, 70, 90, 60, "ESP32 U1", "socketed")
    block(s, 470, 70, 90, 60, "PZEM U2", "metering")
    block(s, 40, 170, 100, 60, "RELAY K1", "L/N switching")
    block(s, 190, 170, 100, 60, "X1 SOCKET", "load output")
    block(s, 340, 170, 90, 60, "BUTTON SW1", "user input")
    block(s, 470, 170, 90, 60, "DS18B20 U10", "temperature")
    arrow(s, 140, 95, 190, 95, "J5 -> J8")
    arrow(s, 290, 95, 340, 95, "J1A/J1B")
    arrow(s, 430, 95, 470, 95, "J2 TTL")
    arrow(s, 140, 110, 40, 170, "J6 -> K1")
    arrow(s, 340, 110, 190, 170, "GPIO4 -> Q1")
    arrow(s, 240, 170, 340, 170, "contacts -> X1")
    arrow(s, 430, 170, 240, 170, "J6 -> button")
    s.text(18, 260, "INTEGRATION NOTES", 2.3, "start", True)
    lines = [
        "PSU provides protected 5 V to carrier J8, relay K1 VCC and PZEM U2 (J5/J6/J7).",
        "Carrier provides the ESP32 sockets, UART level shifting, relay driver and button interface.",
        "PZEM measures L/N at TB2 and CT on L; its TTL side is SELV via internal optocouplers.",
        "K1 switches L/N to X1. PE is a separate chassis path, not on either PCB.",
        "All module pinouts and mains safety items are HOLD; see E23 and SAFETY_REVIEW_STATUS.md.",
    ]
    for i, line in enumerate(lines):
        s.text(18, 268 + i * 6, line, 2.0)
    return emit(s, "E22", "ELECTRICAL_INTEGRATION_OVERVIEW")


# ---------------------------------------------------------------- E23 unresolved
def e23():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "UNRESOLVED CONNECTION REGISTER", 4.6, "start", True)
    s.text(18, 31, "Connections that are NOT verified. Do not convert these to production connections.", 2.3)
    rows = [["ID", "Connection / item", "Why unresolved", "Status"],
            ["U-01", "PZEM U2 pin order", "Module marking/batch not verified", "HOLD"],
            ["U-02", "Relay K1 pinout/rating", "Module sample not measured", "HOLD"],
            ["U-03", "P1/X1/PE1 mechanics", "Samples/creepage/strain relief not measured", "UNVERIFIED"],
            ["U-04", "DS18B20 DQ wire", "Soldered to J1A.17, not built", "NOT BUILT"],
            ["U-05", "CT orientation/ratio", "Clamp position/orientation not measured", "UNVERIFIED"],
            ["U-06", "JP1/USB backfeed", "No interlock/test", "HOLD"],
            ["U-07", "8 A rating vs 6.3 A holder", "Rating chain conflict", "CONFLICT"],
            ["U-08", "PSU schematic parity", "No native PSU schematic/ERC", "NOT EXECUTED"],
            ["U-09", "Mains creepage/hipot/leakage", "Not tested", "HOLD"],
            ["U-10", "PE continuity/bonding", "Not tested", "HOLD"],
            ["U-11", "Enclosure flame/IP/thermal", "Not tested", "UNVERIFIED"],
            ["U-12", "HLK AC pin naming", "L_LOAD->pin1 AC(N), N->pin2 AC(L)", "UNVERIFIED"],
            ["U-13", "EasyEDA symbol N8 vs N16R8", "Library mismatch; pin mapping v1.0-identical", "PROVISIONAL"],
            ["U-14", "J2.4/J3.2 spare GND", "Do not double-bond without review", "DOCUMENTED"]]
    table(s, 20, 55, [25, 70, 100, 45], rows, row_h=11, size=1.9)
    s.text(18, 230, "RULE", 2.3, "start", True)
    s.text(18, 238, "A net label in the native schematic is a design connection, not proof of the physical assembly.", 2.0)
    s.text(18, 244, "Resolve each item with measurement, datasheet or qualified test before energization.", 2.0)
    return emit(s, "E23", "UNRESOLVED_CONNECTION_REGISTER")


# ---------------------------------------------------------------- E24 proposed
def e24():
    s = Sheet(*PAGE["A2"], {})
    s.text(18, 24, "PROPOSED MODIFICATION DRAWING — NOT AS-BUILT", 4.6, "start", True)
    s.text(18, 31, "Engineering recommendations only. NOT approved, NOT wired, NOT in the PCB.", 2.3, color="#800000", bold=True)
    rows = [["ID", "Proposal", "Reason", "Status"],
            ["P-01", "Independent N-channel switching", "Current two channels are driven together, not a linked DPST", "PROPOSED"],
            ["P-02", "External isolation barrier", "PZEM internal optocouplers are the only barrier", "PROPOSED"],
            ["P-03", "PE stud/strain relief in enclosure", "PE bonding and mains strain relief need a proper terminal", "PROPOSED"],
            ["P-04", "6 A breaker or higher-rated holder", "8 A rating is unsupported by the 6.3 A holder", "PROPOSED"],
            ["P-05", "USB/service interlock", "Prevent USB + mains backfeed", "PROPOSED"],
            ["P-06", "Relay feedback input", "Observed output state is not measured", "PROPOSED"]]
    table(s, 20, 55, [25, 80, 90, 45], rows, row_h=14, size=1.9)
    s.text(18, 180, "DO NOT MERGE", 2.3, "start", True)
    s.text(18, 188, "These proposals are not part of the production connectivity, BOM or native EasyEDA netlist.", 2.0)
    s.text(18, 194, "Any adoption requires a new design revision, schematic, PCB, BOM and safety review.", 2.0)
    return emit(s, "E24", "PROPOSED_MODIFICATION_DRAWING")


def main():
    for fn in (e02, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14, e15, e16, e17, e18, e19, e20, e21, e22, e23, e24):
        fn()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
