#!/usr/bin/env python3
"""Audit track corner angles on the PSU and carrier boards.

This is a DFM/electrical screening aid, not a safety proof. It reports corners
where exactly two track segments meet on the same net/layer, and flags acute
angles separately from 90-degree corners.
"""
from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "trace_angle_audit_20261126.json"

BOARDS = {
    "psu": ROOT / "hardware" / "kicad" / "psu_rev_d.kicad_pcb",
    "carrier": ROOT / "hardware" / "kicad" / "smartplug.kicad_pcb",
}
MAINS = {"L_IN", "N_MAINS", "L_FUSED", "L_LOAD"}
POWER = {"+5V", "+5V_PRE", "+5V_IN", "+3V3", "GND"}


def key(x: float, y: float) -> tuple[float, float]:
    return round(x, 3), round(y, 3)


def angle_between(v1: tuple[float, float], v2: tuple[float, float]) -> float:
    n1 = math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 == 0 or n2 == 0:
        return 180.0
    dot = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
    return math.degrees(math.acos(dot))


def near_item(x: float, y: float, items: list[tuple[float, float]], radius: float = 0.05) -> bool:
    return any(math.hypot(x - ix, y - iy) <= radius for ix, iy in items)


def audit(name: str, path: Path) -> dict:
    board = pcbnew.LoadBoard(str(path))
    pads = []
    vias = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            p = pad.GetPosition()
            pads.append((pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)))
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            p = item.GetPosition()
            vias.append((pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)))

    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            continue
        s, e = item.GetStart(), item.GetEnd()
        sx, sy = pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)
        ex, ey = pcbnew.ToMM(e.x), pcbnew.ToMM(e.y)
        groups[(item.GetNetname(), item.GetLayerName())].append({
            "start": key(sx, sy),
            "end": key(ex, ey),
            "width": round(pcbnew.ToMM(item.GetWidth()), 3),
        })

    corners = []
    for (net, layer), segs in groups.items():
        at: dict[tuple[float, float], list[dict]] = defaultdict(list)
        for seg in segs:
            at[seg["start"]].append(seg)
            at[seg["end"]].append(seg)
        for point, touching in at.items():
            if len(touching) != 2:
                continue
            a, b = touching
            # Vector from the corner to the other endpoint of each segment.
            def other(seg):
                return seg["end"] if seg["start"] == point else seg["start"]
            oa, ob = other(a), other(b)
            va = (oa[0] - point[0], oa[1] - point[1])
            vb = (ob[0] - point[0], ob[1] - point[1])
            angle = angle_between(va, vb)
            at_pad = near_item(point[0], point[1], pads)
            at_via = near_item(point[0], point[1], vias)
            corners.append({
                "net": net,
                "layer": layer,
                "x": point[0],
                "y": point[1],
                "angle_deg": round(angle, 1),
                "width_mm": max(a["width"], b["width"]),
                "at_pad": at_pad,
                "at_via": at_via,
            })

    # Bucket only real trace bends (not pad/via terminals).
    bends = [c for c in corners if not c["at_pad"] and not c["at_via"]]
    # Angle ~0 means two collinear segments overlap in the same direction; it
    # is a redundant/duplicate stub, not a sharp corner.
    overlap = [c for c in bends if c["angle_deg"] < 10]
    acute = [c for c in bends if 10 <= c["angle_deg"] < 80]
    right = [c for c in bends if 80 <= c["angle_deg"] <= 100]
    fortyfive = [c for c in bends if 100 < c["angle_deg"] < 170]
    straight = [c for c in bends if c["angle_deg"] >= 170]

    def summarize(items):
        by_net: dict[str, int] = defaultdict(int)
        for c in items:
            by_net[c["net"]] += 1
        return dict(sorted(by_net.items()))

    return {
        "board": name,
        "file": str(path.relative_to(ROOT)),
        "corners_total": len(corners),
        "trace_bends_excluding_pads_vias": len(bends),
        "overlap_lt_10": len(overlap),
        "acute_10_80": len(acute),
        "right_80_100": len(right),
        "other_100_170": len(fortyfive),
        "straight_ge_170": len(straight),
        "right_by_net": summarize(right),
        "acute_by_net": summarize(acute),
        "overlap_by_net": summarize(overlap),
        "right_on_mains": [c for c in right if c["net"] in MAINS],
        "right_on_power": [c for c in right if c["net"] in POWER],
        "acute_details": acute,
        "overlap_details": overlap,
    }


def main() -> int:
    result = {
        "generated_at": "2026-11-26",
        "note": "Corner-angle screen only. 90-degree corners are generally acceptable for 50 Hz mains, DC, and low-speed signals; acute (<80 deg) corners are the DFM concern.",
        "boards": [audit(name, path) for name, path in BOARDS.items()],
    }
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
