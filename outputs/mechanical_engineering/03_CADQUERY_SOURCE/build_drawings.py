"""Generate the 16 A3 mechanical drawing sheets from the parametric data model.

All orthographic views are drawn directly in global millimetres, so the geometry
and the coordinate tables share one source of truth.  CadQuery SVG projections
are used only for the isometric / exploded sheets, where a true 3-D view is
required.  Matplotlib, not a browser, produces the vector output.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "hardware" / "mechanical" / "source"))

import cadquery as cq
import mechanical_data as md
from drawing_engine import (Sheet, project, to_global, functional_scene,
                            INK, HIDDEN, DIM, CENTER, SELV_FILL, MAINS_FILL)

from matplotlib.patches import FancyBboxPatch, Circle, Rectangle

OUT = ROOT / "outputs" / "mechanical_engineering"
DRAW = OUT / "05_TECHNICAL_DRAWINGS"
RENDER = OUT / "08_RENDERED_IMAGES"
DRAW.mkdir(parents=True, exist_ok=True)
RENDER.mkdir(parents=True, exist_ok=True)

from enclosure import (build_bottom, build_top, build_gasket, build_usb_cover,
                       build_devkit_key, build_button_plunger,
                       build_rgb_light_pipe, _rounded_box)  # noqa: E402
from relay_shelf import build_shelf  # noqa: E402

# Drawing area on the A3 sheet (page millimetres).  The bottom band is reserved
# for the title block (x 250..408, y 14..58) and a notes box (x 18..242, y 60..82).
DRAW_AREA = (34, 96, 404, 258)
WALL = "#d6d6d6"
SELV = "#dce9f7"
MAINS = "#f7dcdc"
MECH = "#eeeeee"
GREEN = "#c7e6c8"
YELLOW = "#f3e7b8"


def save(sheet, name, title):
    sheet.save(DRAW / f"{name}.pdf", DRAW / f"{name}.svg", DRAW / f"{name}.png", dpi=300)
    (RENDER / f"{name}.png").write_bytes((DRAW / f"{name}.png").read_bytes())
    print("saved", name)


def header(s, title, subtitle):
    """Title inside the frame (inner border top is y=287)."""
    s.text(18, 281, title, size=8.2, weight="bold")
    s.text(18, 275, subtitle, size=4.6)


def notes_block(s, lines, warn=True):
    """Notes box in the bottom band, clear of the title block."""
    s.ax.add_patch(Rectangle((18, 60), 224, 22, fill=False, ec="#888888", lw=0.4))
    s.text(20, 78.5, "NOTES", size=4.4, weight="bold")
    y = 73.5
    for i, line in enumerate(lines[:3]):
        col = "#8a1c1c" if (warn and i == len(lines[:3]) - 1) else INK
        s.text(20, y, line, size=3.9, color=col)
        y -= 5.0


def rounded_rect(s, x0, y0, x1, y1, r=4.0, ec=INK, lw=0.7, fill=None, ls="-"):
    p0 = s.p(x0, y0)
    p1 = s.p(x1, y1)
    sc = s.transform[0]
    s.ax.add_patch(FancyBboxPatch(
        (p0[0], p0[1]), p1[0] - p0[0], p1[1] - p0[1],
        boxstyle=f"round,pad=0,rounding_size={r * sc}",
        fill=fill is not None, fc=fill, ec=ec, lw=lw, ls=ls))


def axis_triad(s, x=380, y=92, dx=10, dy=10):
    s.arrow((x, y), (x + dx, y), color=CENTER, lw=0.5)
    s.arrow((x, y), (x, y + dy), color=CENTER, lw=0.5)
    s.text(x + dx + 1.5, y, "X", size=4.5, color=CENTER, va="center")
    s.text(x, y + dy + 1.0, "Y", size=4.5, color=CENTER, ha="center")


def numbered_marker(s, x, y, n, r=2.2):
    p = s.p(x, y)
    s.ax.add_patch(Circle(p, r, fill=True, fc="white", ec=CENTER, lw=0.45))
    s.ax.text(p[0], p[1], str(n), fontsize=3.9, color=CENTER,
              ha="center", va="center", weight="bold")


def comp(cid):
    return md.component_by_id(cid)


def bbox(cid):
    return comp(cid)["bbox_global_mm"]


# ---------------------------------------------------------------------------
# Orthographic sheets drawn directly from global coordinates
# ---------------------------------------------------------------------------

def top_view():
    s = Sheet("TOP VIEW --- COMPONENT LAYOUT", "TV-002")
    s.fit((0, 0, 220, 120), area=DRAW_AREA)
    rounded_rect(s, 0, 0, 220, 120, 4)

    # functional zones
    s.rect((2.5, 2.5, 106, 117.5), fill=SELV_FILL, ec="none", alpha=0.55)
    s.rect((106, 2.5, 217.5, 117.5), fill=MAINS_FILL, ec="none", alpha=0.45)
    s.rect((105, 10, 107, 110), fill="#cfcfcf", ec=INK, lw=0.5)
    s.model_text(106, 8, "BARRIER", size=4.0, color="#8a1c1c", rotation=90)

    # carrier and modules
    s.rect((5, 25, 105, 95), ec="#1f5f8b", fill=None, lw=0.6, ls=(0, (5, 2)))
    for c in md.COMPONENTS:
        if c["id"] in {"ENC-BOT", "ENC-LID", "GSK-01", "SPACER-M3", "BAR-01"}:
            continue
        if c["id"] in {"USB-COVER", "SW1", "RGB-01"}:
            continue
        col = "#8a1c1c" if c["domain"] == "MAINS" else "#1f5f8b"
        s.rect(c["bbox_global_mm"], ec=col, fill=None, lw=0.45, ls=(0, (3, 2)))

    # features in plan
    s.rect((173.5, 71.8, 219.0, 117.2), ec=CENTER, fill=None, lw=0.5, ls=(0, (4, 2)))  # socket can
    s.circle((48.0, 88.0), 6.0, ec="#1f5f8b", fill="white", lw=0.5)  # button
    s.circle((48.6, 40.8), 2.9, ec="#1f5f8b", fill="white", lw=0.5)  # RGB port
    s.circle((155.0, 110.0), 6.0, ec="#8a1c1c", fill="white", lw=0.5)  # PE boss
    s.rect((119, 114, 141, 120), ec="#8a1c1c", fill=None, lw=0.5)    # gland boss
    s.rect((48, 0, 88, 4), ec="#1f5f8b", fill="white", lw=0.5)       # USB opening

    # labels
    s.model_text(55, 60, "PCB-CAR 100 x 70", size=4.2, color="#1f5f8b")
    s.model_text(41.7, 46.4, "ESP32-S3", size=4.0, color="#1f5f8b")
    s.model_text(130, 60, "PZEM", size=4.5, color="#8a1c1c")
    s.model_text(179, 22, "PSU", size=4.5, color="#8a1c1c")
    s.model_text(189, 50, "RELAY", size=4.5, color="#8a1c1c")
    s.model_text(196.25, 92, "SOCKET CAN", size=4.2, color="#8a1c1c")
    s.model_text(130, 102, "CT", size=4.0, color="#8a1c1c")
    s.model_text(130, 116.5, "GLAND", size=3.8, color="#8a1c1c")
    s.model_text(155, 106, "PE", size=3.8, color="#8a1c1c")
    s.model_text(48, 82, "BUTTON", size=3.8, color="#1f5f8b")
    s.model_text(48.6, 35, "RGB", size=3.8, color="#1f5f8b")
    s.model_text(68, 6, "USB", size=3.8, color="#1f5f8b")
    s.model_text(130, 30, "PZEM BRACKET", size=3.6, color="#8a1c1c")

    # dimensions
    s.dim_h(0, 220, 0, "220", offset=-8)
    s.dim_v(0, 120, 0, "120", offset=-8)
    s.dim_h(5, 105, 25, "100", offset=-5)
    s.dim_v(25, 95, 105, "70", offset=5)
    s.dim_h(8.5, 101.5, 22, "93", offset=-3)
    s.dim_v(28.5, 91.5, 101.5, "63", offset=3)

    s.datum(0, 0, "A"); s.datum(0, 120, "B"); s.datum(220, 0, "C")
    axis_triad(s)
    header(s, "TOP VIEW --- COMPONENT LAYOUT (Z+ PROJECTION)",
           "Global mm. Datum A bottom, B left, C front. Green = SELV, red = MAINS. Dashed = envelope.")
    notes_block(s, [
        "SELV zone x < 106; MAINS zone x > 106. Barrier is mechanical only - not a creepage/clearance calculation.",
        "PSU (z=10..40) and relay (z=37..55.5) overlap in plan; relay is above PSU. See SA-008.",
        "Socket/relay/PZEM/BLX-A dimensions ESTIMATED. Measure samples before printing."])
    save(s, "TV-002_TOP_VIEW", "TOP VIEW")


def bottom_view():
    s = Sheet("BOTTOM VIEW --- MOUNTING FEATURES", "BV-003")
    s.fit((0, 0, 220, 120), area=DRAW_AREA)
    rounded_rect(s, 0, 0, 220, 120, 4)

    for h in md.HOLES:
        if h["id"] in {"GASKET-GRV", "LABEL-REC"}:
            continue
        s.circle((h["x"], h["y"]), max(h["diameter_mm"] / 2, 1.2),
                 ec=CENTER, fill="white", lw=0.45)

    # projected internal features
    s.rect((5, 25, 105, 95), ec="#1f5f8b", fill=None, lw=0.4, ls=(0, (5, 2)))
    s.rect((114.5, 27.5, 145.5, 92.5), ec="#8a1c1c", fill=None, lw=0.4, ls=(0, (3, 2)))
    s.rect((154, 8, 204, 47), ec="#8a1c1c", fill=None, lw=0.4, ls=(0, (3, 2)))
    s.rect((172, 69.5, 220, 119.5), ec=CENTER, fill=None, lw=0.4, ls=(0, (4, 2)))

    for hid in ("LID-01", "LID-02", "LID-03", "LID-04", "CAR-01", "CAR-02",
                "CAR-03", "CAR-04", "PZEM-01", "PZEM-02", "PZEM-03", "PZEM-04",
                "PSU-01", "PSU-02", "PSU-03", "SOCK-01", "SOCK-02", "SOCK-03",
                "SOCK-04", "PE-01", "USB-01", "USB-02", "RELAY-01", "RELAY-02",
                "KEY-01", "KEY-02", "BUTTON-01", "RGB-01"):
        h = next(x for x in md.HOLES if x["id"] == hid)
        s.marker(h["x"], h["y"], hid, dx=2.5, dy=3, size=3.4)

    s.model_text(55, 60, "CARRIER 100 x 70", size=4.2, color="#1f5f8b")
    s.model_text(130, 60, "PZEM BRACKET", size=4.2, color="#8a1c1c")
    s.model_text(179, 27, "PSU PLATE", size=4.2, color="#8a1c1c")
    s.model_text(196, 94.5, "SOCKET FLANGE", size=4.0, color="#8a1c1c")

    s.dim_h(10, 210, 0, "200", offset=-8)
    s.dim_v(10, 110, 0, "100", offset=-8)
    s.dim_h(8.5, 101.5, 22, "93", offset=-3)
    s.dim_v(28.5, 91.5, 101.5, "63", offset=3)
    s.dim_h(118.5, 141.5, 24, "23", offset=-3)
    s.dim_v(27.5, 92.5, 141.5, "65", offset=3)
    s.dim_h(157, 201, 4, "44", offset=-2)
    s.dim_v(8, 47, 201, "39", offset=2)

    s.datum(0, 0, "A"); s.datum(0, 120, "B"); s.datum(220, 0, "C")
    axis_triad(s)
    header(s, "BOTTOM VIEW --- DATUM A (Z = 0)",
           "Holes projected onto the bottom face. Use mounting_holes.csv for exact X/Y/Z values.")
    notes_block(s, [
        "Lid holes are at Z=60 and carrier holes at Z=2.5; they are projected here for the pattern check.",
        "PZEM/PSU/relay/key pilots are 2.5 mm; lid/carrier/PE are M3/M4 inserts. See FL-014.",
        "Hole positions are global X/Y. Do not scale from the sheet; use the coordinate table."])
    save(s, "BV-003_BOTTOM_VIEW", "BOTTOM VIEW")


def front_view():
    s = Sheet("FRONT VIEW --- USB SERVICE COVER", "FV-004")
    s.fit((0, 0, 220, 70), area=DRAW_AREA)
    rounded_rect(s, 0, 0, 220, 70, 4)
    s.line((0, 60), (220, 60), color=CENTER, lw=0.4, ls=(0, (6, 3)))
    s.model_text(110, 61, "LID SEAM z=60", size=3.8, color=CENTER)

    s.rect((48, 17, 88, 43), fill="#eef4ef", ec=INK, lw=0.6)
    s.rect((92, 36, 168, 54), fill="white", ec=INK, lw=0.5, ls=(0, (3, 2)))
    s.model_text(68, 29, "USB COVER 40 x 26", size=4.0, color="#1f5f8b")
    s.model_text(130, 45, "LABEL RECESS 76 x 18", size=4.0, color="#1f5f8b")

    s.dim_h(0, 220, 0, "220", offset=-8)
    s.dim_v(0, 70, 0, "70", offset=-8)
    s.dim_h(48, 88, 17, "40", offset=-5)
    s.dim_v(17, 43, 88, "26", offset=5)
    s.dim_h(92, 168, 36, "76", offset=-4)
    s.dim_v(36, 54, 168, "18", offset=4)

    s.datum(0, 0, "A"); s.datum(0, 70, "C")
    axis_triad(s)
    header(s, "FRONT VIEW --- Y = 0 (DATUM C)",
           "External front face. USB service cover only; no OLED in REV_D_CORE_ONLY.")
    notes_block(s, [
        "Remove the USB cover only with mains OFF. Do not connect USB while mains is energised.",
        "Cover outline is 40 x 26 on the front face; the 76 x 18 label recess is a shallow pocket.",
        "No display window or OLED opening exists in MECH_R2. See OD-012."])
    save(s, "FV-004_FRONT_VIEW", "FRONT VIEW")


def rear_view():
    s = Sheet("REAR VIEW --- CABLE ENTRY", "RS-005")
    s.fit((0, 0, 220, 70), area=DRAW_AREA)
    rounded_rect(s, 0, 0, 220, 70, 4)
    s.line((0, 60), (220, 60), color=CENTER, lw=0.4, ls=(0, (6, 3)))
    s.model_text(110, 61, "LID SEAM z=60", size=3.8, color=CENTER)

    s.circle((130, 18), 11.0, ec=INK, fill="white", lw=0.7)
    s.circle((130, 18), 8.15, ec=INK, fill="none", lw=0.5)
    s.circle((130, 18), 4.0, ec=CENTER, fill="none", lw=0.4, ls=(0, (2, 2)))
    s.line((118, 18), (142, 18), color=CENTER, lw=0.3, ls=(0, (8, 2, 1, 2)))
    s.line((130, 6), (130, 30), color=CENTER, lw=0.3, ls=(0, (8, 2, 1, 2)))
    s.model_text(130, 33, "M16 GLAND, CABLE 5-10 mm", size=4.0, color="#8a1c1c")

    s.dim_h(0, 220, 0, "220", offset=-8)
    s.dim_v(0, 70, 0, "70", offset=-8)
    s.dim_h(119, 141, 7, "22", offset=-3)
    s.dim_v(7, 29, 141, "22", offset=4)

    s.datum(0, 0, "A"); s.datum(220, 0, "B")
    axis_triad(s)
    header(s, "REAR VIEW --- Y = 120",
           "External rear face. M16 cable gland, 5-10 mm cable; strain relief required.")
    notes_block(s, [
        "Boss 22 dia x 4 mm; gland thread 16.3 mm. Verify nut clearance before printing.",
        "Cable entry must not load the PCB or cross the SELV side. Sealing/IP is UNVERIFIED.",
        "Measure the received gland and cable; update parameters.yaml before the final print."])
    save(s, "RS-005_REAR_VIEW", "REAR VIEW")


def left_view():
    s = Sheet("LEFT SIDE --- INTERNAL HEIGHT VIEW", "LS-006")
    s.fit((0, 0, 120, 70), area=(34, 102, 404, 258))
    rounded_rect(s, 0, 0, 120, 70, 4)
    s.line((0, 60), (120, 60), color=CENTER, lw=0.4, ls=(0, (6, 3)))

    s.rect((5, 8, 105, 9.6), fill=GREEN, ec=INK, lw=0.5)
    s.rect((33.7, 17.3, 59.1, 22.3), fill=SELV, ec=INK, lw=0.5)
    s.rect((28.5, 19.5, 91.5, 38), fill="none", ec="#1f5f8b", lw=0.5, ls=(0, (3, 2)))
    s.rect((10, 2.5, 110, 52.5), fill="none", ec="#8a1c1c", lw=0.6, ls=(0, (4, 2)))
    s.rect((37.9, 21, 43.7, 67.5), fill="none", ec="#1f5f8b", lw=0.4, ls=(0, (2, 2)))
    s.rect((81, 15.1, 95, 67.5), fill="none", ec="#1f5f8b", lw=0.4, ls=(0, (2, 2)))

    s.model_text(55, 5, "PCB 100 x 70, z=8.0..9.6", size=3.8, color="#1f5f8b")
    s.model_text(46.4, 24, "DEVKIT z=17.3..22.3", size=3.6, color="#1f5f8b")
    s.model_text(16, 40, "BARRIER z=2.5..52.5", size=3.6, color="#8a1c1c", rotation=90)
    s.model_text(40.8, 44, "RGB PIPE z=21..67.5", size=3.4, color="#1f5f8b", rotation=90)
    s.model_text(88, 55, "BUTTON", size=3.4, color="#1f5f8b", rotation=90)
    s.model_text(60, 64, "LID z=60..70", size=3.8, color=CENTER)

    s.dim_h(0, 120, 0, "120", offset=-8)
    s.dim_v(0, 70, 0, "70", offset=-8)
    s.dim_v(8, 9.6, 4, "1.6", offset=3, size=3.8)
    s.dim_v(19.5, 38, 120, "18.5 KEY", offset=4, size=3.8)
    s.dim_v(2.5, 52.5, 122, "50 BARRIER", offset=3, size=3.8)

    s.datum(0, 0, "A"); s.datum(0, 70, "C")
    axis_triad(s, x=380, y=150, dx=10, dy=10)
    header(s, "LEFT SIDE --- INTERNAL HEIGHT VIEW",
           "Y-Z projection, X=0 wall removed. Internal envelopes shown for height checks only.")
    notes_block(s, [
        "Barrier is mechanical only, not a creepage/clearance calculation.",
        "DevKit key arm sits above the antenna end; reversed board is physically blocked.",
        "Button actuator Z=15.1 is estimated. Measure the tactile switch before setting the plunger."])
    save(s, "LS-006_LEFT_SIDE", "LEFT SIDE")


def right_view():
    s = Sheet("RIGHT SIDE --- SOCKET / PSU / RELAY", "RS-007")
    s.fit((0, 0, 120, 70), area=(34, 102, 404, 258))
    rounded_rect(s, 0, 0, 120, 70, 4)
    s.line((0, 60), (120, 60), color=CENTER, lw=0.4, ls=(0, (6, 3)))

    s.rect((69.5, 10, 119.5, 60), fill="none", ec=CENTER, lw=0.5, ls=(0, (4, 2)))
    s.rect((71.8, 12.3, 117.2, 57.7), fill=MAINS, ec=INK, lw=0.7)
    s.circle((94.5, 35), 23.0, ec=CENTER, lw=0.5, ls=(0, (4, 2)))
    s.line((94.5, 10), (94.5, 60), color=CENTER, lw=0.3, ls=(0, (8, 2, 1, 2)))
    s.line((69.5, 35), (119.5, 35), color=CENTER, lw=0.3, ls=(0, (8, 2, 1, 2)))
    s.rect((5, 10, 70, 40), fill=MAINS, ec=INK, lw=0.5, alpha=0.45)
    s.rect((29.5, 37, 70.5, 55.5), fill=MAINS, ec=INK, lw=0.5, alpha=0.55)
    s.rect((10.5, 34, 71, 37), fill=MECH, ec=INK, lw=0.5)

    s.model_text(94.5, 32, "SOCKET CAN", size=3.8, color="#8a1c1c")
    s.model_text(94.5, 5, "FLANGE 50 x 50 (dashed)", size=3.6, color=CENTER)
    s.model_text(37, 47, "RELAY", size=3.8, color="#8a1c1c")
    s.model_text(35, 25, "PSU ENVELOPE", size=3.6, color="#8a1c1c")
    s.model_text(40, 35, "SHELF z=34..37", size=3.4, color="#8a1c1c")

    s.dim_h(0, 120, 0, "120", offset=-8)
    s.dim_v(0, 70, 0, "70", offset=-8)
    s.dim_v(12.3, 57.7, 4, "45.4", offset=4, size=3.8)
    s.dim_v(10, 60, 123, "50", offset=3, size=3.8)
    s.dim_v(10, 40, 126, "30 PSU", offset=3, size=3.8)
    s.dim_v(37, 55.5, 129, "18.5 RELAY", offset=3, size=3.8)

    s.datum(0, 0, "A"); s.datum(0, 70, "C")
    axis_triad(s, x=380, y=150, dx=10, dy=10)
    header(s, "RIGHT SIDE --- SOCKET AND MAINS MODULES",
           "Y-Z projection, X=220 wall removed. Socket can/flange ESTIMATED.")
    notes_block(s, [
        "Socket can/rear wall 0.3 mm; relay shelf/socket 0.8 mm. Both MARGINAL.",
        "PSU 30 mm envelope overlaps the shelf Z=34..37 in AABB; actual tall parts UNVERIFIED.",
        "Measure the DV socket, relay, PSU and shelf before printing. See MEASUREMENT_REQUEST.md."])
    save(s, "RS-007_RIGHT_SIDE", "RIGHT SIDE")


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------

def section_aa():
    s = Sheet("SECTION A-A --- Y = 60", "SA-008")
    s.fit((0, 0, 220, 70), area=(34, 96, 360, 258))

    # enclosure section
    s.rect((0, 0, 220, 2.5), fill=WALL, ec=INK, lw=0.4, hatch="//")
    s.rect((0, 2.5, 2.5, 60), fill=WALL, ec=INK, lw=0.4, hatch="//")
    s.rect((217.5, 2.5, 220, 60), fill=WALL, ec=INK, lw=0.4, hatch="//")
    s.rect((0, 60, 220, 70), fill=WALL, ec=INK, lw=0.4, hatch="//")
    s.rect((0, 59, 220, 60), fill="#c9c9c9", ec=INK, lw=0.3)
    s.rect((105, 2.5, 107, 52.5), fill=WALL, ec=INK, lw=0.4, hatch="//")

    # modules
    s.rect((5, 8, 105, 9.6), fill=GREEN, ec=INK, lw=0.4)
    s.rect((10.3, 17.3, 73.0, 22.3), fill=SELV, ec=INK, lw=0.4)
    s.rect((114.5, 10, 145.5, 28), fill=MAINS, ec=INK, lw=0.4, alpha=0.8)
    s.rect((154, 10, 204, 40), fill=MAINS, ec=INK, lw=0.4, alpha=0.55)
    s.rect((164, 37, 214, 55.5), fill=MAINS, ec=INK, lw=0.4, alpha=0.7)
    s.rect((160, 34, 216, 37), fill=MECH, ec=INK, lw=0.4)

    s.model_text(55, 5, "PCB", size=3.8, color="#1f5f8b")
    s.model_text(41, 24, "ESP32", size=3.6, color="#1f5f8b")
    s.model_text(130, 20, "PZEM", size=3.8, color="#8a1c1c")
    s.model_text(179, 30, "PSU", size=3.8, color="#8a1c1c")
    s.model_text(189, 45, "RELAY", size=3.8, color="#8a1c1c")
    s.model_text(106, 44, "BARRIER", size=3.5, color="#8a1c1c", rotation=90)

    s.dim_h(0, 220, 0, "220", offset=-8)
    s.dim_v(0, 70, 0, "70", offset=-8)
    for z, label in [(8.0, "PCB 8.0"), (9.6, "PCB top 9.6"), (22.3, "ESP32 top 22.3"),
                     (28.0, "PZEM top 28"), (37.0, "Shelf 37"), (55.5, "Relay top 55.5"),
                     (60.0, "Lid 60"), (70.0, "Top 70")]:
        s.dim_v(0, z, 224, label, offset=3, size=3.6)

    s.datum(0, 0, "A"); s.datum(220, 0, "C")
    header(s, "SECTION A-A --- Y = 60",
           "Cut through the carrier, PZEM, PSU and relay. Socket/CT are outside this plane (see SB-009).")
    notes_block(s, [
        "Gray hatch = enclosure wall/lid/barrier; green = PCB; blue = SELV; red = MAINS envelope.",
        "PSU 30 mm envelope intersects shelf Z=34..37; actual tall components are NOT individually modelled.",
        "AABB only: not electrical clearance/creepage. Mains review required."])
    save(s, "SA-008_SECTION_AA", "SECTION A-A")


def section_bb():
    s = Sheet("SECTION B-B --- X = 196.25", "SB-009")
    s.fit((0, 0, 120, 70), area=(34, 102, 380, 258))

    s.rect((0, 0, 120, 2.5), fill=WALL, ec=INK, lw=0.4, hatch="//")
    s.rect((0, 2.5, 2.5, 60), fill=WALL, ec=INK, lw=0.4, hatch="//")
    s.rect((117.5, 2.5, 120, 60), fill=WALL, ec=INK, lw=0.4, hatch="//")
    s.rect((0, 60, 120, 70), fill=WALL, ec=INK, lw=0.4, hatch="//")
    s.rect((0, 59, 120, 60), fill="#c9c9c9", ec=INK, lw=0.3)

    s.rect((71.8, 12.3, 117.2, 57.7), fill=MAINS, ec=INK, lw=0.7)
    s.rect((69.5, 10, 119.5, 60), fill="none", ec=CENTER, lw=0.6, ls=(0, (4, 2)))
    s.circle((94.5, 35), 23.0, ec=CENTER, lw=0.5, ls=(0, (4, 2)))
    for yy in (75.5, 113.5):
        for zz in (16.0, 54.0):
            s.circle((yy, zz), 2.25, ec=CENTER, fill="white", lw=0.45)
            s.circle((yy, zz), 1.65, ec=CENTER, fill="white", lw=0.35)

    s.rect((5, 10, 70, 40), fill=MAINS, ec=INK, lw=0.4, alpha=0.45)
    s.rect((29.5, 37, 70.5, 55.5), fill=MAINS, ec=INK, lw=0.4, alpha=0.55)
    s.rect((10.5, 34, 71, 37), fill=MECH, ec=INK, lw=0.4)

    s.model_text(94.5, 5, "FLANGE 50 x 50", size=3.6, color=CENTER)
    s.model_text(94.5, 30, "SOCKET CAN 45.4", size=3.8, color="#8a1c1c")
    s.model_text(94.5, 62, "4x M4 FIXING", size=3.6, color=CENTER)
    s.model_text(37, 47, "RELAY", size=3.8, color="#8a1c1c")
    s.model_text(35, 25, "PSU", size=3.8, color="#8a1c1c")
    s.model_text(40, 35, "SHELF", size=3.4, color="#8a1c1c")

    s.dim_h(0, 120, 0, "120", offset=-8)
    s.dim_v(0, 70, 0, "70", offset=-8)
    s.dim_v(12.3, 57.7, 4, "45.4", offset=4, size=3.8)
    s.dim_v(10, 60, 123, "50", offset=3, size=3.8)
    s.dim_v(10, 40, 126, "30 PSU", offset=3, size=3.8)
    s.dim_v(37, 55.5, 129, "18.5 RELAY", offset=3, size=3.8)

    s.datum(0, 0, "A"); s.datum(0, 70, "C")
    header(s, "SECTION B-B --- SOCKET / PSU / RELAY",
           "Parametric Y-Z section at X=196.25. Gray = body/lid; red = socket/PSU/relay envelopes.")
    notes_block(s, [
        "Socket can/flange dimensions are ESTIMATED. Rear-wall 0.3 mm and shelf/socket 0.8 mm are MARGINAL.",
        "The 46 mm cutout is in the X=220 wall. The can is drawn as a rectangle in this Y-Z plane.",
        "Measure the socket sample and regenerate the section before printing."])
    save(s, "SB-009_SECTION_BB", "SECTION B-B")


# ---------------------------------------------------------------------------
# Isometric sheets
# ---------------------------------------------------------------------------

def general_assembly():
    s = Sheet("GENERAL ASSEMBLY --- ISOMETRIC", "GA-001")
    # Only the external shell and externally visible features: no internal
    # module boxes floating through a closed enclosure.
    flange = cq.Workplane("YZ").rect(50, 50).extrude(1.5).translate((109.5, 34.5, 35))
    gland = cq.Solid.makeCylinder(11.0, 10.0, cq.Vector(20, 56, 18), cq.Vector(0, 1, 0))
    envelope = _rounded_box(220, 120, 70, 4)
    assembly = envelope.union(flange).union(gland).union(build_usb_cover())
    p = to_global(project(assembly, (1, 1, -1), size=(1800, 1400), hidden=False), offset=(0, 0))
    s.fit(p["bbox"], area=(34, 96, 404, 258))
    for a, b in p["solid"]:
        s.line(a, b, color=INK, lw=0.45)

    s.text(34, 90, "OVERALL 220 x 120 x 70 mm. Top lid, socket flange on the end face, M16 gland at the rear. USB cover is on the front face (FV-004).",
           size=4.2)
    s.text(34, 85, "Modules, carrier, gasket and fasteners are inside; see EX-010, SA-008 and the tables.",
           size=4.2)
    header(s, "GENERAL ASSEMBLY --- ISOMETRIC",
           "Closed assembly; lid fitted. Projection from the parametric CAD. Not a rendering or photo.")
    notes_block(s, [
        "Datum A bottom, B left, C front. Overall envelope 220 x 120 x 70 mm.",
        "Socket can/flange, relay, PZEM and gland dimensions are ESTIMATED; measure samples.",
        "Mechanical concept only. Not a certified electrical enclosure; mains work is HOLD."])
    save(s, "GA-001_GENERAL_ASSEMBLY", "GENERAL ASSEMBLY")


def exploded_view():
    s = Sheet("EXPLODED ASSEMBLY", "EX-010")
    groups = []
    groups.append(("BODY", build_bottom().val(), 0))
    groups.append(("PCB + MODULES", cq.Compound.makeCompound(
        [md and __import__("cadquery").Workplane("XY").box(*comp(c)["size_mm"])
         .translate(tuple(comp(c)["center_cad_mm"])) .val()
         for c in ["PCB-CAR", "U1", "PZEM", "PSU-BOARD", "K1", "RLY-SHELF", "CT1", "PE1"]]), 35))
    groups.append(("GASKET", build_gasket().val(), 75))
    groups.append(("LID", build_top().val(), 95))
    shapes = [shp.translate((0, 0, dz)) for _, shp, dz in groups]
    # four lid screws
    for x in (10, 210):
        for y in (10, 110):
            shapes.append(cq.Solid.makeCylinder(1.6, 16, cq.Vector(x - 110, y - 60, 120), cq.Vector(0, 0, 1)))
    p = to_global(project(cq.Compound.makeCompound(shapes), (1, -1, 1), size=(1600, 1400), hidden=False), offset=(0, 0))
    s.fit(p["bbox"], area=(34, 96, 404, 258))
    for a, b in p["solid"]:
        s.line(a, b, color=INK, lw=0.35)

    xmin, ymin, xmax, ymax = p["bbox"]
    labels = [("LID", 0.78), ("GASKET", 0.62), ("PCB + MODULES", 0.44),
              ("BODY", 0.25)]
    for text, fy in labels:
        tx = xmin + (xmax - xmin) * 0.78
        ty = ymin + (ymax - ymin) * fy
        s.ax.text(*s.p(tx, ty), text, fontsize=4.2, color=INK, ha="left", va="center")
    s.text(34, 90, "Exploded along +Z for clarity. Offsets are illustrative; use SA-008 and the coordinate table for the true Z stack.",
           size=4.2)
    header(s, "EXPLODED ASSEMBLY --- VERTICAL SEPARATION",
           "Body, PCB/modules, gasket, lid and four M3x16 lid screws. Not an assembly sequence.")
    notes_block(s, [
        "Exploded offsets are illustrative, not dimensions. See ENGINEER_ASSEMBLY_INSTRUCTIONS.md for the sequence.",
        "Fasteners: 4x M3x16 lid, 4x M3x8 carrier, 4x M3x8 PZEM, 3x M3x8 PSU, 2x M3x8 shelf, 2x M3x8 key.",
        "Do not use this sheet to infer clearances or torque. See FL-014 and CM-015."])
    save(s, "EX-010_EXPLODED", "EXPLODED ASSEMBLY")


# ---------------------------------------------------------------------------
# Detail sheets
# ---------------------------------------------------------------------------

def pcb_detail():
    s = Sheet("PCB MOUNTING DETAIL --- 100 x 70", "PM-011", scale_text="1.5:1")
    s.fit((0, 0, 110, 80), area=(34, 116, 205, 255))
    s.rect((5, 25, 105, 95), ec=INK, fill=GREEN, lw=0.8)
    for x, y in [(8.5, 28.5), (101.5, 28.5), (8.5, 91.5), (101.5, 91.5)]:
        s.circle((x, y), 4.0, ec=INK, fill="white", lw=0.5)
        s.circle((x, y), 1.6, ec=CENTER, fill="white", lw=0.5)
        s.marker(x, y, f"({x:.1f},{y:.1f})", dx=3, dy=3, size=3.6)
    s.dim_h(5, 105, 25, "100", offset=-6)
    s.dim_v(25, 95, 105, "70", offset=4)
    s.dim_h(8.5, 101.5, 20, "93", offset=-4)
    s.dim_v(28.5, 91.5, 105, "63", offset=3)
    s.model_text(55, 104, "CARRIER PCB 100 x 70 x 1.6", size=4.2)
    s.model_text(55, 99, "4 x 3.2 mm holes; M3x5 insert; 1 mm spacer; M3x8", size=3.8)
    s.model_text(55, 10, "PCB bottom z=8.0; top z=9.6", size=3.8)

    # stack section at right (schematic, exaggerated)
    x0 = 224
    s.text(x0, 250, "MOUNTING STACK (SCHEMATIC)", size=5.5, weight="bold")
    s.text(x0, 245, "Vertical scale exaggerated; not a tolerance drawing.", size=3.8)
    layers = [("M3x5 insert", 5.0, WALL), ("1 mm spacer", 1.0, YELLOW),
              ("PCB 1.6", 1.6, GREEN), ("M3x8 screw", 3.0, "#cccccc")]
    y = 232
    for name, h, col in layers:
        s.ax.add_patch(Rectangle((x0, y), 60, max(h * 7, 4), fc=col, ec=INK, lw=0.4))
        s.text(x0 + 63, y + max(h * 7, 4) / 2, f"{name}", size=4.0, va="center")
        y -= 16
    s.text(x0, 165, "Insert depth 5.5 mm", size=4.0)
    s.text(x0, 160, "Pilot 4.2 mm", size=4.0)
    s.text(x0, 155, "Screw M3x8", size=4.0)
    s.text(x0, 150, "Spacer 1.0 mm prevents bottoming", size=4.0, color="#8a1c1c")
    s.text(x0, 140, "Holes 93 x 63 mm; board 100 x 70 mm.", size=4.0)
    s.text(x0, 135, "Global: X=5..105, Y=25..95, Z=8.0..9.6.", size=4.0)

    s.datum(0, 0, "A"); s.datum(0, 80, "B")
    header(s, "PCB MOUNTING DETAIL --- DATUM A/B",
           "Global X/Y. Carrier outline 100 x 70 mm; hole pattern 93 x 63 mm.")
    notes_block(s, [
        "PCB sits on four 1 mm printed spacers at the carrier bosses; do not omit them.",
        "M3x8 screws must not bottom in the 5 mm inserts. Check by hand before final tightening.",
        "USB end faces the front opening (Y=0). Verify connector alignment before tightening."])
    save(s, "PM-011_PCB_MOUNTING", "PCB MOUNTING")


def oled_deferred():
    s = Sheet("OLED MOUNTING DETAIL --- DEFERRED", "OD-012", scale_text="N/A")
    s.ax.add_patch(Rectangle((20, 150), 380, 90, fill=False, ec=INK, lw=0.8))
    s.text(30, 225, "OLED NOT FITTED IN REV_D_CORE_ONLY", size=12, weight="bold", color="#8a1c1c")
    s.text(30, 215, "DS1 OLED 0.96 inch SSD1306 I2C is DEFERRED to the FULL UI build.", size=6)
    s.text(30, 205, "No OLED opening, window, bracket, connector cutout, or mounting coordinate exists in MECH_R2.", size=5)
    s.text(30, 195, "Do not infer an OLED position from the generic prompt. A new mechanical revision is required.", size=5, color="#8a1c1c")
    s.text(30, 180, "Deferred / not-in-current-BOM items:", size=5, weight="bold")
    items = [("DS1", "OLED SSD1306", "DEFERRED"), ("U5", "DS3231 RTC", "DEFERRED"),
             ("LED1", "External WS2812B", "DEFERRED"), ("J4/J5/J7", "OLED/RTC/RGB connectors", "DEFERRED"),
             ("HLW8012", "Energy meter module", "NOT_IN_CURRENT_BOM"),
             ("PS2", "HLK-10M05", "NOT_IN_CURRENT_BOM"),
             ("U7", "ISO7742", "NOT_IN_CURRENT_BOM"),
             ("NTC1", "Internal NTC", "NOT_IN_CURRENT_BOM")]
    y = 135
    for cid, name, status in items:
        s.text(30, y, f"{cid:10s}  {name:36s}  {status}", size=4.2)
        y -= 7
    s.text(20, 92, "Action: define the OLED mechanical interface only after the FULL UI BOM and display module are selected and measured.", size=4.5)
    s.text(20, 86, "Until then, this sheet is a scope-control drawing, not a mounting drawing.", size=4.5, color="#8a1c1c")
    header(s, "OLED MOUNTING DETAIL --- DEFERRED",
           "Scope-control sheet. REV_D_CORE_ONLY has no OLED, RTC, external RGB, HLW8012, HLK-10M05 or ISO7742.")
    notes_block(s, [
        "Do not cut a display window or add a bracket to the current enclosure.",
        "A new BOM and mechanical revision are required before any OLED geometry is defined.",
        "The generic prompt's OLED/RTC items are not in the current REV_D BOM."])
    save(s, "OD-012_OLED_DEFERRED", "OLED DEFERRED")


def cable_entry_detail():
    s = Sheet("CABLE ENTRY DETAIL --- M16 GLAND", "CE-013")
    s.fit((112, 0, 152, 48), area=(34, 96, 404, 258))

    # Rear wall section: horizontal axis is Y (117.5..120 wall), vertical is Z.
    s.rect((117.5, 0, 120, 45), fill=WALL, ec=INK, lw=0.6, hatch="//")
    s.rect((119, 7, 123, 29), fill=WALL, ec=INK, lw=0.5)             # boss 22 dia x 4
    s.rect((120, 9, 132, 27), fill="#e8e8e8", ec=INK, lw=0.5)         # gland body
    s.rect((132, 7, 137, 29), fill="#d0d0d0", ec=INK, lw=0.5)         # nut
    s.rect((137, 14, 148, 22), fill=YELLOW, ec=INK, lw=0.5)           # cable 8 mm
    s.rect((120, 9.85, 132, 26.15), fill="none", ec=CENTER, lw=0.4, ls=(0, (3, 2)))

    s.model_text(126, 31, "M16 GLAND", size=4.4, color=INK)
    s.model_text(142.5, 23.5, "CABLE 5-10", size=3.6, color=INK)
    s.model_text(121, 4, "BOSS 22 x 4", size=3.4, color=INK)
    s.model_text(118.7, 43, "WALL 2.5", size=3.2, color=INK)

    s.dim_v(7, 29, 119, "22", offset=-4, size=3.8)
    s.dim_h(119, 123, 7, "4", offset=-2, size=3.6)
    s.dim_h(120, 132, 9, "12", offset=-4, size=3.6)
    s.dim_h(117.5, 120, 45, "2.5", offset=2, size=3.4)
    s.text(300, 120, "Thread 16.3 mm", size=4.2)
    s.text(300, 114, "Cable 5-10 mm", size=4.2)
    s.text(300, 108, "Boss 22 dia x 4 mm", size=4.2)
    s.text(300, 102, "Nut across-flats: MEASURE", size=4.2, color="#8a1c1c")

    header(s, "CABLE ENTRY DETAIL --- M16 GLAND",
           "Section through the rear wall at X=130. Boss 22 x 4; thread 16.3; cable 5-10 mm.")
    notes_block(s, [
        "Verify gland thread length and nut clearance before printing. Sealing/IP is UNVERIFIED.",
        "Provide internal strain relief; the cable must not load the PCB or cross the SELV side.",
        "Dimensions from parameters.yaml / KSS AG-16 cart item; measure the received gland."])
    save(s, "CE-013_CABLE_ENTRY", "CABLE ENTRY")


def fastener_location():
    s = Sheet("FASTENER LOCATION --- ALL SCREWS/INSERTS", "FL-014")
    s.fit((0, 0, 220, 120), area=(92, 96, 404, 258))
    rounded_rect(s, 0, 0, 220, 120, 4)
    for h in md.HOLES:
        if h["id"] in {"GASKET-GRV", "LABEL-REC", "SOCKET-CUT"}:
            continue
        s.circle((h["x"], h["y"]), 2.2, ec=CENTER, fill="white", lw=0.4)
    for hid in ("LID-01", "CAR-01", "PZEM-01", "PSU-01", "SOCK-01", "PE-01",
                "USB-01", "RELAY-01", "KEY-01", "BUTTON-01", "RGB-01", "GLAND-01"):
        h = next(x for x in md.HOLES if x["id"] == hid)
        s.marker(h["x"], h["y"], hid, dx=2, dy=3, size=3.2)

    s.text(18, 252, "FASTENER SCHEDULE", size=5.5, weight="bold")
    y = 244
    for f in md.FASTENERS:
        s.text(18, y, f"{f['id']}  {f['description']}", size=3.7)
        s.text(18, y - 3.8, f"qty {f['qty']}   {f['status']}", size=3.5, color="#8a1c1c")
        y -= 10.5
    s.text(18, 145, "HOLE GROUPS", size=4.4, weight="bold")
    groups = [("LID-01..04", "4x M3 lid insert, Z=60"),
              ("CAR-01..04", "4x M3 carrier insert, Z=2.5"),
              ("PZEM-01..04", "4x 2.5 mm pilot, Z=2.5"),
              ("PSU-01..03", "3x 2.5 mm pilot, Z=2.5"),
              ("SOCK-01..04", "4x M4 socket fixing, Z=35"),
              ("RELAY-01..02", "2x 2.5 mm pilot, Z=44"),
              ("KEY-01..02", "2x 2.5 mm pilot, Z=30"),
              ("USB-01..02", "2x M3 insert, axis Y"),
              ("PE-01", "1x M4 through-floor"),
              ("GLAND-01", "1x M16 gland")]
    yy = 138
    for g, note in groups:
        s.text(18, yy, f"{g:14s} {note}", size=3.6)
        yy -= 6.0

    header(s, "FASTENER LOCATION --- ALL SCREWS/INSERTS",
           "Top view. Hole positions are global X/Y; use fastener_schedule.csv for exact values.")
    notes_block(s, [
        "10x M3x5 heat-set inserts: 4 lid, 4 carrier, 2 USB cover. BOM_MECHANICAL.csv says 4; resolve to 10.",
        "M4 socket screws: 4x M4x16 at 38 x 38. PE: M4x12 + nut + washers + ring terminal.",
        "Do not over-torque printed bosses. Insert depth 5.5 mm; carrier uses a 1 mm spacer."])
    save(s, "FL-014_FASTENERS", "FASTENERS")


def clearance_map():
    s = Sheet("CLEARANCE & KEEPOUT MAP", "CM-015")
    s.fit((0, 0, 220, 120), area=(92, 96, 404, 258))
    rounded_rect(s, 0, 0, 220, 120, 4)
    s.rect((2.5, 2.5, 106, 117.5), fill=SELV_FILL, ec="none", alpha=0.55)
    s.rect((106, 2.5, 217.5, 117.5), fill=MAINS_FILL, ec="none", alpha=0.45)
    s.rect((105, 10, 107, 110), fill="#cfcfcf", ec=INK, lw=0.5)
    for c in md.COMPONENTS:
        if c["id"] in {"ENC-BOT", "ENC-LID", "GSK-01", "SPACER-M3"}:
            continue
        col = "#8a1c1c" if c["domain"] == "MAINS" else "#1f5f8b"
        s.rect(c["bbox_global_mm"], ec=col, fill=None, lw=0.45, ls=(0, (2, 1)))

    crit = [("Socket can / rear wall 0.3 mm", 210, 112),
            ("Relay shelf / socket 0.8 mm", 200, 68),
            ("Relay / socket 1.3 mm", 205, 70),
            ("PSU / socket 1.8 mm", 205, 60),
            ("Socket / BLX-A 3.55 mm", 196, 30),
            ("Shelf / BLX-A 4.4 mm", 188, 25)]
    for i, (_, x, y) in enumerate(crit, 1):
        numbered_marker(s, x, y, i, r=2.0)

    s.text(18, 252, "CRITICAL CLEARANCES", size=5.0, weight="bold")
    s.text(18, 247, "COARSE AABB ONLY", size=3.8, color="#8a1c1c", weight="bold")
    y = 238
    for i, (text, _, _) in enumerate(crit, 1):
        s.text(18, y, f"{i}. {text}", size=3.8)
        y -= 9
    s.text(18, 172, "VERDICTS", size=4.4, weight="bold")
    s.text(18, 166, "94 PASS_COARSE", size=3.7)
    s.text(18, 160, "9 EXEMPT_INTENDED_CONTACT", size=3.7)
    s.text(18, 154, "3 MARGINAL", size=3.7, color="#8a1c1c")
    s.text(18, 148, "4 REVIEW", size=3.7, color="#8a1c1c")
    s.text(18, 142, "0 FAIL_AABB_OVERLAP", size=3.7)
    s.text(18, 130, "Not electrical", size=4.0, color="#8a1c1c", weight="bold")
    s.text(18, 125, "clearance or creepage.", size=4.0, color="#8a1c1c")

    header(s, "CLEARANCE & KEEPOUT MAP",
           "Coarse AABB only. See clearance_report.csv. MARGINAL/REVIEW items require measurement.")
    notes_block(s, [
        "Numbers 1-6 mark the critical pairs listed at left. The boxes are simplified envelopes, not solids.",
        "Socket/rear wall 0.3 mm and shelf/socket 0.8 mm are MARGINAL; PSU/shelf overlap is UNVERIFIED.",
        "AABB checks are not a tolerance stack, electrical clearance, creepage or safety calculation."])
    save(s, "CM-015_CLEARANCE", "CLEARANCE")


def coordinate_master():
    s = Sheet("COORDINATE MASTER SHEET", "CS-016", scale_text="N/A")

    def holes_table(x0, y0, data, title):
        s.text(x0, y0, title, size=4.6, weight="bold")
        cols = [0, 14, 27, 40, 52, 61]
        for x, label in zip(cols, ["ID", "X", "Y", "Z", "dia", "feature"]):
            s.text(x0 + x, y0 - 5, label, size=3.8, weight="bold")
        y = y0 - 10
        for h in data:
            s.text(x0 + cols[0], y, h["id"], size=3.5)
            s.text(x0 + cols[1], y, f"{h['x']:.1f}", size=3.5)
            s.text(x0 + cols[2], y, f"{h['y']:.1f}", size=3.5)
            s.text(x0 + cols[3], y, f"{h['z']:.1f}", size=3.5)
            s.text(x0 + cols[4], y, f"{h['diameter_mm']:.1f}", size=3.5)
            s.text(x0 + cols[5], y, h["feature"][:28], size=3.4)
            y -= 4.4

    holes_table(18, 252, md.HOLES[:16], "MOUNTING / FEATURE HOLES 1/2")
    holes_table(212, 252, md.HOLES[16:], "MOUNTING / FEATURE HOLES 2/2")

    s.text(18, 172, "COMPONENT CENTERS (global mm)", size=4.6, weight="bold")
    cols = [0, 26, 42, 58, 74, 132]
    for x, label in zip(cols, ["ID", "X", "Y", "Z", "size (mm)", "status"]):
        s.text(18 + x, 167, label, size=3.8, weight="bold")
    y = 160
    half = 11
    for c in md.COMPONENTS[:half]:
        s.text(18 + cols[0], y, c["id"], size=3.5)
        s.text(18 + cols[1], y, f"{c['center_global_mm'][0]:.1f}", size=3.5)
        s.text(18 + cols[2], y, f"{c['center_global_mm'][1]:.1f}", size=3.5)
        s.text(18 + cols[3], y, f"{c['center_global_mm'][2]:.1f}", size=3.5)
        s.text(18 + cols[4], y, f"{c['size_mm'][0]:.1f} x {c['size_mm'][1]:.1f} x {c['size_mm'][2]:.1f}", size=3.4)
        s.text(18 + cols[5], y, c["status"], size=3.4)
        y -= 5.0

    x2 = 212
    s.text(x2, 172, "COMPONENT CENTERS 2/2", size=4.6, weight="bold")
    for x, label in zip([0, 24, 38, 52, 66, 124], ["ID", "X", "Y", "Z", "size (mm)", "status"]):
        s.text(x2 + x, 167, label, size=3.8, weight="bold")
    y = 160
    for c in md.COMPONENTS[half:]:
        s.text(x2, y, c["id"], size=3.5)
        s.text(x2 + 24, y, f"{c['center_global_mm'][0]:.1f}", size=3.5)
        s.text(x2 + 38, y, f"{c['center_global_mm'][1]:.1f}", size=3.5)
        s.text(x2 + 52, y, f"{c['center_global_mm'][2]:.1f}", size=3.5)
        s.text(x2 + 66, y, f"{c['size_mm'][0]:.1f} x {c['size_mm'][1]:.1f} x {c['size_mm'][2]:.1f}", size=3.4)
        s.text(x2 + 124, y, c["status"], size=3.4)
        y -= 5.0

    s.text(18, 100, "Origin: left-bottom-front outer corner. Datum A bottom (Z=0), B left (X=0), C front (Y=0).", size=4.0)
    s.text(18, 94, "CAD transform: X = x_cad + 110, Y = y_cad + 60, Z = z_cad. Full CSV in 06_COORDINATE_TABLES.", size=4.0)
    s.text(18, 88, "This sheet is generated from the same data model as the CSV/JSON tables and the PDF appendix.", size=4.0)
    s.text(18, 85, "Do not use these coordinates for mains work without measurement and engineering review.", size=4.0, color="#8a1c1c")

    header(s, "COORDINATE MASTER --- GLOBAL X/Y/Z (mm)",
           "32 holes/features and 21 placement entries. Read with the CSV tables; do not scale from the sheet.")
    notes_block(s, [
        "Status: DESIGN_DEFINED, DATASHEET, ESTIMATED, UNVERIFIED or BLOCKED. No value is physically verified.",
        "Socket, relay, PZEM, BLX-A, gland and gasket dimensions still require sample measurement.",
        "PROVISIONAL - MEASUREMENT REQUIRED. Not for fabrication or mains use."])
    save(s, "CS-016_COORDINATE_MASTER", "COORDINATE MASTER")


def main():
    top_view()
    bottom_view()
    front_view()
    rear_view()
    left_view()
    right_view()
    general_assembly()
    section_aa()
    section_bb()
    exploded_view()
    pcb_detail()
    oled_deferred()
    cable_entry_detail()
    fastener_location()
    clearance_map()
    coordinate_master()


if __name__ == "__main__":
    main()
