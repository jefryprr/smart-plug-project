"""Extract canonical PCB inventory from KiCad boards without modifying them."""
import json
import sys
import hashlib
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "python_libs"))
import pcbnew  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "generated"
OUT.mkdir(parents=True, exist_ok=True)

BOARDS = {
    "CARRIER": ROOT / "hardware/kicad/smartplug.kicad_pcb",
    "PSU": ROOT / "hardware/kicad/psu_rev_d.kicad_pcb",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pad_dict(pad):
    pos = pad.GetPosition()
    size = pad.GetSize()
    drill = pad.GetDrillSize()
    net = pad.GetNetname()
    return {
        "number": str(pad.GetNumber()),
        "net": net if net else "",
        "type": int(pad.GetAttribute()),
        "shape": int(pad.GetShape()),
        "x_mm": round(pos.x / 1e6, 4),
        "y_mm": round(pos.y / 1e6, 4),
        "size_x_mm": round(size.x / 1e6, 4),
        "size_y_mm": round(size.y / 1e6, 4),
        "drill_x_mm": round(drill.x / 1e6, 4),
        "drill_y_mm": round(drill.y / 1e6, 4),
        "layers": sorted(pad.GetLayerSet().FmtHex().split(",")) if False else [],
        "on_copper": pad.IsOnCopperLayer(),
        "plated": pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH,
    }


def extract(name, path):
    board = pcbnew.LoadBoard(str(path))
    footprints = []
    for fp in board.GetFootprints():
        pos = fp.GetPosition()
        bb = fp.GetBoundingBox(False, False)
        pads = [pad_dict(p) for p in fp.Pads()]
        footprints.append({
            "reference": str(fp.GetReference()),
            "value": str(fp.GetValue()),
            "footprint": str(fp.GetFPID().GetLibItemName()),
            "library": str(fp.GetFPID().GetLibNickname()),
            "side": "B" if fp.IsFlipped() else "F",
            "x_mm": round(pos.x / 1e6, 4),
            "y_mm": round(pos.y / 1e6, 4),
            "rotation_deg": round(fp.GetOrientationDegrees(), 3),
            "attributes": int(fp.GetAttributes()),
            "dnp": bool(fp.IsDNP()),
            "exclude_from_bom": bool(fp.IsExcludedFromBOM()),
            "exclude_from_pos_files": bool(fp.IsExcludedFromPosFiles()),
            "bbox_x_mm": round(bb.GetX() / 1e6, 4),
            "bbox_y_mm": round(bb.GetY() / 1e6, 4),
            "bbox_w_mm": round(bb.GetWidth() / 1e6, 4),
            "bbox_h_mm": round(bb.GetHeight() / 1e6, 4),
            "pads": pads,
        })

    nets = {}
    for code, net in board.GetNetInfo().NetsByNetcode().items():
        if not net.GetNetname():
            continue
        nets[net.GetNetname()] = {"code": code, "pads": []}
    netcodes = {n.GetNetname(): c for c, n in board.GetNetInfo().NetsByNetcode().items() if n.GetNetname()}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            n = p.GetNetname()
            if n:
                nets[n]["pads"].append({"ref": fp.GetReference(), "pad": p.GetNumber()})

    edge = board.GetBoardEdgesBoundingBox()
    data = {
        "board": name,
        "file": str(path.relative_to(ROOT)).replace("\\", "/"),
        "sha256": sha256(path),
        "kicad_version": pcbnew.GetBuildVersion(),
        "board_width_mm": round(edge.GetWidth() / 1e6, 3),
        "board_height_mm": round(edge.GetHeight() / 1e6, 3),
        "thickness_mm": round(board.GetDesignSettings().GetBoardThickness() / 1e6, 3),
        "copper_layers": board.GetCopperLayerCount(),
        "footprint_count": len(footprints),
        "footprints": sorted(footprints, key=lambda f: f["reference"]),
        "nets": {k: sorted(v["pads"], key=lambda x: (x["ref"], x["pad"])) for k, v in sorted(nets.items())},
        "net_count": len(nets),
        "track_count": len(board.GetTracks()),
        "zone_count": board.GetAreaCount(),
    }
    return data


def main():
    for name, path in BOARDS.items():
        data = extract(name, path)
        out = OUT / f"{name.lower()}_pcb.json"
        out.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(f"{name}: {data['footprint_count']} footprints, {data['net_count']} nets, "
              f"{data['board_width_mm']}x{data['board_height_mm']} mm -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
