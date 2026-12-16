"""Single source of truth for the Smart Plug mechanical documentation.

All coordinates in this module are GLOBAL enclosure coordinates in mm:
    X = 0 at the left outer face, increasing to the right
    Y = 0 at the front outer face, increasing to the rear
    Z = 0 at the bottom outer face, increasing upward

The CadQuery source uses a centred coordinate system:
    x_cad in [-110, +110], y_cad in [-60, +60], z_cad in [0, 70]
The transform is:
    X = x_cad + 110
    Y = y_cad + 60
    Z = z_cad

Status vocabulary:
    VERIFIED, DESIGN_DEFINED, DATASHEET, ESTIMATED, UNVERIFIED,
    BLOCKED, DEFERRED, NOT_IN_CURRENT_BOM, PASS, FAIL
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MECH = ROOT / "hardware" / "mechanical"
SOURCE = MECH / "source"
OUT = ROOT / "outputs" / "mechanical_engineering"

if str(SOURCE) not in sys.path:
    sys.path.insert(0, str(SOURCE))

import yaml  # noqa: E402

PARAMS = yaml.safe_load((MECH / "parameters.yaml").read_text(encoding="utf-8"))

CAD_OFFSET = (110.0, 60.0, 0.0)


def g(cad_xyz):
    """CadQuery centred coordinate -> global enclosure coordinate."""
    return (round(cad_xyz[0] + CAD_OFFSET[0], 3),
            round(cad_xyz[1] + CAD_OFFSET[1], 3),
            round(cad_xyz[2] + CAD_OFFSET[2], 3))


def bbox_from_center(center, size):
    x, y, z = center
    sx, sy, sz = size
    return (round(x - sx / 2, 3), round(y - sy / 2, 3), round(z - sz / 2, 3),
            round(x + sx / 2, 3), round(y + sy / 2, 3), round(z + sz / 2, 3))


def _comp(cid, ref, name, category, qty, size, center_cad, domain, status,
          source, note="", mounting="", rotation=(0, 0, 0)):
    cg = g(center_cad)
    return {
        "id": cid,
        "ref": ref,
        "name": name,
        "category": category,
        "qty": qty,
        "size_mm": [round(v, 3) for v in size],
        "center_cad_mm": [round(v, 3) for v in center_cad],
        "center_global_mm": list(cg),
        "bbox_global_mm": list(bbox_from_center(cg, size)),
        "rotation_deg": list(rotation),
        "domain": domain,
        "status": status,
        "source": source,
        "mounting": mounting,
        "note": note,
    }


# ---------------------------------------------------------------------------
# Actual REV_D_CORE_ONLY / MECH_R2 components
# ---------------------------------------------------------------------------
COMPONENTS = [
    _comp("ENC-BOT", "ENC1", "Enclosure body, 220 x 120 x 60 mm", "Enclosure", 1,
          (220, 120, 60), (0, 0, 30), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml + enclosure.py build_bottom", "Prototype FDM body; not a certified electrical enclosure.",
          "4 lid inserts, 4 carrier inserts, module bosses, socket, gland, USB cover, PE stud, barrier"),
    _comp("ENC-LID", "LID1", "Enclosure lid, 220 x 120 x 10 mm", "Enclosure", 1,
          (220, 120, 10), (0, 0, 65), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml + enclosure.py build_top", "Prototype FDM lid; gasket compression unverified.",
          "4 x M3x16 into M3x5 inserts"),
    _comp("GSK-01", "GSK1", "Silicone gasket 218 x 118 x 1.0 mm", "Sealing", 1,
          (218, 118, 1.0), (0, 0, 59.5), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml gasket_*", "1.0 mm silicone sheet; leak/IP unverified.",
          "3.2 x 0.6 mm groove on 5 mm land; target 0.4 mm compression"),
    _comp("PCB-CAR", "PCB1", "SELV carrier PCB 100 x 70 x 1.6 mm", "PCB", 1,
          (100, 70, 1.6), (-55, 0, 8.8), "SELV", "DESIGN_DEFINED",
          "parameters.yaml pcb_outline + pcb_origin", "Four M3 mounting holes; 1 mm printed spacer under each screw.",
          "4 x M3x8 + 1 mm spacer into M3x5 inserts"),
    _comp("U1", "U1", "ESP32-S3-DevKitC-1 v1.1 (62.7 x 25.4 board)", "Controller", 1,
          (62.7, 25.4, 5.0), (-68.33, -13.57, 19.8), "SELV", "DATASHEET",
          "Espressif DXF v1.1 + components.py", "Board outline/header rows from official DXF; component height is estimated.",
          "Plugged into carrier J1A/J1B (schematic-only revision may remove sockets)"),
    _comp("SW1", "SW1", "Tactile switch + printed 56.9 mm plunger", "UI", 1,
          (14, 14, 52.4), (-62, 28, 41.3), "SELV", "ENGINEERING_CALCULATION",
          "parameters.yaml button_* + COMPONENT_DIMENSION_RESEARCH.md", "Actuator height estimated; measure switch.",
          "Printed plunger in 16/6.4 mm lid guide boss; 12 mm lid hole"),
    _comp("KEY-01", "KEY1", "DevKit reverse-insertion key, left wall", "Mechanical", 1,
          (5, 63, 18.5), (-96, 0, 28.75), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml devkit_key_* + enclosure.py build_devkit_key", "Prototype printed key; strength unverified.",
          "2 x M3x8 into left-wall pilots"),
    _comp("RGB-01", "RGB1", "Onboard RGB lid light pipe", "UI", 1,
          (5.8, 5.8, 46.5), (-61.4, -19.2, 44.25), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml rgb_*", "Optional clear PETG/PLA pipe; optical performance unverified.",
          "6 mm lid port + 8.2 x 2 mm recess"),
    _comp("PZEM", "U2", "PZEM-004T V4 energy meter PCB", "Sensing", 1,
          (31, 74, 18), (20.0, 0, 19.0), "MAINS", "ESTIMATED",
          "COMPONENT_DIMENSION_RESEARCH.md 2.3", "Body 31 x 74 x 18 mm; hole spacing ~65 x 23 mm. Measure sample.",
          "PZEM bracket + 4 x M3x8"),
    _comp("PZEM-BRK", "BRK2", "PZEM mounting bracket 37 x 80 x 2 mm", "Mechanical", 1,
          (37, 80, 2), (20.0, 0, 9.0), "MAINS", "DESIGN_DEFINED",
          "source/brackets.py", "Printed bracket; hole pattern from estimated PZEM.",
          "4 x M3x8 into enclosure pilots"),
    _comp("CT1", "CT1", "100 A split/closed CT clamp", "Sensing", 1,
          (30, 30, 15), (20, 42, 40.0), "MAINS", "ESTIMATED",
          "components.py + COMPONENT_DIMENSION_RESEARCH.md", "Envelope only; orientation/ratio unverified.",
          "Clamps L only; cable routing to PZEM"),
    _comp("PSU-BOARD", "PS1", "PSU board 50 x 65 mm + HLK-5M05/terminals", "Power", 1,
          (50, 65, 30), (69.0, -22.5, 25.0), "MAINS", "ESTIMATED",
          "components.py + COMPONENT_DIMENSION_RESEARCH.md 2.4/2.8", "30 mm lumped envelope; HLK-5M05 38x23x18 datasheet. Component heights not individually modelled.",
          "3 x M3x8 into PSU bracket/enclosure pilots"),
    _comp("PSU-BRK", "BRK1", "PSU mounting plate 50 x 65 x 2 mm", "Mechanical", 1,
          (50, 65, 2), (69.0, -22.5, 9.0), "MAINS", "DESIGN_DEFINED",
          "source/brackets.py", "Printed plate; board holes at (3,3),(47,3),(16,42).",
          "3 x M3x8"),
    _comp("RLY-SHELF", "SHELF1", "Relay L-shelf 56 x 60.5 x 3 mm", "Mechanical", 1,
          (56, 60.5, 3), (78, -19, 35.5), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml relay_shelf_* + source/relay_shelf.py", "Front-wall L-bracket; cable-tie retention.",
          "2 x M3x8 at x=180/200 global, z=44"),
    _comp("K1", "K1", "2-channel 5 V optocoupler relay module", "Actuator", 1,
          (50, 41, 18.5), (79, -10, 46.25), "MAINS", "ESTIMATED",
          "COMPONENT_DIMENSION_RESEARCH.md 2.2", "HW-383 class; body/terminal height estimated. Measure sample.",
          "Cable ties through 4 shelf slots; module hole pattern not used"),
    _comp("PE1", "PE1", "PE stud / M4 bonding point", "Safety", 1,
          (12, 12, 6), (45, 50, 5.5), "MAINS", "DESIGN_DEFINED",
          "parameters.yaml pe_stud_*", "Through-floor metal path; PE continuity/fault current unverified.",
          "M4x12 + ring terminal + star washer + M4 nut; silicone washer seal"),
    _comp("X1", "X1", "DV DSMS-2P-16A Schuko surface socket", "Connector", 1,
          (42.5, 45.4, 45.4), (86.25, 34.5, 35.0), "MAINS", "ESTIMATED",
          "COMPONENT_DIMENSION_RESEARCH.md 2.1 + user-confirmed flange/fixing", "Round can 45.4 dia x 45 deep; depth/flange thickness estimated. Measure sample.",
          "46.0 mm round cutout; 50x50 flange; 4 x M4x16 at 38x38"),
    _comp("G1", "G1", "M16 cable gland, 5-10 mm cable", "Connector", 1,
          (22, 22, 12), (20, 56, 18.0), "MAINS", "DATASHEET",
          "parameters.yaml cable_gland_* + KSS AG-16 cart", "Thread 16.3 mm; boss 22 x 4 mm; cable range 5-10 mm.",
          "Back wall, x=130 global, z=18; strain relief required"),
    _comp("BAR-01", "BAR1", "Internal mechanical barrier 2 x 100 x 50 mm", "Safety", 1,
          (2, 100, 50), (-4, 0, 27.5), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml barrier_* + enclosure.py", "Mechanical only; NOT a creepage/clearance calculation.",
          "2 x 10 mm grommet holes at y=40/75 global, z=20"),
    _comp("USB-COVER", "USBC1", "USB service cover 40 x 26 x 3 mm + lip", "Mechanical", 1,
          (40, 8, 26), (-42, -60, 30), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml usb_cover_* + enclosure.py build_usb_cover", "Front wall; mains OFF only. Sealing unverified.",
          "2 x M3x8 into M3x5 inserts at x=52/84 global"),
    _comp("SPACER-M3", "SP1-SP4", "Printed M3 x 1.0 mm carrier spacer", "Mechanical", 4,
          (7, 7, 1.0), (-101.5, -31.5, 7.5), "MECHANICAL", "DESIGN_DEFINED",
          "parameters.yaml carrier_spacer_* + enclosure.py", "Four spacers under carrier screws. Coordinates are for SP1; SP2-SP4 follow carrier holes.",
          "Between insert top and PCB"),
]

# ---------------------------------------------------------------------------
# Deferred / not-in-current-BOM items from the generic prompt checklist
# ---------------------------------------------------------------------------
DEFERRED = [
    {"id": "DS1", "name": "OLED 0.96 inch SSD1306 I2C", "status": "DEFERRED",
     "source": "bom/BOM_MASTER.csv E-021", "reason": "Deferred to FULL UI; not fitted in REV_D_CORE_ONLY. No OLED window or bracket is defined in MECH_R2."},
    {"id": "U5", "name": "DS3231MZ+ RTC", "status": "DEFERRED",
     "source": "bom/BOM_MASTER.csv E-005", "reason": "Deferred to FULL UI; no placement in REV_D."},
    {"id": "LED1", "name": "External WS2812B panel LED", "status": "DEFERRED",
     "source": "bom/BOM_MASTER.csv E-022", "reason": "External panel LED deferred; onboard DevKit RGB is used with a lid light pipe."},
    {"id": "HLW8012", "name": "HLW8012 energy metering module", "status": "NOT_IN_CURRENT_BOM",
     "source": "generic prompt checklist", "reason": "Current REV_D uses PZEM-004T V4, not HLW8012. No HLW8012 placement exists."},
    {"id": "PS2", "name": "HLK-10M05 isolated AC-DC", "status": "NOT_IN_CURRENT_BOM",
     "source": "generic prompt checklist", "reason": "Current REV_D uses HLK-5M05 (5 V/1 A), not HLK-10M05."},
    {"id": "U7", "name": "ISO7742 digital isolator", "status": "NOT_IN_CURRENT_BOM",
     "source": "generic prompt checklist", "reason": "No ISO7742 in the current REV_D BOM; isolation architecture is not represented by this part."},
    {"id": "NTC1", "name": "Internal NTC temperature sensor", "status": "NOT_IN_CURRENT_BOM",
     "source": "generic prompt checklist", "reason": "Current BOM uses DS18B20 off-board 1-Wire probe; no internal NTC placement."},
    {"id": "DS18B20", "name": "DS18B20 temperature probe", "status": "OFF_BOARD",
     "source": "bom/BOM_MASTER.csv E-060", "reason": "Off-board cable/probe; no fixed enclosure coordinate. Cable route must avoid mains."},
    {"id": "J4/J5/J7", "name": "OLED/RTC/RGB connectors", "status": "DEFERRED",
     "source": "bom/BOM_MASTER.csv E-027/E-028/E-048", "reason": "Associated with deferred FULL UI."},
]

# ---------------------------------------------------------------------------
# Holes / mounting features (global mm)
# ---------------------------------------------------------------------------
def _hole(hid, feature, x, y, z, dia, depth, htype, fastener, source, status, note="", axis="Z"):
    return {"id": hid, "feature": feature, "x": x, "y": y, "z": z,
            "diameter_mm": dia, "depth_mm": depth, "type": htype,
            "fastener": fastener, "source": source, "status": status,
            "note": note, "axis": axis}


HOLES = [
    # Lid inserts / screws
    *[_hole(f"LID-{i+1:02d}", "Lid screw / M3 insert", x, y, 60.0, 4.2, 5.5,
            "heat-set insert", "M3x16", "parameters.yaml lid_screw_positions",
            "DESIGN_DEFINED", "Counterbore 6.5 x 1.8 from top; clearance 3.2")
      for i, (x, y) in enumerate([(10, 10), (210, 10), (10, 110), (210, 110)])],
    # Carrier inserts
    *[_hole(f"CAR-{i+1:02d}", "Carrier PCB standoff / M3 insert", x, y, 2.5, 4.2, 5.5,
            "heat-set insert", "M3x8 + 1 mm spacer", "parameters.yaml pcb_hole_positions_board_mm + pcb_origin_mm",
            "DESIGN_DEFINED", "PCB hole 3.2; standoff OD 8.0")
      for i, (x, y) in enumerate([(8.5, 28.5), (101.5, 28.5), (8.5, 91.5), (101.5, 91.5)])],
    # PZEM pilots
    *[_hole(f"PZEM-{i+1:02d}", "PZEM bracket pilot", x, y, 2.5, 2.5, 5.5,
            "self-tap pilot", "M3x8", "parameters.yaml module_bosses.pzem",
            "DESIGN_DEFINED", "Boss OD 6.0")
      for i, (x, y) in enumerate([(118.5, 27.5), (141.5, 27.5), (118.5, 92.5), (141.5, 92.5)])],
    # PSU pilots
    *[_hole(f"PSU-{i+1:02d}", "PSU bracket pilot", x, y, 2.5, 2.5, 5.5,
            "self-tap pilot", "M3x8", "parameters.yaml module_bosses.psu_board",
            "DESIGN_DEFINED", "Boss OD 6.0")
      for i, (x, y) in enumerate([(157, 8), (201, 8), (170, 47)])],
    # Socket fixing
    *[_hole(f"SOCK-{i+1:02d}", "Socket M4 fixing", x, y, 35.0, 3.3, 12.0,
            "M4 pilot + 4.5 clearance", "M4x16", "parameters.yaml socket_fixing_mm",
            "ESTIMATED", "Fixing 38x38; flange 50x50; boss OD 10", axis="X")
      for i, (x, y) in enumerate([(177.25, 75.5), (215.25, 75.5), (177.25, 113.5), (215.25, 113.5)])],
    _hole("PE-01", "PE stud through-floor M4", 155, 110, 0, 4.3, 10, "through hole",
          "M4x12 + nut/washer/ring", "parameters.yaml pe_stud_*", "DESIGN_DEFINED",
          "Counterbore 9.0 x 2.5 from below; boss 12 OD x 6 high"),
    _hole("GLAND-01", "M16 cable gland thread", 130, 120, 18, 16.3, 12, "threaded hole",
          "M16 gland", "parameters.yaml cable_gland_*", "DESIGN_DEFINED",
          "Boss 22 x 4; cable range 5-10 mm", axis="Y"),
    _hole("USB-01", "USB cover M3 insert", 52, 0, 30, 4.2, 5.5, "heat-set insert",
          "M3x8", "parameters.yaml usb_cover_screw_x_offsets", "DESIGN_DEFINED",
          "Boss 8 x 8; axis Y", axis="Y"),
    _hole("USB-02", "USB cover M3 insert", 84, 0, 30, 4.2, 5.5, "heat-set insert",
          "M3x8", "parameters.yaml usb_cover_screw_x_offsets", "DESIGN_DEFINED",
          "Boss 8 x 8; axis Y", axis="Y"),
    _hole("RELAY-01", "Relay shelf pilot", 180, 2.5, 44, 2.5, 5.5, "self-tap pilot",
          "M3x8", "parameters.yaml relay_shelf_bosses", "DESIGN_DEFINED",
          "Boss 8 x 8; axis -Y", axis="Y"),
    _hole("RELAY-02", "Relay shelf pilot", 200, 2.5, 44, 2.5, 5.5, "self-tap pilot",
          "M3x8", "parameters.yaml relay_shelf_bosses", "DESIGN_DEFINED",
          "Boss 8 x 8; axis -Y", axis="Y"),
    _hole("KEY-01", "DevKit key pilot", 2.5, 31.5, 30, 2.5, 5.5, "self-tap pilot",
          "M3x8", "parameters.yaml devkit_key_bosses", "DESIGN_DEFINED",
          "Boss 8 x 9; axis +X", axis="X"),
    _hole("KEY-02", "DevKit key pilot", 2.5, 88.5, 30, 2.5, 5.5, "self-tap pilot",
          "M3x8", "parameters.yaml devkit_key_bosses", "DESIGN_DEFINED",
          "Boss 8 x 9; axis +X", axis="X"),
    _hole("BUTTON-01", "Button lid hole", 48, 88, 60, 12.0, 2.5, "clearance hole",
          "printed plunger", "parameters.yaml button_*", "DESIGN_DEFINED",
          "Guide boss 16/6.4; plunger 56.9"),
    _hole("RGB-01", "RGB light-pipe port", 48.6, 40.8, 60, 6.0, 10, "clearance hole",
          "5.8 mm light pipe", "parameters.yaml rgb_*", "DESIGN_DEFINED",
          "8.2 x 2 mm recess"),
    _hole("SOCKET-CUT", "Socket can cutout", 196.25, 94.5, 35, 46.0, 20.5, "round cutout",
          "DV DSMS-2P-16A", "parameters.yaml socket_cutout_mm", "ESTIMATED",
          "45.6 nominal + 0.2 radial FDM clearance; measure socket", axis="X"),
    _hole("GASKET-GRV", "Gasket groove 218/212 x 3.2 x 0.6", 110, 60, 59.4, 0, 0.6,
          "groove", "1.0 mm silicone", "parameters.yaml gasket_*", "DESIGN_DEFINED",
          "3.0 mm gasket in 3.2 mm groove; compression 0.4 mm target"),
    _hole("LABEL-REC", "Label recess 76 x 0.8 x 18", 130, 0.4, 45, 0, 0.8,
          "recess", "label", "parameters.yaml label_recess_*", "DESIGN_DEFINED",
          "Front wall; label content BLOCKED"),
]

# ---------------------------------------------------------------------------
# Fastener schedule
# ---------------------------------------------------------------------------
FASTENERS = [
    {"id": "FST-01", "description": "M3x16 button-head lid screw", "size": "M3x16",
     "qty": 4, "locations": "LID-01..04", "material": "SS304", "status": "PROVISIONAL"},
    {"id": "FST-02", "description": "M3x8 module screw", "size": "M3x8",
     "qty": 17, "locations": "CAR-01..04, PSU-01..03, PZEM-01..04, RELAY-01..02, USB-01..02, KEY-01..02",
     "material": "SS304", "status": "PROVISIONAL"},
    {"id": "FST-03", "description": "M3x5 heat-set insert, OD 4.2", "size": "M3x5",
     "qty": 10, "locations": "LID-01..04, CAR-01..04, USB-01..02",
     "material": "Brass", "status": "PROVISIONAL", "note": "BOM_MECHANICAL.csv lists 4 inserts; design/BOM_FIT uses 10. Procurement must reconcile."},
    {"id": "FST-04", "description": "M4x16 socket screw", "size": "M4x16",
     "qty": 4, "locations": "SOCK-01..04", "material": "SS304", "status": "PROVISIONAL"},
    {"id": "FST-05", "description": "M4x12 PE screw + nut + washers + ring terminal", "size": "M4x12",
     "qty": 1, "locations": "PE-01", "material": "SS304", "status": "BLOCKED",
     "note": "PE hardware not approved; continuity/fault current unverified."},
    {"id": "FST-06", "description": "Printed M3 x 1.0 mm carrier spacer", "size": "M3 x 1.0",
     "qty": 4, "locations": "CAR-01..04", "material": "PETG/ABS", "status": "DESIGN_DEFINED"},
    {"id": "FST-07", "description": "M16 cable gland", "size": "M16, 5-10 mm",
     "qty": 1, "locations": "GLAND-01", "material": "PA66", "status": "PROVISIONAL"},
    {"id": "FST-08", "description": "2.5 x 100 mm cable tie", "size": "2.5x100",
     "qty": 4, "locations": "Relay shelf slots", "material": "Nylon", "status": "PROVISIONAL"},
    {"id": "FST-09", "description": "M12 vent", "size": "M12",
     "qty": 0, "locations": "None", "material": "-", "status": "DEFERRED",
     "note": "No vent hole in MECH_R2."},
]

# ---------------------------------------------------------------------------
# Dimension source register
# ---------------------------------------------------------------------------
DIMENSION_SOURCES = [
    {"parameter": "enclosure_length_mm", "value": 220.0, "unit": "mm", "source": "parameters.yaml", "status": "DESIGN_DEFINED", "note": "User-confirmed 220 x 120 x 70 target."},
    {"parameter": "width_mm", "value": 120.0, "unit": "mm", "source": "parameters.yaml", "status": "DESIGN_DEFINED", "note": "User-confirmed."},
    {"parameter": "height_mm", "value": 70.0, "unit": "mm", "source": "parameters.yaml", "status": "DESIGN_DEFINED", "note": "60 body + 10 lid."},
    {"parameter": "wall_thickness_mm", "value": 2.5, "unit": "mm", "source": "parameters.yaml", "status": "DESIGN_DEFINED", "note": "FDM prototype."},
    {"parameter": "pcb_outline", "value": "100 x 70 x 1.6", "unit": "mm", "source": "parameters.yaml + PCB design", "status": "DESIGN_DEFINED", "note": "Carrier PCB."},
    {"parameter": "pcb_bottom_z_mm", "value": 8.0, "unit": "mm", "source": "parameters.yaml", "status": "DESIGN_DEFINED", "note": "Standoff height."},
    {"parameter": "socket_body_diameter_mm", "value": 45.4, "unit": "mm", "source": "COMPONENT_DIMENSION_RESEARCH.md 2.1", "status": "ESTIMATED", "note": "Round can from photo/weight; measure sample."},
    {"parameter": "socket_body_depth_mm", "value": 45.0, "unit": "mm", "source": "COMPONENT_DIMENSION_RESEARCH.md 2.1", "status": "ESTIMATED", "note": "40-45 mm estimate; measure sample."},
    {"parameter": "socket_flange_mm", "value": "50 x 50", "unit": "mm", "source": "User-confirmed + datasheet photo", "status": "DESIGN_DEFINED", "note": "Fixing 38 x 38."},
    {"parameter": "socket_cutout_mm", "value": "46.0 round", "unit": "mm", "source": "parameters.yaml", "status": "ESTIMATED", "note": "45.6 nominal + 0.2 radial clearance."},
    {"parameter": "relay_module_size_mm", "value": "50 x 41 x 18.5", "unit": "mm", "source": "COMPONENT_DIMENSION_RESEARCH.md 2.2", "status": "ESTIMATED", "note": "HW-383 class; measure sample."},
    {"parameter": "pzem_size_mm", "value": "31 x 74 x 18", "unit": "mm", "source": "COMPONENT_DIMENSION_RESEARCH.md 2.3", "status": "ESTIMATED", "note": "Hole spacing ~65 x 23; measure sample."},
    {"parameter": "hlk_5m05_size_mm", "value": "38 x 23 x 18", "unit": "mm", "source": "Hi-Link datasheet", "status": "DATASHEET", "note": "PSU envelope is 30 mm lumped."},
    {"parameter": "esp32_board_mm", "value": "62.7 x 25.4", "unit": "mm", "source": "Espressif DXF v1.1", "status": "DATASHEET", "note": "Board outline and 22.86 mm row spacing."},
    {"parameter": "button_plunger_length_mm", "value": 56.9, "unit": "mm", "source": "parameters.yaml", "status": "ENGINEERING_CALCULATION", "note": "Actuator height estimated; measure switch."},
    {"parameter": "gasket_compression_mm", "value": 0.4, "unit": "mm", "source": "parameters.yaml", "status": "UNVERIFIED", "note": "Leak/IP test required."},
    {"parameter": "material", "value": "ABS/PC FR UL94 V-0 target", "unit": "-", "source": "parameters.yaml", "status": "BLOCKED", "note": "Material/flame rating not selected/verified."},
    {"parameter": "insert_qty", "value": 10, "unit": "pcs", "source": "parameters.yaml + BOM_FIT_VERIFICATION.md", "status": "PROVISIONAL", "note": "BOM_MECHANICAL.csv lists 4; conflict documented."},
    {"parameter": "socket_clearance_to_back_wall", "value": 0.3, "unit": "mm", "source": "computed AABB", "status": "MARGINAL", "note": "Socket can y=71.8..117.2; internal rear wall y=117.5."},
    {"parameter": "relay_shelf_to_socket", "value": 0.8, "unit": "mm", "source": "computed AABB", "status": "MARGINAL", "note": "Shelf y max 71.0; socket can y min 71.8."},
    {"parameter": "psu_envelope_to_relay_shelf", "value": "overlap", "unit": "mm", "source": "components.py AABB", "status": "UNVERIFIED", "note": "30 mm lumped PSU envelope intersects shelf z=34..37; actual tall components not individually modelled."},
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def component_by_id(cid):
    return next((c for c in COMPONENTS if c["id"] == cid), None)


def components_json():
    return {"design_revision": "REV_D_CORE_ONLY", "mechanical_revision": "MECH_R2_2026-11-27",
            "coordinate_system": "global mm, origin at left-bottom-front outer corner",
            "components": COMPONENTS, "deferred": DEFERRED}


def aabb_relation(a, b):
    """Return (distance, overlap_x, overlap_y, overlap_z).

    Positive overlaps on all three axes = volumetric penetration.
    Zero on one axis and non-negative on the others = contact.
    Negative on any axis = separated; distance is Euclidean.
    """
    ax0, ay0, az0, ax1, ay1, az1 = a
    bx0, by0, bz0, bx1, by1, bz1 = b
    ox = min(ax1, bx1) - max(ax0, bx0)
    oy = min(ay1, by1) - max(ay0, by0)
    oz = min(az1, bz1) - max(az0, bz0)
    dx = max(ax0 - bx1, bx0 - ax1, 0.0)
    dy = max(ay0 - by1, by0 - ay1, 0.0)
    dz = max(az0 - bz1, bz0 - az1, 0.0)
    return math.sqrt(dx * dx + dy * dy + dz * dz), ox, oy, oz


def aabb_distance(a, b):
    return aabb_relation(a, b)[0]


def compute_clearances():
    """Coarse AABB clearances for functional modules (not a safety calculation)."""
    functional = [c for c in COMPONENTS if c["id"] in {
        "PCB-CAR", "U1", "SW1", "KEY-01", "RGB-01", "PZEM", "CT1",
        "PSU-BOARD", "RLY-SHELF", "K1", "PE1", "X1", "G1", "BAR-01", "USB-COVER"
    }]
    exempt = {
        frozenset(("PCB-CAR", "U1")),
        frozenset(("PZEM", "PZEM-BRK")),
        frozenset(("PSU-BOARD", "PSU-BRK")),
        frozenset(("RLY-SHELF", "K1")),
        frozenset(("KEY-01", "PCB-CAR")),
        frozenset(("RGB-01", "U1")),
        frozenset(("USB-COVER", "PCB-CAR")),
        frozenset(("PCB-CAR", "BAR-01")),
        frozenset(("U1", "KEY-01")),
        frozenset(("PSU-BOARD", "RLY-SHELF")),
        frozenset(("PSU-BOARD", "K1")),
    }
    rows = []
    for i, a in enumerate(functional):
        for b in functional[i + 1:]:
            pair = frozenset((a["id"], b["id"]))
            d, ox, oy, oz = aabb_relation(a["bbox_global_mm"], b["bbox_global_mm"])
            penetration = ox > 0 and oy > 0 and oz > 0
            contact = (not penetration) and ox >= 0 and oy >= 0 and oz >= 0
            if pair in exempt:
                verdict = "EXEMPT_INTENDED_CONTACT"
            elif penetration:
                verdict = "FAIL_AABB_OVERLAP"
            elif contact:
                verdict = "CONTACT_REVIEW"
            elif d < 1.0:
                verdict = "MARGINAL"
            elif d < 3.0:
                verdict = "REVIEW"
            else:
                verdict = "PASS_COARSE"
            note = "Coarse AABB only; not electrical clearance."
            if pair in {frozenset(("PSU-BOARD", "RLY-SHELF")), frozenset(("PSU-BOARD", "K1"))}:
                note = "Lumped 30 mm PSU envelope intersects the shelf/relay; actual tall components are not individually modelled. UNVERIFIED."
            rows.append({"a": a["id"], "b": b["id"], "min_aabb_mm": round(d, 3),
                         "overlap_x": round(ox, 3), "overlap_y": round(oy, 3), "overlap_z": round(oz, 3),
                         "verdict": verdict, "note": note})
    # Known explicit clearances from the fit report
    known = [
        {"a": "X1 socket can", "b": "BLX-A fuse holder", "min_aabb_mm": 3.55,
         "verdict": "REVIEW", "note": "From BOM_FIT_VERIFICATION.md; measure cover swing."},
        {"a": "Relay top", "b": "Lid underside", "min_aabb_mm": 4.5,
         "verdict": "PASS_COARSE", "note": "Relay top z=55.5; lid bottom z=60."},
        {"a": "Relay shelf", "b": "BLX-A holder", "min_aabb_mm": 4.4,
         "verdict": "REVIEW", "note": "Fuse service requires shelf removal."},
        {"a": "Socket can", "b": "Internal rear wall", "min_aabb_mm": 0.3,
         "verdict": "MARGINAL", "note": "Measure socket can; 46.0 cutout may need revision."},
        {"a": "Relay shelf", "b": "Socket can", "min_aabb_mm": 0.8,
         "verdict": "MARGINAL", "note": "Shelf y max 71.0; socket can y min 71.8."},
    ]
    return rows, known


def write_csv(path, rows, fieldnames=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    if fieldnames is None:
        fieldnames = []
        for row in rows:
            for key in row.keys():
                if key not in fieldnames:
                    fieldnames.append(key)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def export_data():
    OUT.mkdir(parents=True, exist_ok=True)
    tbl = OUT / "06_COORDINATE_TABLES"
    tbl.mkdir(parents=True, exist_ok=True)
    (tbl / "component_placement.json").write_text(
        json.dumps(components_json(), indent=2, ensure_ascii=False), encoding="utf-8")
    comp_rows = []
    for c in COMPONENTS:
        comp_rows.append({
            "id": c["id"], "ref": c["ref"], "name": c["name"], "category": c["category"],
            "qty": c["qty"], "domain": c["domain"], "status": c["status"],
            "x_mm": c["center_global_mm"][0], "y_mm": c["center_global_mm"][1],
            "z_mm": c["center_global_mm"][2],
            "sx_mm": c["size_mm"][0], "sy_mm": c["size_mm"][1], "sz_mm": c["size_mm"][2],
            "bbox_xmin": c["bbox_global_mm"][0], "bbox_ymin": c["bbox_global_mm"][1],
            "bbox_zmin": c["bbox_global_mm"][2], "bbox_xmax": c["bbox_global_mm"][3],
            "bbox_ymax": c["bbox_global_mm"][4], "bbox_zmax": c["bbox_global_mm"][5],
            "rotation_x": c["rotation_deg"][0], "rotation_y": c["rotation_deg"][1],
            "rotation_z": c["rotation_deg"][2], "mounting": c["mounting"],
            "source": c["source"], "note": c["note"],
        })
    write_csv(tbl / "component_placement.csv", comp_rows)
    write_csv(tbl / "mounting_holes.csv", HOLES)
    write_csv(tbl / "fastener_schedule.csv", FASTENERS)
    write_csv(tbl / "dimension_sources.csv", DIMENSION_SOURCES)
    clear, known = compute_clearances()
    write_csv(tbl / "clearance_report.csv", clear + known)
    (tbl / "clearance_report.json").write_text(
        json.dumps({"aabb": clear, "known": known, "status": "COARSE_AABB_ONLY"}, indent=2),
        encoding="utf-8")
    # copies of the parametric source
    src_out = OUT / "03_CADQUERY_SOURCE"
    src_out.mkdir(parents=True, exist_ok=True)
    for name in ["parameters.yaml", "components.py", "enclosure.py", "brackets.py", "relay_shelf.py", "assembly.py"]:
        src = SOURCE / name
        if not src.exists():
            src = MECH / name
        if src.exists():
            (src_out / name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    return {"components": len(COMPONENTS), "holes": len(HOLES),
            "fasteners": len(FASTENERS), "clearances": len(clear), "known": len(known)}


if __name__ == "__main__":
    print(json.dumps(export_data(), indent=2))
