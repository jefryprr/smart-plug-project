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
BOARDS = {
    "CARRIER": {
        "title": "CARRIER SELV", "board": "SMART-PLUG-V2 CARRIER SELV 100x70",
        "pcb": ROOT / "hardware/kicad/smartplug.kicad_pcb",
        "inv": DOC / "01_carrier_pcb/13_source_data/CARRIER_inventory.json",
        "base": DOC / "01_carrier_pcb", "rev": "REV_D_CORE_ONLY / FAB_RULES_2026-11-28",
        "items": [
            ("U9", "DIP-14 socket + SOP-14 adapter + 74HCT125D", ["PCB", "DIP-14 socket", "SOP-14 adapter", "74HCT125D"], "HOLD: adapter pinout/height unverified"),
            ("J1A", "1x22 socket + ESP32-S3 DevKitC-1", ["PCB", "1x22 socket", "ESP32-S3 module"], "HOLD: module height/antenna clearance unverified"),
            ("J1B", "1x22 socket + ESP32-S3 DevKitC-1", ["PCB", "1x22 socket", "ESP32-S3 module"], "Row spacing 22.86 mm verified from footprint"),
            ("C1", "SMD electrolytic 100 uF", ["PCB", "SMD electrolytic"], "Polarity verify against + pad"),
            ("JP1", "Solder jumper", ["PCB", "Solder jumper"], "Default open; do not bridge without approval"),
        ],
    },
    "PSU": {
        "title": "PSU REV D", "board": "SMART-PLUG-V2 PSU 50x65",
        "pcb": ROOT / "hardware/kicad/psu_rev_d.kicad_pcb",
        "inv": DOC / "02_psu_pcb/13_source_data/PSU_inventory.json",
        "base": DOC / "02_psu_pcb", "rev": "REV_D_CORE_ONLY",
        "items": [
            ("PS1", "HLK-5M05 AC/DC module", ["PCB", "HLK-5M05 module"], "HOLD: pin identities/isolation/height unverified"),
            ("F1", "BLX-A fuse holder + 5x20 fuse", ["PCB", "BLX-A holder", "5x20 fuse"], "HOLD: sample pin spacing/cover swing unverified"),
            ("TB1", "2-pin terminal block", ["PCB", "Terminal block"], "HOLD: KF129 vs Phoenix footprint"),
            ("TB2", "2-pin terminal block", ["PCB", "Terminal block"], "HOLD: KF129 vs Phoenix footprint"),
            ("MOV1", "10 mm MOV", ["PCB", "MOV disc"], "HOLD: disc diameter/lead pitch unverified"),
            ("TF1", "96 C thermal cutoff", ["PCB", "Thermal cutoff"], "HOLD: lead pitch/mounting unverified"),
        ],
    },
}


def meta(key, cfg, inv, title, drawing_no):
    return {
        "project": "SMART-PLUG-V2", "board": cfg["board"], "title": title, "drawing_no": drawing_no,
        "pcb_rev": cfg["rev"], "doc_rev": "A", "date": DATE, "scale": "NOT TO SCALE", "sheet": "1 / 1",
        "size": "A3", "source_file": str(cfg["pcb"].relative_to(ROOT)).replace("\\", "/"),
        "source_sha": inv["sha256"], "status": "SCHEMATIC STACK REFERENCE - HEIGHTS NOT VERIFIED",
    }


def panel(sheet, rect, ref, desc, layers, note, x_mm, y_mm):
    x, y, w, h = rect
    sheet.rect(x, y, w, h, width=0.25, color="#000000")
    sheet.text(x + 2, y + 6, f"{ref} - {desc}", size=2.1, bold=True)
    sheet.text(x + 2, y + 10, f"footprint centre: X={x_mm:.2f} mm, Y={y_mm:.2f} mm", size=1.4)
    # board bar
    by = y + h - 14
    sheet.rect(x + 8, by, w - 16, 2.0, width=0.25, color="#000000", fill="#dddddd")
    sheet.text(x + 8, by + 5, "PCB", size=1.4)
    # stack boxes above the board bar
    n = len(layers) - 1
    box_h = 9.0
    gap = 3.0
    for i, label in enumerate(layers[1:]):
        top = by - 4 - (i + 1) * (box_h + gap)
        bw = max(28.0, (w - 30) * (0.55 if n == 1 else 0.7))
        bx = x + (w - bw) / 2
        sheet.rect(bx, top, bw, box_h, width=0.25, color="#000000", fill="#f7f7f7", dash=(1.0, 0.7))
        sheet.text(bx + bw / 2, top + box_h / 2 + 1.5, label, size=1.6, anchor="middle")
        sheet.text(bx + bw / 2, top + box_h / 2 - 1.0, "H = UNVERIFIED", size=1.2, anchor="middle", color="#800000")
        sheet.line(bx + bw / 2, top + box_h, bx + bw / 2, by, width=0.12, color="#666666", dash=(0.6, 0.6))
    sheet.text(x + 2, y + h - 4, note, size=1.4, bold=True)


def draw(sheet, key, cfg, inv, board, fps):
    dl.draw_border(sheet)
    sheet.text(15, 20, "SMART-PLUG-V2  |  " + cfg["title"] + "  |  EXPLODED / STACK ASSEMBLY REFERENCE", size=3.6, bold=True)
    sheet.text(15, 26, "Schematic stack panels; heights are NOT to scale and NOT verified. X/Y are footprint centres from the PCB.", size=1.9)
    cols, rows = 2, 3
    margin = 15
    gap = 6
    pw = (sheet.w - 2 * margin - gap) / cols
    ph = 68
    for i, (ref, desc, layers, note) in enumerate(cfg["items"]):
        fp = fps.get(ref)
        if not fp:
            continue
        c, r = i % cols, i // cols
        x = margin + c * (pw + gap)
        y = 36 + r * (ph + gap)
        p = fp.GetPosition()
        panel(sheet, (x, y, pw, ph), ref, desc, layers, note, p.x / 1e6, p.y / 1e6)
    sheet.text(15, 258, "EXPLODED / STACK LIMITS", size=2.2, bold=True)
    sheet.text(15, 264, "Not a 3D manufacturer model. Vertical heights, body offsets, and clearance are NOT to scale. Do not use for mechanical fit.", size=1.5)
    sheet.text(15, 269, "Socket/adapter stacks require continuity and physical fit checks before soldering. Populated 3D STEP/STL contain no validated component models.", size=1.5)
    dl.draw_title_block(sheet, meta(key, cfg, inv, "EXPLODED / STACK ASSEMBLY REFERENCE", f"{key}-01-EXP"), 280, 260, 125, 27)
    sheet.text(15, 287, "HOLD items: resolve component height/pinout before mechanical assembly or mains energization.", size=1.7, bold=True)
    sheet.save()
    import pymupdf
    doc = pymupdf.open(sheet.path)
    doc[0].get_pixmap(dpi=150).save(sheet.path.with_suffix(".png"))
    print("wrote", sheet.path, flush=True)


def main():
    for key, cfg in BOARDS.items():
        inv = json.loads(cfg["inv"].read_text())
        board = pcbnew.LoadBoard(str(cfg["pcb"]))
        fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
        out = cfg["base"] / "01_assembly_drawings" / f"{key}_01_Exploded_Stack"
        sheet = dl.PDFSheet(out.with_suffix(".pdf"), *dl.PAGE_A3)
        draw(sheet, key, cfg, inv, board, fps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
