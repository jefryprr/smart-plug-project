import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / ".venv" / "Lib" / "site-packages"))
sys.path.append(str(Path(__file__).resolve().parent))
import pcbnew
import drawing_lib as dl

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "assembly_documentation"
KICAD_CLI = ROOT / "tools" / "kicad" / "bin" / "kicad-cli.exe"
MM_TO_PT = 72.0 / 25.4
DATE = "2026-12-04"
BOARDS = {
    "CARRIER": {
        "title": "CARRIER SELV",
        "board": "SMART-PLUG-V2 CARRIER SELV 100x70",
        "pcb": ROOT / "hardware/kicad/smartplug.kicad_pcb",
        "inv": DOC / "01_carrier_pcb/13_source_data/CARRIER_inventory.json",
        "base": DOC / "01_carrier_pcb",
        "rev": "REV_D_CORE_ONLY / FAB_RULES_2026-11-28",
        "status": "PROVISIONAL — SELV ONLY",
    },
    "PSU": {
        "title": "PSU REV D",
        "board": "SMART-PLUG-V2 PSU 50x65",
        "pcb": ROOT / "hardware/kicad/psu_rev_d.kicad_pcb",
        "inv": DOC / "02_psu_pcb/13_source_data/PSU_inventory.json",
        "base": DOC / "02_psu_pcb",
        "rev": "REV_D_CORE_ONLY",
        "status": "PROVISIONAL — MAINS HAZARD",
    },
}


def load(key):
    cfg = BOARDS[key]
    board = pcbnew.LoadBoard(str(cfg["pcb"]))
    inv = json.loads(cfg["inv"].read_text())
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    items = [{"item": i, "rec": rec, "fp": fps[rec["ref"]]} for i, rec in enumerate(sorted(inv["footprints"], key=lambda r: dl.natural_key(r["ref"])), 1)]
    return cfg, board, inv, fps, items


def meta(key, cfg, inv, title, drawing_no, size, scale, sheet="1 / 1"):
    return {
        "project": "SMART-PLUG-V2",
        "board": cfg["board"],
        "title": title,
        "drawing_no": drawing_no,
        "pcb_rev": cfg["rev"],
        "doc_rev": "A",
        "date": DATE,
        "scale": scale,
        "sheet": sheet,
        "size": size,
        "source_file": str(cfg["pcb"].relative_to(ROOT)).replace("\\", "/"),
        "source_sha": inv["sha256"],
        "status": cfg["status"],
    }


def emit(key, base_path, size, draw_fn, png_dpi=160):
    base_path.parent.mkdir(parents=True, exist_ok=True)
    for kind in ("pdf", "svg"):
        sheet = dl.sheet_for(base_path.with_suffix(f".{kind}"), size, kind)
        draw_fn(sheet)
        sheet.save()
    import pymupdf
    pdf = base_path.with_suffix(".pdf")
    doc = pymupdf.open(pdf)
    pix = doc[0].get_pixmap(dpi=png_dpi)
    png = base_path.with_suffix(".png")
    pix.save(png)
    print("wrote", base_path.name, "pdf/svg/png", flush=True)


def header(sheet, cfg, title, subtitle=None):
    dl.draw_border(sheet)
    sheet.text(15, 20, "SMART-PLUG-V2  |  " + title, size=4.0, bold=True)
    if subtitle:
        sheet.text(15, 26, subtitle, size=2.4)
    sheet.text(15, sheet.h - 5, cfg["status"] + "  |  NOT FOR FABRICATION WITHOUT ENGINEERING REVIEW", size=1.8, bold=True)


def component_table_rows(items):
    rows = [["#", "REF", "VALUE", "PACKAGE", "CLASS"]]
    for item in items:
        rec = item["rec"]
        rows.append([item["item"], rec["ref"], rec["value"], rec["footprint"], rec["classification"].replace("PCB_FEATURE_", "")])
    return rows


def draw_assembly(sheet, key, side):
    cfg, board, inv, fps, items = load(key)
    title = ("FRONT" if side == "F" else "BACK") + " ASSEMBLY DRAWING"
    header(sheet, cfg, cfg["title"] + " — " + title, "Orthographic view from " + ("front" if side == "F" else "back / solder side") + "  |  units: mm")
    area = (15, 50, 255, 205)
    table_area = (280, 50, 125, 205)
    tf = dl.BoardTransform(board, area, mirror=(side == "B"), margin=8)
    dl.draw_board_outline(sheet, board, tf)
    dl.draw_pads(sheet, board, tf, side, "assembly")
    dl.draw_graphics(sheet, board, tf, side, include_silk=True, include_fab=True)
    if side == "F":
        dl.draw_pin1_markers(sheet, board, tf, "F", label=False, only_refs={"J1A", "J1B", "J2", "J3", "J6", "J8", "U9", "JP1"})
        dl.draw_refdes_labels(sheet, board, tf, area, font_size=2.0, table_area=table_area)
    else:
        tht_refs = {fp.GetReference() for fp in board.GetFootprints() if any(p.GetDrillSize().x > 0 or p.GetDrillSize().y > 0 for p in fp.Pads())}
        dl.draw_pin1_markers(sheet, board, tf, "B", label=False, only_refs={"J1A", "J1B", "J2", "J3", "J6", "J8", "U9"})
        dl.draw_refdes_labels(sheet, board, tf, area, font_size=2.0, table_area=table_area, only_refs=tht_refs)
    dl.draw_legend(sheet, 15, 28, 120, 18)
    rows = component_table_rows(items)
    dl.draw_table(sheet, rows, table_area[0], table_area[1], [9, 18, 34, 44, 20], row_height=5.4, font_size=1.9)
    dl.draw_title_block(sheet, meta(key, cfg, inv, title, f"{key}-01-{side}", "A3", f"{tf.scale:.2f}:1"), 280, 260, 125, 27)
    sheet.text(15, 287, "Assembly drawing generated from the native KiCad PCB; geometry is not redrawn by hand.", size=1.7)
    if side == "B":
        sheet.text(15, 290, "Back view is mirrored from the front coordinate system; text remains readable. Only THT/solder-side features are called out.", size=1.7)


def draw_placement_table(sheet, key):
    cfg, board, inv, fps, items = load(key)
    header(sheet, cfg, cfg["title"] + " — COMPONENT PLACEMENT TABLE", "Item numbers match the placement diagram balloons.")
    rows = component_table_rows(items)
    dl.draw_table(sheet, rows, 15, 45, [12, 28, 70, 90, 45], row_height=6.0, font_size=2.1)
    dl.draw_title_block(sheet, meta(key, cfg, inv, "COMPONENT PLACEMENT TABLE", f"{key}-02-T", "A3", "NTS"), 280, 260, 125, 27)
    sheet.text(15, 287, "Use this table with the separate placement diagram; do not use the table alone to infer polarity.", size=1.8)


def draw_placement(sheet, key):
    cfg, board, inv, fps, items = load(key)
    header(sheet, cfg, cfg["title"] + " — COMPONENT PLACEMENT DIAGRAM", "Balloon numbers correspond to the component table (separate A4 sheet).")
    area = (42, 42, 336, 218)
    tf = dl.BoardTransform(board, area, mirror=False, margin=6)
    dl.draw_board_outline(sheet, board, tf)
    dl.draw_pads(sheet, board, tf, "F", "assembly")
    dl.draw_graphics(sheet, board, tf, "F", include_silk=True, include_fab=True)
    dl.draw_balloons_perimeter(sheet, board, tf, items, area)
    dl.draw_legend(sheet, 15, 27, 120, 15)
    dl.draw_title_block(sheet, meta(key, cfg, inv, "COMPONENT PLACEMENT DIAGRAM", f"{key}-02", "A3", f"{tf.scale:.2f}:1"), 280, 260, 125, 27)
    sheet.text(15, 287, "Balloons are placed in the margins; leader lines point to the footprint centre. Verify polarity in the orientation sheet.", size=1.7)


def draw_pad_map(sheet, key, mode):
    cfg, board, inv, fps, items = load(key)
    titles = {
        "front_smd": "FRONT SMD SOLDER PAD MAP",
        "front_tht": "FRONT THT INSERTION MAP",
        "back_tht": "BACK THT SOLDER JOINT MAP",
        "jumper_tp": "JUMPER AND TEST POINT MAP",
    }
    title = titles[mode]
    header(sheet, cfg, cfg["title"] + " — " + title, "Pad geometry from KiCad; vias are not soldering targets.")
    area = (15, 50, 255, 205)
    table_area = (280, 50, 125, 205)
    side = "B" if mode == "back_tht" else "F"
    tf = dl.BoardTransform(board, area, mirror=(side == "B"), margin=8)
    dl.draw_board_outline(sheet, board, tf)
    dl.draw_pads(sheet, board, tf, side, "padmap")
    dl.draw_graphics(sheet, board, tf, side, include_silk=True, include_fab=False)

    def pred(fp, pad):
        ref = fp.GetReference()
        if mode == "front_smd":
            return (pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and pad.IsOnLayer(pcbnew.F_Cu)
                    and not ref.startswith("FID") and not ref.startswith("H") and ref not in {"JP1", "TP1", "TP2", "TP4", "TP5"})
        if mode == "front_tht":
            return pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and pad.IsOnLayer(pcbnew.F_Cu)
        if mode == "back_tht":
            return pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and pad.IsOnLayer(pcbnew.B_Cu)
        return ref in {"JP1", "TP1", "TP2", "TP4", "TP5"}

    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if not pred(fp, pad):
                continue
            poly = pad.GetEffectivePolygon(pcbnew.B_Cu if side == "B" else pcbnew.F_Cu)
            for i in range(poly.OutlineCount()):
                o = poly.Outline(i)
                pts = [(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]
                sheet.polygon([tf(x, y) for x, y in pts], width=0.3, color="#c00000", fill="#fff2cc")
            p = pad.GetPosition()
            x, y = tf(p.x / 1e6, p.y / 1e6)
            sheet.text(x, y - 1.4, str(pad.GetNumber()), size=1.4, anchor="middle", color="#800000", bold=True)

    rows = [["REF", "PADS", "TYPE", "NOTE"]]
    if mode == "front_smd":
        for item in items:
            ref = item["rec"]["ref"]
            n = sum(1 for p in item["fp"].Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.IsOnLayer(pcbnew.F_Cu))
            if n and not ref.startswith("FID") and not ref.startswith("H") and ref not in {"JP1", "TP1", "TP2", "TP4", "TP5"}:
                rows.append([ref, n, "SMD", "reflow / hand solder"])
    elif mode in {"front_tht", "back_tht"}:
        for item in items:
            n = sum(1 for p in item["fp"].Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and p.IsOnLayer(pcbnew.F_Cu if mode == "front_tht" else pcbnew.B_Cu))
            if n:
                rows.append([item["rec"]["ref"], n, "THT", "insert / solder both sides"])
    else:
        for item in items:
            if item["rec"]["ref"] in {"JP1", "TP1", "TP2", "TP4", "TP5"}:
                rows.append([item["rec"]["ref"], item["rec"]["value"], "jumper/test", "do not solder unless instructed"])
    dl.draw_table(sheet, rows, table_area[0], table_area[1], [24, 16, 22, 63], row_height=6.0, font_size=1.9)
    dl.draw_title_block(sheet, meta(key, cfg, inv, title, f"{key}-04-{mode}", "A3", f"{tf.scale:.2f}:1"), 280, 260, 125, 27)
    sheet.text(15, 287, "Highlighted pads are the intended soldering/insertion points. Fiducials, mounting holes and vias are not solder targets.", size=1.7)


def draw_pad_map_1to1(sheet, key):
    cfg, board, inv, fps, items = load(key)
    header(sheet, cfg, cfg["title"] + " — FRONT PAD MAP 1:1", "Print at 100% / actual size. Do not use fit-to-page.")
    area = (15, 35, 267, 150) if key == "CARRIER" else (60, 35, 177, 150)
    tf = dl.BoardTransform(board, area, mirror=False, margin=3, scale=1.0)
    dl.draw_board_outline(sheet, board, tf, width=0.3)
    dl.draw_pads(sheet, board, tf, "F", "padmap")
    dl.draw_graphics(sheet, board, tf, "F", include_silk=True, include_fab=False)
    dl.draw_pin1_markers(sheet, board, tf, "F", label=True, only_refs={"J1A", "J1B", "J2", "J3", "J6", "J8", "U9", "PS1", "TB1", "TB2"})
    # calibration bars
    x0, y0 = 15, 195
    sheet.line(x0, y0, x0 + 10, y0, width=0.4, color="#000000")
    sheet.line(x0, y0 - 1, x0, y0 + 1, width=0.3, color="#000000")
    sheet.line(x0 + 10, y0 - 1, x0 + 10, y0 + 1, width=0.3, color="#000000")
    sheet.text(x0 + 5, y0 - 3, "10 mm", size=1.8, anchor="middle")
    sheet.line(x0 + 20, y0, x0 + 70, y0, width=0.4, color="#000000")
    sheet.line(x0 + 20, y0 - 1, x0 + 20, y0 + 1, width=0.3, color="#000000")
    sheet.line(x0 + 70, y0 - 1, x0 + 70, y0 + 1, width=0.3, color="#000000")
    sheet.text(x0 + 45, y0 - 3, "50 mm", size=1.8, anchor="middle")
    dl.draw_title_block(sheet, meta(key, cfg, inv, "FRONT PAD MAP 1:1", f"{key}-04-1TO1", "A4", "1:1"), 155, 160, 125, 35)
    sheet.text(15, 205, "Calibration: if the 50 mm bar is not 50 mm on paper, the printer scaled the page. Do not solder from a scaled copy.", size=1.8)


def draw_mechanical(sheet, key):
    cfg, board, inv, fps, items = load(key)
    header(sheet, cfg, cfg["title"] + " — MECHANICAL DIMENSION DRAWING", "Dimensions from Edge.Cuts and pad centres; no fabrication tolerance added.")
    area = (15, 55, 255, 195)
    table_area = (280, 55, 125, 195)
    polys = dl.board_polygons(board)
    xs = [p[0] for poly in polys for p in poly]
    ys = [p[1] for poly in polys for p in poly]
    actual_w = max(xs) - min(xs)
    actual_h = max(ys) - min(ys)
    tf = dl.BoardTransform(board, area, mirror=False, margin=18, scale=2.4 if key == "CARRIER" else 3.0)
    dl.draw_board_outline(sheet, board, tf, width=0.35)
    # mounting holes
    holes = sorted([fp for fp in board.GetFootprints() if fp.GetReference().startswith("H")], key=lambda fp: dl.natural_key(fp.GetReference()))
    rows = [["HOLE", "X mm", "Y mm", "DIA mm", "TYPE"]]
    for fp in holes:
        pad = list(fp.Pads())[0]
        p = pad.GetPosition()
        d = pad.GetDrillSize().x / 1e6
        x, y = tf(p.x / 1e6, p.y / 1e6)
        sheet.circle(x, y, max(2.0, d / 2 * tf.scale), width=0.3, color="#000000")
        sheet.line(x - 3, y, x + 3, y, width=0.15, color="#000000")
        sheet.line(x, y - 3, x, y + 3, width=0.15, color="#000000")
        rows.append([fp.GetReference(), round(p.x / 1e6, 2), round(p.y / 1e6, 2), round(d, 2), "NPTH"])
    # overall dimensions
    x0, y0 = tf(0, 0)
    x1, y1 = tf(inv["width_mm"], inv["height_mm"])
    dl.dim_h(sheet, x0, x1, y1 + 6, f"{actual_w:.1f} mm", offset=9)
    dl.dim_v(sheet, y0, y1, x0 - 6, f"{actual_h:.1f} mm", offset=9)
    # datum
    sheet.circle(x0, y0, 1.0, width=0.2, color="#000000", fill="#000000")
    sheet.text(x0 - 2, y0 + 4, "DATUM 0,0", size=1.7)
    if key == "PSU":
        # slot x=19..21, y=0..45
        sx0, sy0 = tf(19, 0)
        sx1, sy1 = tf(21, 45)
        dl.dim_h(sheet, sx0, sx1, sy1 + 5, "2.0 mm slot", offset=7)
        dl.dim_v(sheet, sy0, sy1, sx0 - 5, "45.0 mm", offset=7)
        sheet.text(sx0 - 8, sy1 + 18, "NON-PLATED ROUTED SLOT", size=1.7, bold=True)
    dl.draw_table(sheet, rows, table_area[0], table_area[1], [18, 20, 20, 22, 45], row_height=6.5, font_size=1.9)
    dl.draw_title_block(sheet, meta(key, cfg, inv, "MECHANICAL DIMENSIONS", f"{key}-06", "A3", f"{tf.scale:.2f}:1"), 280, 260, 125, 27)
    sheet.text(15, 287, "Datum at board lower-left. Mounting holes are NPTH; do not plate. PSU slot must remain non-plated.", size=1.7)


def write_dxf(key):
    import ezdxf
    cfg, board, inv, fps, items = load(key)
    out = cfg["base"] / "06_mechanical_drawings" / f"{key}_06_Mechanical_Dimensions.dxf"
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    for name, color in (("OUTLINE", 7), ("HOLES", 1), ("SLOT", 5), ("DIMENSIONS", 3), ("TEXT", 7), ("DATUM", 2)):
        if name not in doc.layers:
            doc.layers.new(name, dxfattribs={"color": color})
    polys = dl.board_polygons(board)
    for poly in polys:
        msp.add_lwpolyline(poly, close=True, dxfattribs={"layer": "OUTLINE"})
    holes = sorted([fp for fp in board.GetFootprints() if fp.GetReference().startswith("H")], key=lambda fp: dl.natural_key(fp.GetReference()))
    for fp in holes:
        pad = list(fp.Pads())[0]
        p = pad.GetPosition()
        d = pad.GetDrillSize().x / 1e6
        msp.add_circle((p.x / 1e6, p.y / 1e6), d / 2, dxfattribs={"layer": "HOLES"})
        msp.add_text(fp.GetReference(), height=2.0, dxfattribs={"layer": "TEXT"}).set_placement((p.x / 1e6 + 2, p.y / 1e6 + 2))
    xs = [p[0] for poly in polys for p in poly]
    ys = [p[1] for poly in polys for p in poly]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    msp.add_text(f"ACTUAL BOARD {w:.1f} x {h:.1f} mm", height=3.0, dxfattribs={"layer": "TEXT"}).set_placement((0, -8))
    msp.add_text(f"SOURCE {cfg['pcb'].name} SHA256 {inv['sha256'][:16]}...", height=1.6, dxfattribs={"layer": "TEXT"}).set_placement((0, -12))
    msp.add_text(f"PCB REV {cfg['rev']}  DOC REV A  {DATE}", height=1.6, dxfattribs={"layer": "TEXT"}).set_placement((0, -15))
    if key == "PSU":
        msp.add_text("NON-PLATED ROUTED SLOT x=19..21 y=0..45 (2.0 mm wide)", height=2.0, dxfattribs={"layer": "SLOT"}).set_placement((19, 48))
    doc.saveas(out)
    print("wrote", out, flush=True)


def draw_orientation_panel(sheet, board, fp, rect, panel_title, note):
    x, y, w, h = rect
    sheet.rect(x, y, w, h, width=0.25, color="#000000")
    sheet.text(x + 2, y + 5, panel_title, size=2.4, bold=True)
    bb = fp.GetBoundingBox(False, False)
    min_x, min_y = bb.GetX() / 1e6, bb.GetY() / 1e6
    max_x, max_y = min_x + bb.GetWidth() / 1e6, min_y + bb.GetHeight() / 1e6
    area = (x + 3, y + 9, w - 6, h - 20)
    tf = dl.RegionTransform(min_x - 1, min_y - 1, max_x + 1, max_y + 1, area, margin=2)
    # board area background
    sheet.rect(area[0], area[1], area[2], area[3], width=0.1, color="#cccccc", fill="#fafafa")
    for pad in fp.Pads():
        poly = pad.GetEffectivePolygon(pcbnew.F_Cu if fp.GetLayer() == pcbnew.F_Cu else pcbnew.B_Cu)
        for i in range(poly.OutlineCount()):
            o = poly.Outline(i)
            pts = [(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]
            sheet.polygon([tf(px, py) for px, py in pts], width=0.15, color="#555555", fill="#e6e6e6")
        p = pad.GetPosition()
        px, py = tf(p.x / 1e6, p.y / 1e6)
        sheet.text(px, py - 1.1, str(pad.GetNumber()), size=1.3, anchor="middle", bold=True)
        if pad.GetDrillSize().x > 0:
            sheet.circle(px, py, max(0.8, pad.GetDrillSize().x / 2e6 * tf.scale), width=0.1, color="#000000", fill="#ffffff")
    for item in fp.GraphicalItems():
        if item.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab, pcbnew.F_SilkS, pcbnew.B_SilkS):
            dl._draw_item(sheet, item, tf, "#333333" if item.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab) else "#000000", 0.15, None)
    pad1 = fp.FindPadByNumber("1")
    if pad1:
        p = pad1.GetPosition()
        px, py = tf(p.x / 1e6, p.y / 1e6)
        sheet.circle(px, py, 1.0, width=0.2, color="#000000", fill="#000000")
        sheet.text(px + 1.2, py - 1.2, "PIN 1", size=1.4, bold=True)
    sheet.text(x + 2, y + h - 6, note, size=1.5)


def draw_orientation(sheet, key):
    cfg, board, inv, fps, items = load(key)
    header(sheet, cfg, cfg["title"] + " — ORIENTATION & POLARITY", "Close-up views are generated from the actual footprint/pad geometry.")
    if key == "CARRIER":
        refs = ["C1", "Q1", "U9", "J1A", "J2", "JP1"]
    else:
        refs = ["C1", "D1", "F1", "MOV1", "TF1", "PS1", "TB1", "J5"]
    notes = {
        "C1": "Electrolytic: positive pad is the +5V pad. Verify body stripe against pad 1 before soldering.",
        "Q1": "SOT-23 MOSFET: pin 1 = gate, pin 2 = source, pin 3 = drain. Verify AO3400A marking.",
        "U9": "DIP socket + SOP-14 adapter: adapter pin 1 must map to PCB pad 1. Continuity-check the stack.",
        "J1A": "1x22 socket, 2.54 mm pitch, 22.86 mm row spacing. Pin 1 is marked; USB/antenna orientation matters.",
        "J2": "JST-XH 4-pin: pin 1 is intentionally NC; verify PZEM V4 harness pinout.",
        "JP1": "Solder jumper: default open. Do not bridge unless PSU/USB power configuration is approved.",
        "D1": "HOLD: SMBJ5.0A TVS. Pad 1 is +5V (cathode); verify marking and schematic before soldering.",
        "F1": "BLX-A fuse holder: orientation is mechanical; fuse is a separate part. Verify holder pin spacing.",
        "MOV1": "MOV 10D271K: not polarized. Verify disc diameter, lead pitch, and rating.",
        "TF1": "Thermal cutoff: not polarized. Verify 96 C marking and lead pitch; do not overheat during soldering.",
        "PS1": "HLK-5M05: HOLD. Verify AC/DC pin identities against the official datasheet before insertion.",
        "TB1": "Terminal block: pin 1 = N, pin 2 = L per board net. Verify wire polarity and rating.",
        "J5": "JST-XH 2-pin: pin 1 = +5V, pin 2 = GND. Verify keying.",
    }
    cols, rows = (3, 2) if key == "CARRIER" else (4, 2)
    margin_x, margin_y = 12, 45
    pw = (sheet.w - 2 * margin_x - (cols - 1) * 6) / cols
    ph = 78
    for i, ref in enumerate(refs):
        fp = fps[ref]
        c, r = i % cols, i // cols
        x = margin_x + c * (pw + 6)
        y = margin_y + r * (ph + 6)
        draw_orientation_panel(sheet, board, fp, (x, y, pw, ph), f"{ref} — {fp.GetValue()}", notes.get(ref, "Verify orientation against the footprint and datasheet."))
    dl.draw_title_block(sheet, meta(key, cfg, inv, "ORIENTATION & POLARITY", f"{key}-05", "A3", "DETAIL"), 280, 260, 125, 27)
    sheet.text(15, 287, "HOLD / VERIFY notes are not assembly approval. Do not solder a component whose polarity is unverified.", size=1.8, bold=True)


def native_silkscreen(key, side):
    cfg, board, inv, fps, items = load(key)
    out = cfg["base"] / "03_silkscreen"
    out.mkdir(parents=True, exist_ok=True)
    tmp = ROOT / "assembly_documentation" / "_tmp" / f"{key}_{side}_silk"
    tmp.mkdir(parents=True, exist_ok=True)
    layer = "F.SilkS,Edge.Cuts" if side == "F" else "B.SilkS,Edge.Cuts"
    svg = tmp / f"{key}_{side}_Silkscreen.svg"
    cmd = [str(KICAD_CLI), "pcb", "export", "svg", "--output", str(svg), "--layers", layer, "--mode-single", "--fit-page-to-board", "--exclude-drawing-sheet", "--black-and-white", "--check-zones"]
    if side == "B":
        cmd.append("--mirror")
    cmd.append(str(cfg["pcb"]))
    subprocess.run(cmd, check=True, capture_output=True)
    text = svg.read_text(encoding="utf-8")
    text = text[text.find("<svg"):]
    clean = tmp / f"{key}_{side}_Silkscreen_clean.svg"
    clean.write_text(text, encoding="utf-8")
    native_out = out / f"{key}_03_{'Front' if side == 'F' else 'Back'}_Silkscreen_NATIVE.svg"
    shutil.copy2(clean, native_out)
    from svglib.svglib import svg2rlg
    from reportlab.graphics import renderPDF
    drawing = svg2rlg(str(clean))
    # compose A4 sheet with title block
    sheet = dl.PDFSheet(out / f"{key}_03_{'Front' if side == 'F' else 'Back'}_Silkscreen_Sheet.pdf", *dl.PAGE_A4)
    dl.draw_border(sheet)
    sheet.text(12, 18, "SMART-PLUG-V2  |  " + cfg["board"] + "  |  " + ("FRONT" if side == "F" else "BACK") + " PRODUCTION SILKSCREEN", size=3.2, bold=True)
    # native drawing is 100x70 mm at 72 dpi points; place 1:1
    dw = drawing.width / MM_TO_PT
    dh = drawing.height / MM_TO_PT
    px = (sheet.w - dw) / 2
    py = 32
    sheet.c.saveState()
    sheet.c.translate(px * MM_TO_PT, (sheet.h - py - dh) * MM_TO_PT)
    renderPDF.draw(drawing, sheet.c, 0, 0, showBoundary=0)
    sheet.c.restoreState()
    dl.draw_title_block(sheet, meta(key, cfg, inv, "PRODUCTION SILKSCREEN — " + ("FRONT" if side == "F" else "BACK"), f"{key}-03-{side}", "A4", "1:1"), 155, 160, 130, 35)
    sheet.text(12, 194, "ORIGINAL PRODUCTION SILKSCREEN — do not alter. Back view is mirrored for reading from the solder side.", size=1.7)
    sheet.text(12, 198, "This sheet is a documentation copy; the native SVG is the production reference.", size=1.7)
    sheet.save()
    import pymupdf
    doc = pymupdf.open(sheet.path)
    pix = doc[0].get_pixmap(dpi=180)
    pix.save(out / f"{key}_03_{'Front' if side == 'F' else 'Back'}_Silkscreen_Sheet.png")
    print("wrote silkscreen", key, side, flush=True)


def main():
    for key in BOARDS:
        cfg = BOARDS[key]
        for side in ("F", "B"):
            emit(key, cfg["base"] / "01_assembly_drawings" / f"{key}_01_{'Front' if side == 'F' else 'Back'}_Assembly_A3", dl.PAGE_A3, lambda s, k=key, sd=side: draw_assembly(s, k, sd))
        emit(key, cfg["base"] / "02_component_placement" / f"{key}_02_Component_Placement_A3", dl.PAGE_A3, lambda s, k=key: draw_placement(s, k))
        emit(key, cfg["base"] / "02_component_placement" / f"{key}_02_Placement_Table_A3", dl.PAGE_A3, lambda s, k=key: draw_placement_table(s, k))
        for mode in ("front_smd", "front_tht", "back_tht", "jumper_tp"):
            emit(key, cfg["base"] / "04_solder_pad_maps" / f"{key}_04_{mode}", dl.PAGE_A3, lambda s, k=key, m=mode: draw_pad_map(s, k, m))
        emit(key, cfg["base"] / "04_solder_pad_maps" / f"{key}_04_Front_Pad_Map_1to1", dl.PAGE_A4, lambda s, k=key: draw_pad_map_1to1(s, k))
        emit(key, cfg["base"] / "06_mechanical_drawings" / f"{key}_06_Mechanical_Dimensions", dl.PAGE_A3, lambda s, k=key: draw_mechanical(s, k))
        emit(key, cfg["base"] / "05_orientation_and_polarity" / f"{key}_05_Orientation_Polarity", dl.PAGE_A3, lambda s, k=key: draw_orientation(s, k))
        for side in ("F", "B"):
            native_silkscreen(key, side)
        write_dxf(key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
