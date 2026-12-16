import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / ".venv" / "Lib" / "site-packages"))
sys.path.append(str(Path(__file__).resolve().parent))
import pcbnew
import drawing_lib as dl

root = Path(__file__).resolve().parents[3]
inv = json.loads((root / "assembly_documentation/01_carrier_pcb/13_source_data/CARRIER_inventory.json").read_text())
board = pcbnew.LoadBoard(str(root / "hardware/kicad/smartplug.kicad_pcb"))
fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
items = []
for i, rec in enumerate(sorted(inv["footprints"], key=lambda r: dl.natural_key(r["ref"])), 1):
    items.append({"item": i, "rec": rec, "fp": fps[rec["ref"]]})

out = root / "assembly_documentation/01_carrier_pcb/01_assembly_drawings"
out.mkdir(parents=True, exist_ok=True)
for kind in ("pdf", "svg"):
    sheet = dl.sheet_for(out / f"CARRIER_01_Front_Assembly_A3.{kind}", dl.PAGE_A3, kind)
    dl.draw_border(sheet)
    area = (15, 50, 255, 205)
    tf = dl.BoardTransform(board, area, mirror=False, margin=8)
    dl.draw_board_outline(sheet, board, tf)
    dl.draw_pads(sheet, board, tf, "F", "assembly")
    dl.draw_graphics(sheet, board, tf, "F", include_silk=True, include_fab=True)
    dl.draw_pin1_markers(sheet, board, tf, "F", label=False, only_refs={"J1A","J1B","J2","J3","J6","J8","U9","JP1"})
    table_area = (280, 50, 125, 205)
    dl.draw_legend(sheet, 15, 26, 120, 20)
    dl.draw_refdes_labels(sheet, board, tf, area, font_size=2.0, table_area=table_area)
    rows = [["#", "REF", "VALUE", "PACKAGE", "CLASS"]]
    for item in items:
        rec = item["rec"]
        rows.append([item["item"], rec["ref"], rec["value"], rec["footprint"], rec["classification"].replace("PCB_FEATURE_", "")])
    dl.draw_table(sheet, rows, table_area[0], table_area[1], [9, 18, 34, 44, 20], row_height=5.4, font_size=1.9)
    dl.draw_title_block(
        sheet,
        {
            "project": "SMART-PLUG-V2",
            "board": "CARRIER SELV 100x70",
            "title": "FRONT ASSEMBLY DRAWING",
            "drawing_no": "CARRIER-01",
            "pcb_rev": inv["revision"],
            "doc_rev": "A",
            "date": "2026-12-04",
            "scale": f"{tf.scale:.2f}:1",
            "sheet": "1 / 1",
            "size": "A3",
            "source_file": "hardware/kicad/smartplug.kicad_pcb",
            "source_sha": inv["sha256"],
            "status": "PROVISIONAL",
        },
        280, 260, 125, 27,
    )
    sheet.text(15, 287, "SMART-PLUG-V2  |  CARRIER SELV  |  FRONT ASSEMBLY  |  REV_D_CORE_ONLY / FAB_RULES_2026-11-28", size=3.5, bold=True)
    sheet.text(15, 292, "SELV ONLY — NO MAINS  |  NOT FOR FABRICATION WITHOUT ENGINEERING REVIEW", size=2.2)
    sheet.save()
    print("wrote", sheet.path)
