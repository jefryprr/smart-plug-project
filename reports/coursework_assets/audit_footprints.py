import pcbnew
from pathlib import Path

BOARDS = [
    Path("hardware/kicad/psu_rev_d.kicad_pcb"),
    Path("hardware/kicad/smartplug.kicad_pcb"),
]


def mm(value):
    return round(value / 1_000_000, 2)


for board_path in BOARDS:
    print("\n===", board_path)
    board = pcbnew.LoadBoard(str(board_path))
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        fpid = str(fp.GetFPID().GetLibItemName())
        value = fp.GetValue()
        box = fp.GetBoundingBox()
        pads = list(fp.Pads())
        positions = sorted({(mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in pads})
        xs = sorted({x for x, _ in positions})
        ys = sorted({y for _, y in positions})
        pitch_x = [round(b - a, 2) for a, b in zip(xs, xs[1:])]
        pitch_y = [round(b - a, 2) for a, b in zip(ys, ys[1:])]
        courtyard = ""
        try:
            shape = fp.GetCourtyard(pcbnew.F_CrtYd)
            cbox = shape.BBox()
            courtyard = f"court={mm(cbox.GetWidth())}x{mm(cbox.GetHeight())}"
        except Exception:
            courtyard = "court=NA"
        print(f"{ref:5} | {fpid[:48]:48} | {value[:22]:22} | bbox={mm(box.GetWidth())}x{mm(box.GetHeight())} | {courtyard} | pads={len(pads)} | pitchX={pitch_x} pitchY={pitch_y}")
