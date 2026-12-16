import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / ".venv" / "Lib" / "site-packages"))
sys.path.append(str(Path(__file__).resolve().parent))
import pcbnew
import drawing_lib as dl

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "assembly_documentation"
DATE = "2026-12-04"
KICAD_CLI = ROOT / "tools" / "kicad" / "bin" / "kicad-cli.exe"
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


def meta(key, cfg, inv, title, drawing_no, size, scale="NTS"):
    return {
        "project": "SMART-PLUG-V2", "board": cfg["board"], "title": title, "drawing_no": drawing_no,
        "pcb_rev": cfg["rev"], "doc_rev": "A", "date": DATE, "scale": scale, "sheet": "1 / 1",
        "size": size, "source_file": str(cfg["pcb"].relative_to(ROOT)).replace("\\", "/"),
        "source_sha": inv["sha256"], "status": cfg["status"],
    }


def emit(path, draw_fn, size=dl.PAGE_A3, dpi=150):
    if path.suffix.lower() != ".pdf":
        path = path.with_suffix(".pdf")
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet = dl.PDFSheet(path, *size)
    draw_fn(sheet)
    sheet.save()
    import pymupdf
    doc = pymupdf.open(path)
    pix = doc[0].get_pixmap(dpi=dpi)
    pix.save(path.with_suffix(".png"))
    print("wrote", path.name, flush=True)


def header(sheet, cfg, title, subtitle=None):
    dl.draw_border(sheet)
    sheet.text(15, 20, "SMART-PLUG-V2  |  " + title, size=3.6, bold=True)
    if subtitle:
        sheet.text(15, 26, subtitle, size=2.2)
    sheet.text(15, sheet.h - 5, cfg["status"] + "  |  NOT FOR FABRICATION WITHOUT ENGINEERING REVIEW", size=1.8, bold=True)


STAGES = {
    "CARRIER": [
        ("00", "BARE PCB IDENTIFICATION", [], "Inspect bare PCB: outline, 4 mounting holes, 3 fiducials, 4x 3.2 mm NPTH, no copper shorts."),
        ("01", "SMD PASSIVES", ["C1", "C2", "C3", "C4", "R1", "R2", "R4", "R5", "R8"], "Install 0805 passives and C1 electrolytic. Verify values and C1 polarity."),
        ("02", "SMD SEMICONDUCTORS", ["Q1"], "Install AO3400A SOT-23. Pin 1 = gate; verify marking and orientation."),
        ("03", "THT SOCKETS / IC / TEST POINTS / JUMPER", ["U9", "J1A", "J1B", "TP1", "TP2", "TP4", "TP5", "JP1"], "Install DIP-14 socket, 1x22 sockets, test pads, and JP1. Do not insert ESP32 yet."),
        ("04", "CONNECTORS", ["J2", "J3", "J6", "J8"], "Install JST-XH connectors. Verify pin 1 and keying."),
        ("05", "MODULES / MECHANICAL", [], "Insert ESP32-S3, PZEM, relay, button harness, and mounting hardware. Do not energize mains."),
        ("06", "INSPECTION", [], "Visual and unpowered continuity inspection. Do not energize mains."),
    ],
    "PSU": [
        ("00", "BARE PCB IDENTIFICATION", [], "Inspect bare PCB: 50x65 mm outline, 3x 3.2 mm NPTH, 2 mm non-plated slot, 3 fiducials."),
        ("01", "SMD COMPONENTS", ["C2", "D1", "F2"], "Install 0805 C2, SMB D1, 1206 F2. D1 polarity is HOLD — verify before installation."),
        ("02", "THT COMPONENTS", ["C1", "MOV1", "TF1", "F1", "TB1", "TB2"], "Install C1, MOV1, TF1, F1 holder, TB1/TB2. Verify terminal-block fit and ratings."),
        ("03", "CONNECTORS", ["J5", "J6", "J7"], "Install JST-XH 5 V outputs. Verify pin 1 = +5V, pin 2 = GND."),
        ("04", "POWER MODULE", ["PS1"], "Insert HLK-5M05. HOLD: verify AC/DC pin identities and isolation before insertion."),
        ("05", "FUSE / MECHANICAL", [], "Install the 5x20 fuse in F1, PE hardware, spacers, and enclosure hardware. Do not energize."),
        ("06", "INSPECTION", [], "Visual and unpowered inspection only. Mains energization is HOLD for qualified personnel."),
    ],
}


def stage_map(key):
    mapping = {}
    for idx, (_num, _title, refs, _note) in enumerate(STAGES[key]):
        for r in refs:
            mapping[r] = idx
    return mapping


def draw_stage(sheet, key, stage_idx):
    cfg, board, inv, fps, items = load(key)
    num, title, refs, note = STAGES[key][stage_idx]
    header(sheet, cfg, f"{cfg['title']} — STAGE {num}: {title}", note)
    area = (15, 50, 250, 200)
    table_area = (275, 50, 130, 200)
    tf = dl.BoardTransform(board, area, mirror=False, margin=8)
    dl.draw_board_outline(sheet, board, tf, width=0.3)
    dl.draw_pads(sheet, board, tf, "F", "assembly")
    dl.draw_graphics(sheet, board, tf, "F", include_silk=True, include_fab=False)
    mapping = stage_map(key)
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref.startswith("H") or ref.startswith("FID"):
            continue
        st = mapping.get(ref, 6)
        bb = fp.GetBoundingBox(False, False)
        x, y = tf(bb.GetX() / 1e6, bb.GetY() / 1e6)
        x2, y2 = tf((bb.GetX() + bb.GetWidth()) / 1e6, (bb.GetY() + bb.GetHeight()) / 1e6)
        rect = (min(x, x2), min(y, y2), abs(x2 - x), abs(y2 - y))
        if st == stage_idx:
            sheet.rect(*rect, width=0.35, color="#c00000", fill="#fff2cc")
            sheet.text(rect[0] + rect[2] / 2, rect[1] - 1.2, ref, size=1.8, anchor="middle", bold=True)
        elif st < stage_idx:
            sheet.rect(*rect, width=0.12, color="#777777", fill="#e6e6e6")
            sheet.text(rect[0] + rect[2] / 2, rect[1] - 1.1, ref, size=1.5, anchor="middle")
        else:
            sheet.rect(*rect, width=0.1, color="#bbbbbb", fill=None, dash=(0.8, 0.8))
    # table
    rows = [["REF", "VALUE", "PACKAGE", "METHOD / NOTE"]]
    if stage_idx in (0, 6):
        rows.append(["—", "Bare board / inspection", "—", note])
    elif stage_idx == 5 and key == "CARRIER":
        for r, v, f, n in [
            ("ESP32-S3", "DevKitC-1 N16R8", "1x22 sockets", "Insert after inspection; keyed by J1A/J1B"),
            ("PZEM", "PZEM-004T V4", "J2 harness", "Do not energize mains"),
            ("Relay", "2CH 5V optocoupler", "J3 harness", "Active-low; verify pinout"),
            ("Button", "Panel button", "J6 harness", "Debounce in firmware"),
            ("Mechanical", "M3 hardware", "enclosure", "4 carrier screws + 1 mm washers"),
        ]:
            rows.append([r, v, f, n])
    elif stage_idx == 5 and key == "PSU":
        rows.append(["F1-FUSE", "6.3 A 5x20 mm", "fuse", "Install in F1 holder; verify rating and breaking capacity"])
        rows.append(["PE", "M4 stud hardware", "chassis", "PE stud is off-board; qualified person only"])
    else:
        for r in refs:
            fp = fps.get(r)
            if not fp:
                continue
            rec = next(x for x in items if x["rec"]["ref"] == r)["rec"]
            rows.append([r, rec["value"], rec["footprint"], rec["assembly_method"]])
    dl.draw_table(sheet, rows, table_area[0], table_area[1], [22, 30, 34, 44], row_height=7.0, font_size=1.8)
    # checklist
    sheet.text(15, 258, "STAGE CHECKLIST", size=2.4, bold=True)
    checks = [
        "Components in the current stage are installed and seated.",
        "Reference designators match the placement table.",
        "Polarity/orientation verified against the orientation sheet.",
        "No solder bridge, tombstone, or lifted pad.",
        "No component from a future stage installed early.",
        "Photograph the stage before proceeding (recommended).",
    ]
    for i, c in enumerate(checks):
        sheet.rect(15, 260 + i * 3.6, 3, 3, width=0.2, color="#000000")
        sheet.text(20, 262 + i * 3.6, c, size=1.7)
    dl.draw_title_block(sheet, meta(key, cfg, inv, f"STAGE {num} — {title}", f"{key}-08-{num}", "A3", f"{tf.scale:.2f}:1"), 275, 260, 130, 27)
    sheet.text(15, 42, "RED = install this stage  |  GRAY = already installed  |  DASHED = future stage", size=1.7, bold=True)


def draw_catalog_table(sheet, key):
    cfg, board, inv, fps, items = load(key)
    header(sheet, cfg, cfg["title"] + " — COMPONENT IDENTIFICATION CATALOG", "Unique footprint groups; use with the close-up detail pages.")
    groups = {}
    for item in items:
        rec = item["rec"]
        gkey = (rec["library"], rec["footprint"])
        groups.setdefault(gkey, {"refs": [], "value": rec["value"], "class": rec["classification"]})
        groups[gkey]["refs"].append(rec["ref"])
    rows = [["GROUP", "REFS", "QTY", "VALUE", "PACKAGE", "CLASS"]]
    for i, ((lib, fp), g) in enumerate(sorted(groups.items(), key=lambda kv: dl.natural_key(kv[0][1])), 1):
        rows.append([i, ",".join(g["refs"]), len(g["refs"]), g["value"], fp, g["class"].replace("PCB_FEATURE_", "")])
    dl.draw_table(sheet, rows, 15, 45, [12, 60, 12, 50, 90, 35], row_height=6.2, font_size=1.8)
    dl.draw_title_block(sheet, meta(key, cfg, inv, "COMPONENT CATALOG TABLE", f"{key}-07", "A3", "NTS"), 280, 260, 125, 27)
    sheet.text(15, 287, "Catalog images are technical footprint outlines, not manufacturer photos. Part-number verification is separate.", size=1.7)


def draw_catalog_panel(sheet, board, fp, rect, group_no, refs, value, class_name):
    x, y, w, h = rect
    sheet.rect(x, y, w, h, width=0.25, color="#000000")
    sheet.text(x + 2, y + 5, f"G{group_no:02d}  {value}", size=2.2, bold=True)
    sheet.text(x + 2, y + 8, f"{class_name}  |  {fp.GetFPID().GetLibItemName()}", size=1.5)
    bb = fp.GetBoundingBox(False, False)
    min_x, min_y = bb.GetX() / 1e6, bb.GetY() / 1e6
    max_x, max_y = min_x + bb.GetWidth() / 1e6, min_y + bb.GetHeight() / 1e6
    area = (x + 3, y + 12, w - 6, h - 22)
    tf = dl.RegionTransform(min_x - 1, min_y - 1, max_x + 1, max_y + 1, area, margin=2)
    sheet.rect(area[0], area[1], area[2], area[3], width=0.1, color="#cccccc", fill="#fafafa")
    for pad in fp.Pads():
        poly = pad.GetEffectivePolygon(pcbnew.F_Cu if fp.GetLayer() == pcbnew.F_Cu else pcbnew.B_Cu)
        for i in range(poly.OutlineCount()):
            o = poly.Outline(i)
            pts = [(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]
            sheet.polygon([tf(px, py) for px, py in pts], width=0.15, color="#555555", fill="#e6e6e6")
        p = pad.GetPosition()
        px, py = tf(p.x / 1e6, p.y / 1e6)
        sheet.text(px, py - 1.0, str(pad.GetNumber()), size=1.2, anchor="middle")
    for item in fp.GraphicalItems():
        if item.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab, pcbnew.F_SilkS, pcbnew.B_SilkS):
            dl._draw_item(sheet, item, tf, "#333333" if item.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab) else "#000000", 0.14, None)
    sheet.text(x + 2, y + h - 5, "REFS: " + ", ".join(refs)[:90], size=1.6)


def draw_catalog_details(sheet, key, groups, page_index):
    cfg, board, inv, fps, items = load(key)
    header(sheet, cfg, cfg["title"] + " — FOOTPRINT DETAILS", "Close-ups from the actual footprint geometry; dimensions are not manufacturer drawings.")
    cols, rows = 2, 2
    margin = 15
    pw = (sheet.w - 2 * margin - 6) / cols
    ph = 85
    chunk = groups[page_index * 4:(page_index + 1) * 4]
    for i, (group_no, (gkey, group, rep)) in enumerate(chunk):
        c, r = i % cols, i // cols
        x = margin + c * (pw + 6)
        y = 40 + r * (ph + 6)
        draw_catalog_panel(sheet, board, rep, (x, y, pw, ph), group_no, group["refs"], group["value"], group["class"].replace("PCB_FEATURE_", ""))
    dl.draw_title_block(sheet, meta(key, cfg, inv, "FOOTPRINT DETAILS", f"{key}-07-P{page_index+1}", "A3", "DETAIL"), 280, 260, 125, 27)
    sheet.text(15, 287, "A detail view is not a purchase approval. Verify the exact package/part number before ordering.", size=1.7)


def build_catalog(key):
    cfg, board, inv, fps, items = load(key)
    groups = {}
    for item in items:
        rec = item["rec"]
        gkey = (rec["library"], rec["footprint"])
        groups.setdefault(gkey, {"refs": [], "value": rec["value"], "class": rec["classification"], "rep": item["fp"]})
        groups[gkey]["refs"].append(rec["ref"])
    ordered = [(i + 1, (k, v, v["rep"])) for i, (k, v) in enumerate(sorted(groups.items(), key=lambda kv: dl.natural_key(kv[0][1])))]
    out = cfg["base"] / "07_component_details" / f"{key}_07_Component_Catalog.pdf"
    emit(cfg["base"] / "07_component_details" / f"{key}_07_Component_Catalog_Table", lambda s: draw_catalog_table(s, key))
    pages = []
    for pi in range((len(ordered) + 3) // 4):
        path = cfg["base"] / "07_component_details" / f"{key}_07_Component_Details_p{pi+1}.pdf"
        emit(path, lambda s, p=pi: draw_catalog_details(s, key, ordered, p))
        pages.append(path)
    import pymupdf
    merged = pymupdf.open()
    merged.insert_pdf(pymupdf.open(cfg["base"] / "07_component_details" / f"{key}_07_Component_Catalog_Table.pdf"))
    for p in pages:
        merged.insert_pdf(pymupdf.open(p))
    merged.save(out)
    merged.close()
    print("wrote", out, flush=True)


def connector_function(net):
    mapping = {
        "+5V": "5 V supply", "+5V_IN": "5 V input from PSU J5", "+3V3": "3.3 V supply",
        "GND": "ground", "BUTTON": "button input", "RELAY_CTRL": "relay control from MCU",
        "RELAY_GATE": "relay gate", "RELAY_IN": "relay module input", "PZEM_TX_3V3": "PZEM TX to MCU",
        "PZEM_RX_5V": "PZEM RX 5 V", "PZEM_TX_5V": "PZEM TX 5 V", "PZEM_RX_3V3": "PZEM RX to MCU",
        "L_IN": "mains L input", "L_FUSED": "fused L", "L_LOAD": "switched L output",
        "N_MAINS": "mains N", "+5V_PRE": "pre-PTC 5 V",
    }
    return mapping.get(net, "UNKNOWN — verify")


def draw_connector_panel(sheet, board, fp, rect, title):
    x, y, w, h = rect
    sheet.rect(x, y, w, h, width=0.25, color="#000000")
    sheet.text(x + 2, y + 5, title, size=2.2, bold=True)
    bb = fp.GetBoundingBox(False, False)
    min_x, min_y = bb.GetX() / 1e6, bb.GetY() / 1e6
    max_x, max_y = min_x + bb.GetWidth() / 1e6, min_y + bb.GetHeight() / 1e6
    area = (x + 3, y + 9, w - 6, h - 14)
    tf = dl.RegionTransform(min_x - 1, min_y - 1, max_x + 1, max_y + 1, area, margin=2)
    sheet.rect(area[0], area[1], area[2], area[3], width=0.1, color="#cccccc", fill="#fafafa")
    for pad in fp.Pads():
        poly = pad.GetEffectivePolygon(pcbnew.F_Cu if fp.GetLayer() == pcbnew.F_Cu else pcbnew.B_Cu)
        for i in range(poly.OutlineCount()):
            o = poly.Outline(i)
            pts = [(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]
            sheet.polygon([tf(px, py) for px, py in pts], width=0.15, color="#555555", fill="#e6e6e6")
        p = pad.GetPosition()
        px, py = tf(p.x / 1e6, p.y / 1e6)
        sheet.circle(px, py, 1.4, width=0.15, color="#000000")
        sheet.text(px, py + 0.5, str(pad.GetNumber()), size=1.3, anchor="middle", bold=True)


def build_connectors(key):
    cfg, board, inv, fps, items = load(key)
    refs = ["J1A", "J1B", "J2", "J3", "J6", "J8"] if key == "CARRIER" else ["TB1", "TB2", "J5", "J6", "J7"]
    for ref in refs:
        fp = fps[ref]
        def draw(sheet, ref=ref, fp=fp):
            header(sheet, cfg, cfg["title"] + f" - CONNECTOR {ref}", "Pin numbers from footprint pads; mating connector/harness must be verified.")
            draw_connector_panel(sheet, board, fp, (15, 45, 250, 55), f"{ref} - {fp.GetValue()}")
            rows_t = [["PIN", "NET", "FUNCTION"]]
            for pad in fp.Pads():
                net = pad.GetNetname()
                rows_t.append([pad.GetNumber(), net or "NC/UNKNOWN", connector_function(net) if net else "NO NET - verify"])
            dl.draw_table(sheet, rows_t, 15, 108, [15, 55, 120], row_height=5.5, font_size=1.7)
            dl.draw_title_block(sheet, meta(key, cfg, inv, f"CONNECTOR {ref}", f"{key}-10-{ref}", "A3", "DETAIL"), 280, 260, 125, 27)
            sheet.text(15, 287, "Do not infer wire colors or mating connectors from this sheet. Verify the purchased harness.", size=1.7)
        emit(cfg["base"] / "10_connector_drawings" / f"{key}_10_Connector_{ref}", draw)


def draw_checklist(sheet, key):
    cfg, board, inv, fps, items = load(key)
    header(sheet, cfg, cfg["title"] + " — ASSEMBLY & INSPECTION CHECKLIST", "Complete before any power is applied. PSU mains energization is HOLD for qualified personnel.")
    sections = [
        ("BARE BOARD", ["Outline and slot correct", "No copper burr or scratch", "Mounting holes NPTH and clear", "Fiducials visible", "No solder mask on pads"]),
        ("SOLDER JOINTS", ["No bridge between adjacent pads", "No cold joint or insufficient solder", "No tombstone or lifted lead", "No flux residue on connectors", "All intended pads wetted"]),
        ("POLARITY / ORIENTATION", ["C1 polarity matches + pad", "D1 polarity verified or HOLD", "Q1 pin 1 gate correct", "U9/adapter pin 1 correct", "Connector pin 1/keying correct", "JP1 state is intentional"]),
        ("CONNECTORS", ["JST latch/keys intact", "Pin 1 marking visible", "No bent pin", "Mating harness fits without force", "Strain relief present"]),
        ("NO-POWER CHECKS", ["Visual inspection complete", "Continuity per netlist (SELV only)", "No short between +5V and GND", "No short between +3V3 and GND", "PSU mains checks by qualified person only"]),
        ("HOLD ITEMS", ["D1 polarity", "TB1/TB2 fit/rating", "PS1 pinout/isolation", "PSU C1 part number", "Mains creepage/hipot/thermal"]),
    ]
    y = 40
    for title, rows in sections:
        sheet.text(15, y, title, size=2.4, bold=True)
        y += 5
        for row in rows:
            sheet.rect(15, y - 3, 3.5, 3.5, width=0.2, color="#000000")
            sheet.text(21, y, row, size=1.8)
            y += 5.2
        y += 4
    dl.draw_title_block(sheet, meta(key, cfg, inv, "ASSEMBLY & INSPECTION CHECKLIST", f"{key}-12", "A3", "NTS"), 280, 260, 125, 27)
    sheet.text(280, 50, "SIGN-OFF", size=2.4, bold=True)
    for i, label in enumerate(["Assembler:", "Inspector:", "Date:", "Result:"]):
        sheet.text(280, 58 + i * 10, label, size=1.9)
        sheet.line(305, 60 + i * 10, 400, 60 + i * 10, width=0.2, color="#000000")


def build_interboard():
    cfgc, bc, invc, fpsc, itemsc = load("CARRIER")
    cfgp, bp, invp, fpsp, itemsp = load("PSU")
    links = [
        (1, "PSU J5", "Carrier J8", "+5V / GND (carrier 5 V input)"),
        (2, "PSU J6", "Relay module", "+5V / GND (relay power, off-board)"),
        (3, "PSU J7", "PZEM module", "+5V / GND (PZEM power, off-board)"),
        (4, "Carrier J3", "Relay module", "GND / IN1 / IN2; pin 1 NC"),
        (5, "Carrier J2", "PZEM module", "GND / UART RX/TX; pin 1 NC"),
        (6, "Carrier J1A/J1B", "ESP32-S3", "1x22 sockets, 22.86 mm rows; pinout per table"),
        (7, "Carrier J6", "Button", "BUTTON / GND"),
    ]
    def draw_diagram(sheet):
        dl.draw_border(sheet)
        sheet.text(15, 20, "SMART-PLUG-V2  |  INTER-BOARD CONNECTION REFERENCE", size=3.6, bold=True)
        sheet.text(15, 26, "Net-level block diagram. Link numbers are defined on page 2; cable colors/housings are not defined.", size=2.0)
        boxes = {
            "PSU": (20, 80, 100, 50),
            "CARRIER": (170, 80, 100, 50),
            "ESP32": (170, 170, 100, 35),
            "PZEM": (310, 105, 80, 35),
            "RELAY": (310, 45, 80, 35),
            "BUTTON": (170, 225, 100, 25),
        }
        for name, (x, y, w, h) in boxes.items():
            sheet.rect(x, y, w, h, width=0.4, color="#000000", fill="#f7f7f7")
            sheet.text(x + w / 2, y + h / 2 + 2, name, size=2.8, anchor="middle", bold=True)
        paths = {
            1: [(120, 105), (170, 105)],
            2: [(120, 95), (140, 95), (140, 35), (310, 35), (310, 45)],
            3: [(120, 85), (140, 85), (140, 150), (330, 150), (330, 140)],
            4: [(270, 90), (290, 90), (290, 60), (310, 60)],
            5: [(270, 100), (290, 100), (290, 120), (310, 120)],
            6: [(220, 130), (220, 170)],
            7: [(220, 130), (150, 130), (150, 237), (170, 237)],
        }
        for num, pts in paths.items():
            for a, b in zip(pts, pts[1:]):
                sheet.line(*a, *b, width=0.35, color="#000000")
            mid = pts[len(pts) // 2]
            sheet.circle(mid[0], mid[1], 3.0, width=0.2, color="#000000", fill="#ffffff")
            sheet.text(mid[0], mid[1] + 1.0, str(num), size=2.0, anchor="middle", bold=True)
        sheet.text(15, 270, "MAINS INPUT: PSU TB1/TB2 only. Do not route mains to the carrier. Qualified personnel only.", size=2.1, bold=True)
        sheet.text(15, 277, "PSU J5/J6/J7 are SELV 5 V outputs. PZEM internal optocouplers are the UART barrier; no external isolator is fitted.", size=1.7)
        dl.draw_title_block(sheet, {"project": "SMART-PLUG-V2", "board": "COMBINED", "title": "INTER-BOARD CONNECTION REFERENCE", "drawing_no": "COMBINED-01", "pcb_rev": "CARRIER FAB_RULES 2026-11-28 + PSU REV_D", "doc_rev": "A", "date": DATE, "scale": "NTS", "sheet": "1 / 2", "size": "A3", "source_file": "inventory + netlist", "source_sha": invc["sha256"][:16], "status": "PROVISIONAL"}, 280, 260, 125, 27)
    def draw_table_page(sheet):
        dl.draw_border(sheet)
        sheet.text(15, 20, "SMART-PLUG-V2  |  INTER-BOARD LINK LEGEND AND CONNECTOR PIN TABLE", size=3.4, bold=True)
        sheet.text(15, 26, "Link numbers match page 1. NC/UNKNOWN means no net or unverified function.", size=1.9)
        legend = [["LINK", "FROM", "TO", "NETS / NOTES"]]
        for num, a, b, note in links:
            legend.append([num, a, b, note])
        dl.draw_table(sheet, legend, 15, 35, [12, 55, 55, 110], row_height=5.5, font_size=1.6)
        rows_t = [["BOARD", "CONN", "PIN", "NET", "FUNCTION"]]
        for board_key, fps, refs in (("CARRIER", fpsc, ["J8", "J2", "J3", "J6"]), ("PSU", fpsp, ["J5", "J6", "J7"])):
            for ref in refs:
                fp = fps[ref]
                for pad in fp.Pads():
                    net = pad.GetNetname()
                    rows_t.append([board_key, ref, pad.GetNumber(), net or "NC/UNKNOWN", connector_function(net) if net else "NO NET - verify"])
        dl.draw_table(sheet, rows_t, 15, 82, [30, 22, 14, 55, 90], row_height=5.6, font_size=1.6)
        dl.draw_title_block(sheet, {"project": "SMART-PLUG-V2", "board": "COMBINED", "title": "INTER-BOARD LINK LEGEND + PIN TABLE", "drawing_no": "COMBINED-01-T", "pcb_rev": "CARRIER FAB_RULES 2026-11-28 + PSU REV_D", "doc_rev": "A", "date": DATE, "scale": "NTS", "sheet": "2 / 2", "size": "A3", "source_file": "inventory + netlist", "source_sha": invc["sha256"][:16], "status": "PROVISIONAL"}, 280, 260, 125, 27)
    p1 = DOC / "03_combined_documentation/interboard_connection_reference_p1.pdf"
    p2 = DOC / "03_combined_documentation/interboard_connection_reference_p2.pdf"
    emit(p1, draw_diagram)
    emit(p2, draw_table_page)
    import pymupdf
    merged = pymupdf.open()
    merged.insert_pdf(pymupdf.open(p1))
    merged.insert_pdf(pymupdf.open(p2))
    merged.save(DOC / "03_combined_documentation/interboard_connection_reference.pdf")
    merged.close()


def build_safety():
    def draw(sheet):
        dl.draw_border(sheet)
        sheet.text(15, 20, "SMART-PLUG-V2  |  ELECTRICAL SAFETY INSPECTION REFERENCE", size=3.6, bold=True)
        sheet.text(15, 26, "PSU contains 230 VAC mains. This document is not an energization procedure.", size=2.2, bold=True)
        sheet.text(15, 35, "HOLD — NOT RELEASED FOR ENERGIZATION", size=3.2, bold=True)
        rows = [
            ["ITEM", "STATUS", "EVIDENCE / LIMIT"],
            ["Mains isolation", "UNVERIFIED", "HLK-5M05 isolation/batch certificate not verified; hipot not performed."],
            ["Creepage / clearance", "HOLD", "IEC 60664-1 conditions not approved; 2 mm slot is provisional, not a certified barrier."],
            ["Isolation slot", "PROVISIONAL", "Edge.Cuts slot x=19..21, y=0..45; non-plated; not hipot-tested."],
            ["Fuse F1", "PROVISIONAL", "6.3 A 5x20 holder/fuse; breaking capacity and coordination not verified."],
            ["Thermal cutoff TF1", "PROVISIONAL", "Generic 96 C TCO; trip temperature, mounting, and thermal coupling not tested."],
            ["MOV1", "PROVISIONAL", "10D271K generic; surge coordination and end-of-life mode not verified."],
            ["Terminal blocks TB1/TB2", "HOLD", "KF129-2P value vs Phoenix MKDS footprint; fit/rating not proven."],
            ["Track current / 2 oz", "UNVERIFIED", "2 oz target and 6 A thermal rise not tested."],
            ["Enclosure / touch protection", "HOLD", "Printed enclosure prototype; flammability, IP, impact, PE not verified."],
            ["PE continuity", "HOLD", "PE is off-board chassis stud; continuity/fault-current test not performed."],
            ["AC/DC separation", "PROVISIONAL", "Physical separation and slot exist; creepage/clearance not measured to standard."],
        ]
        dl.draw_table(sheet, rows, 15, 45, [55, 28, 195], row_height=8.0, font_size=1.8)
        sheet.text(15, 235, "USER GUIDANCE", size=2.4, bold=True)
        sheet.text(15, 242, "1. Do not connect mains. Do not energize. Do not perform hipot/leakage tests unless you are a qualified person with a lab procedure.", size=1.8)
        sheet.text(15, 248, "2. Limit user work to visual inspection, unpowered continuity on SELV nets, and mechanical fit checks.", size=1.8)
        sheet.text(15, 254, "3. Mains energization, isolation, PE, thermal, and load tests require competent engineering review and lab equipment.", size=1.8)
        sheet.text(15, 262, "4. Solder mask is not a creepage/clearance substitute. The printed enclosure is not a certified electrical enclosure.", size=1.8)
        dl.draw_title_block(sheet, {"project": "SMART-PLUG-V2", "board": "PSU + SYSTEM", "title": "ELECTRICAL SAFETY INSPECTION REFERENCE", "drawing_no": "COMBINED-02", "pcb_rev": "PSU REV_D", "doc_rev": "A", "date": DATE, "scale": "NTS", "sheet": "1 / 1", "size": "A3", "source_file": "safety dossier + board", "source_sha": "SEE SOURCE_HASHES", "status": "HOLD — NOT RELEASED"}, 280, 260, 125, 27)
    emit(DOC / "03_combined_documentation/electrical_safety_review", draw)


def main():
    for key in BOARDS:
        cfg = BOARDS[key]
        for idx, (num, title, _refs, _note) in enumerate(STAGES[key]):
            emit(cfg["base"] / "08_step_by_step_assembly" / f"{key}_08_Stage_{num}_{title.replace(' ', '_').replace('/', '_')}", lambda s, k=key, i=idx: draw_stage(s, k, i))
        build_catalog(key)
        build_connectors(key)
        emit(cfg["base"] / "12_inspection" / f"{key}_12_Assembly_Inspection_Checklist", lambda s, k=key: draw_checklist(s, k))
    build_interboard()
    build_safety()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
