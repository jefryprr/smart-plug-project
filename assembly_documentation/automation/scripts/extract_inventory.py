#!/usr/bin/env python3
"""Extract a complete footprint/pad/net inventory from the two KiCad boards.

Run with KiCad's Python:
  tools/kicad/bin/python.exe assembly_documentation/automation/scripts/extract_inventory.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "assembly_documentation"
BOARDS = {
    "CARRIER": {
        "file": ROOT / "hardware" / "kicad" / "smartplug.kicad_pcb",
        "out": DOC / "01_carrier_pcb" / "13_source_data",
        "revision": "REV_D_CORE_ONLY / FAB_RULES_2026-11-28",
    },
    "PSU": {
        "file": ROOT / "hardware" / "kicad" / "psu_rev_d.kicad_pcb",
        "out": DOC / "02_psu_pcb" / "13_source_data",
        "revision": "REV_D_CORE_ONLY",
    },
}

PAD_TYPE = {
    pcbnew.PAD_ATTRIB_SMD: "SMD",
    pcbnew.PAD_ATTRIB_PTH: "PTH",
    pcbnew.PAD_ATTRIB_NPTH: "NPTH",
    pcbnew.PAD_ATTRIB_CONN: "CONN",
}
PAD_SHAPE = {
    pcbnew.PAD_SHAPE_CIRCLE: "circle",
    pcbnew.PAD_SHAPE_RECT: "rect",
    pcbnew.PAD_SHAPE_OVAL: "oval",
    pcbnew.PAD_SHAPE_TRAPEZOID: "trapezoid",
    pcbnew.PAD_SHAPE_ROUNDRECT: "roundrect",
    pcbnew.PAD_SHAPE_CHAMFERED_RECT: "chamfered_rect",
    pcbnew.PAD_SHAPE_CUSTOM: "custom",
}


def mm(value: int | float | None) -> float:
    if value is None:
        return 0.0
    return round(float(value) / 1_000_000.0, 4)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify(ref: str, value: str, pads: list[dict]) -> tuple[str, str, str]:
    """Return (classification, assembly_method, note)."""
    if ref.startswith("H"):
        return "PCB_FEATURE_MOUNTING_HOLE", "none", "Mechanical PCB feature; no component purchase."
    if ref.startswith("FID"):
        return "PCB_FEATURE_FIDUCIAL", "none", "PCB fiducial; no component purchase."
    if ref.startswith("TP"):
        return "PCB_FEATURE_TEST_PAD", "none", "Test pad; no physical test-point component assumed."
    if ref == "JP1":
        return "PCB_FEATURE_SOLDER_JUMPER", "solder bridge", "Solder jumper; default/open state must be verified."
    if not pads:
        return "MECHANICAL", "mechanical", "No electrical pads."
    if ref in {"J1A", "J1B"}:
        return "SOCKET_HEADER", "solder female header", "1x22 female socket for ESP32-S3-DevKitC-1."
    if ref == "U9":
        return "SOCKET_ADAPTER_IC", "DIP socket + SOP-to-DIP adapter", "74HCT125D is SOP-14; adapter required."
    if ref in {"J2", "J3", "J5", "J6", "J7", "J8", "TB1", "TB2"}:
        return "CONNECTOR", "solder", "Connector; verify pinout and mating part."
    if any(p["type"] in {"PTH", "NPTH"} for p in pads):
        return "THT_COMPONENT", "hand solder", "Through-hole component."
    return "SMD_COMPONENT", "reflow / hand solder", "SMD component."


def polarity_info(ref: str, pads: list[dict]) -> tuple[str, str]:
    """Return (polarity, note)."""
    if ref == "C1":
        positive = next((p for p in pads if p["net"].startswith("+5V")), None)
        if positive:
            return f"polarized electrolytic; positive pad {positive['pad']}", "Verify body marking against pad 1/polarity marking."
        return "polarized electrolytic", "Positive terminal not confirmed from net names."
    if ref == "D1":
        return "TVS diode; cathode orientation", "HOLD: verify cathode/anode against schematic before soldering."
    if ref == "Q1":
        return "MOSFET SOT-23; pin 1 gate", "Verify AO3400A marking and pinout."
    if ref == "U9":
        return "IC pin 1 / adapter pin 1", "Adapter mapping must be continuity-checked."
    if ref == "PS1":
        return "AC input / DC output module", "HOLD: verify HLK-5M05 pin identities and isolation."
    if ref in {"TB1", "TB2"}:
        return "terminal block pin 1", "Pin 1 defined by footprint; wire polarity must be verified."
    if ref.startswith("J"):
        return "connector pin 1", "Verify keying and pin 1 marking."
    if ref == "JP1":
        return "solder jumper open/closed", "Do not bridge unless PSU/USB power configuration is approved."
    return "not polarized", ""


def footprint_record(board, fp, board_key: str) -> dict:
    ref = fp.GetReference()
    value = fp.GetValue()
    fpid = fp.GetFPID()
    pos = fp.GetPosition()
    bbox = fp.GetBoundingBox(False, False)
    attrs = int(fp.GetAttributes())
    pads = []
    for pad in fp.Pads():
        drill = pad.GetDrillSize()
        pad_pos = pad.GetPosition()
        pads.append(
            {
                "pad": str(pad.GetNumber()),
                "type": PAD_TYPE.get(pad.GetAttribute(), str(pad.GetAttribute())),
                "shape": PAD_SHAPE.get(pad.GetShape(), str(pad.GetShape())),
                "x_mm": mm(pad_pos.x),
                "y_mm": mm(pad_pos.y),
                "size_x_mm": mm(pad.GetSize().x),
                "size_y_mm": mm(pad.GetSize().y),
                "drill_x_mm": mm(drill.x),
                "drill_y_mm": mm(drill.y),
                "net": str(pad.GetNetname()),
                "layers": str(pad.GetLayerSet().FmtHex()),
                "mask_margin_mm": mm(pad.GetLocalSolderMaskMargin()),
                "paste_margin_mm": mm(pad.GetLocalSolderPasteMargin()),
            }
        )
    classification, method, class_note = classify(ref, value, pads)
    polarity, polarity_note = polarity_info(ref, pads)
    models = []
    try:
        models = [getattr(m, "m_Filename", str(m)) for m in fp.Models()]
    except Exception:
        pass
    fields = {str(f.GetName()): str(f.GetText()) for f in fp.GetFields()}
    pin1 = next((p for p in pads if p["pad"] == "1"), None)
    return {
        "board": board_key,
        "ref": str(ref),
        "value": str(value),
        "library": str(fpid.GetLibNickname()),
        "footprint": str(fpid.GetLibItemName()),
        "x_mm": mm(pos.x),
        "y_mm": mm(pos.y),
        "rotation_deg": round(fp.GetOrientationDegrees(), 4),
        "side": "B" if fp.GetLayer() == pcbnew.B_Cu else "F",
        "attributes": attrs,
        "dnp": bool(attrs & pcbnew.FP_DNP),
        "exclude_from_bom": bool(attrs & pcbnew.FP_EXCLUDE_FROM_BOM),
        "exclude_from_pos": bool(attrs & pcbnew.FP_EXCLUDE_FROM_POS_FILES),
        "pad_count": len(pads),
        "pads": pads,
        "bbox_mm": {"x": mm(bbox.GetX()), "y": mm(bbox.GetY()), "w": mm(bbox.GetWidth()), "h": mm(bbox.GetHeight())},
        "datasheet": fields.get("Datasheet", ""),
        "description": fields.get("Description", ""),
        "fields": fields,
        "models": models,
        "classification": classification,
        "assembly_method": method,
        "polarity": polarity,
        "pin1_pad": pin1,
        "notes": "; ".join(x for x in [class_note, polarity_note] if x),
    }


def board_record(key: str, cfg: dict) -> tuple[dict, list[dict], list[dict], list[dict]]:
    path = cfg["file"]
    board = pcbnew.LoadBoard(str(path))
    bbox = board.GetBoardEdgesBoundingBox()
    footprints = [footprint_record(board, fp, key) for fp in board.GetFootprints()]
    pads = [dict(p, board=key, ref=fp["ref"], value=fp["value"], footprint=fp["footprint"]) for fp in footprints for p in fp["pads"]]
    nets = []
    for name, net in board.GetNetsByName().items():
        if not name:
            continue
        net_pads = [
            {"ref": fp["ref"], "pad": p["pad"], "type": p["type"]}
            for fp in footprints
            for p in fp["pads"]
            if p["net"] == name
        ]
        nets.append({"net": name, "code": net.GetNetCode(), "pad_count": len(net_pads), "pads": net_pads})
    texts = []
    for item in board.GetDrawings():
        if isinstance(item, pcbnew.PCB_TEXT):
            p = item.GetPosition()
            texts.append(
                {
                    "text": str(item.GetText()),
                    "x_mm": mm(p.x),
                    "y_mm": mm(p.y),
                    "layer": str(item.GetLayerName()),
                    "height_mm": mm(item.GetTextSize().x),
                }
            )
    summary = {
        "footprints": len(footprints),
        "pads": len(pads),
        "vias": len([t for t in board.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]),
        "tracks": len([t for t in board.GetTracks() if not isinstance(t, pcbnew.PCB_VIA)]),
        "nets": len(nets),
        "smd_footprints": sum(1 for fp in footprints if fp["classification"] == "SMD_COMPONENT"),
        "tht_footprints": sum(1 for fp in footprints if fp["classification"] == "THT_COMPONENT"),
        "connectors": sum(1 for fp in footprints if fp["classification"] == "CONNECTOR"),
        "pcb_features": sum(1 for fp in footprints if fp["classification"].startswith("PCB_FEATURE")),
        "socket_adapter": sum(1 for fp in footprints if fp["classification"] in {"SOCKET_HEADER", "SOCKET_ADAPTER_IC"}),
        "dnp": sum(1 for fp in footprints if fp["dnp"]),
        "exclude_bom": sum(1 for fp in footprints if fp["exclude_from_bom"]),
        "exclude_pos": sum(1 for fp in footprints if fp["exclude_from_pos"]),
    }
    record = {
        "board": key,
        "revision": cfg["revision"],
        "file": str(path.relative_to(ROOT)),
        "sha256": sha256(path),
        "width_mm": mm(bbox.GetWidth()),
        "height_mm": mm(bbox.GetHeight()),
        "thickness_mm": mm(board.GetDesignSettings().GetBoardThickness()),
        "copper_layers": board.GetCopperLayerCount(),
        "summary": summary,
        "footprints": footprints,
        "pads": pads,
        "nets": nets,
        "texts": texts,
    }
    return record, footprints, pads, nets



def clean_json(obj):
    if isinstance(obj, dict):
        return {str(k): clean_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean_json(v) for v in obj]
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    return str(obj)

def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: (v if isinstance(v, (str, int, float, bool)) or v is None else str(v)) for k, v in row.items()})


def main() -> int:
    all_records = {}
    for key, cfg in BOARDS.items():
        out = cfg["out"]
        out.mkdir(parents=True, exist_ok=True)
        record, footprints, pads, nets = board_record(key, cfg)
        all_records[key] = record
        (out / f"{key}_inventory.json").write_text(json.dumps(clean_json(record), indent=2), encoding="utf-8")
        fp_rows = []
        for fp in footprints:
            fp_rows.append(
                {
                    "board": key,
                    "ref": fp["ref"],
                    "value": fp["value"],
                    "library": fp["library"],
                    "footprint": fp["footprint"],
                    "x_mm": fp["x_mm"],
                    "y_mm": fp["y_mm"],
                    "rotation_deg": fp["rotation_deg"],
                    "side": fp["side"],
                    "pad_count": fp["pad_count"],
                    "classification": fp["classification"],
                    "assembly_method": fp["assembly_method"],
                    "polarity": fp["polarity"],
                    "dnp": fp["dnp"],
                    "exclude_bom": fp["exclude_from_bom"],
                    "exclude_pos": fp["exclude_from_pos"],
                    "bbox_w_mm": fp["bbox_mm"]["w"],
                    "bbox_h_mm": fp["bbox_mm"]["h"],
                    "models": ";".join(fp["models"]),
                    "notes": fp["notes"],
                }
            )
        write_csv(
            out / f"{key}_footprints.csv",
            fp_rows,
            [
                "board", "ref", "value", "library", "footprint", "x_mm", "y_mm", "rotation_deg",
                "side", "pad_count", "classification", "assembly_method", "polarity", "dnp",
                "exclude_bom", "exclude_pos", "bbox_w_mm", "bbox_h_mm", "models", "notes",
            ],
        )
        pad_rows = []
        for p in pads:
            pad_rows.append(
                {
                    "board": key, "ref": p["ref"], "value": p["value"], "footprint": p["footprint"],
                    "pad": p["pad"], "type": p["type"], "shape": p["shape"], "x_mm": p["x_mm"],
                    "y_mm": p["y_mm"], "size_x_mm": p["size_x_mm"], "size_y_mm": p["size_y_mm"],
                    "drill_x_mm": p["drill_x_mm"], "drill_y_mm": p["drill_y_mm"], "net": p["net"],
                    "layers": p["layers"], "mask_margin_mm": p["mask_margin_mm"],
                    "paste_margin_mm": p["paste_margin_mm"],
                }
            )
        write_csv(
            out / f"{key}_pads.csv",
            pad_rows,
            [
                "board", "ref", "value", "footprint", "pad", "type", "shape", "x_mm", "y_mm",
                "size_x_mm", "size_y_mm", "drill_x_mm", "drill_y_mm", "net", "layers",
                "mask_margin_mm", "paste_margin_mm",
            ],
        )
        net_rows = []
        for n in nets:
            net_rows.append({"board": key, "net": n["net"], "code": n["code"], "pad_count": n["pad_count"]})
        write_csv(out / f"{key}_nets.csv", net_rows, ["board", "net", "code", "pad_count"])
        print(f"{key}: {record['summary']}")
    (DOC / "audit").mkdir(parents=True, exist_ok=True)
    (DOC / "audit" / "source_hashes.json").write_text(json.dumps(clean_json({k: {"file": v["file"], "sha256": v["sha256"], "revision": v["revision"]} for k, v in all_records.items()}), indent=2), encoding="utf-8")
    (DOC / "audit" / "inventory_summary.json").write_text(json.dumps(clean_json({k: v["summary"] for k, v in all_records.items()}), indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
