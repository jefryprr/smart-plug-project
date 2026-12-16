#!/usr/bin/env python3
"""Independent placement audit: KiCad PCB footprints vs placement JSON vs
enclosure boss coordinates. Run with the KiCad Python (tools/kicad/bin/python.exe).

This does not replace DRC or physical measurement. It catches stale JSON, wrong
boss coordinates, and a few obvious envelope conflicts.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
MECH = ROOT / "hardware" / "mechanical"
OUT = MECH / "PLACEMENT_AUDIT.json"


def mm(v) -> float:
    return round(pcbnew.ToMM(v), 3)


def pos(fp) -> tuple[float, float, float]:
    p = fp.GetPosition()
    return mm(p.x), mm(p.y), round(fp.GetOrientationDegrees(), 3)


def main() -> None:
    text = (MECH / "parameters.yaml").read_text(encoding="utf-8")

    def nums(key: str):
        m = re.search(rf"^{key}:\s*\[([^\]]+)\]", text, re.M)
        if not m:
            raise SystemExit(f"parameter {key} not found")
        return [float(v) for v in m.group(1).split(",")]

    pcb_origin = nums("pcb_origin_mm")
    button_center = nums("button_center_xy")
    socket_center = nums("socket_center")
    relay_z = float(re.search(r"^relay_shelf_z_mm:\s*([\d.]+)", text, re.M).group(1))
    pcb_holes = ast.literal_eval(re.search(r"^pcb_hole_positions_board_mm:\s*(\[\[.*?\]\])", text, re.M).group(1))
    psu_bosses = ast.literal_eval(re.search(r"^\s+psu_board:\s*(\[\[.*?\]\])", text, re.M).group(1))

    carrier_pl = {r["ref"]: r for r in json.loads((ROOT / "hardware" / "carrier" / "placement.json").read_text(encoding="utf-8"))}
    psu_pl = {r["ref"]: r for r in json.loads((ROOT / "hardware" / "psu" / "placement.json").read_text(encoding="utf-8"))}

    carrier = pcbnew.LoadBoard(str(ROOT / "hardware" / "kicad" / "smartplug.kicad_pcb"))
    psu = pcbnew.LoadBoard(str(ROOT / "hardware" / "kicad" / "psu_rev_d.kicad_pcb"))

    issues: list[str] = []
    checks: dict[str, dict] = {}

    def compare(board, ref: str, pl: dict, keys: tuple[str, str]) -> tuple[float, float, float]:
        fp = board.FindFootprintByReference(ref)
        if fp is None:
            issues.append(f"{ref}: footprint not found in PCB")
            return (0.0, 0.0, 0.0)
        x, y, rot = pos(fp)
        jx, jy = float(pl[keys[0]]), float(pl[keys[1]])
        checks[ref] = {"pcb": [x, y, rot], "json": [jx, jy, float(pl.get("rot", 0.0))]}
        if abs(x - jx) > 0.05 or abs(y - jy) > 0.05:
            issues.append(f"{ref}: PCB ({x},{y}) != JSON ({jx},{jy})")
        return x, y, rot

    carrier_holes = []
    for ref in ("H1", "H2", "H3", "H4"):
        x, y, _ = compare(carrier, ref, carrier_pl[ref], ("x", "y"))
        carrier_holes.append((x, y))
    bx, by, _ = compare(carrier, "J6", carrier_pl["J6"], ("x", "y"))
    compare(carrier, "J1A", carrier_pl["J1A"], ("x", "y"))
    compare(carrier, "J1B", carrier_pl["J1B"], ("x", "y"))

    ox, oy = pcb_origin
    expected_carrier = {(ox + x, oy + y) for x, y in pcb_holes}
    actual_carrier = {(ox + x, oy + y) for x, y in carrier_holes}
    if expected_carrier != actual_carrier:
        issues.append(f"carrier boss/hole mismatch: {expected_carrier} vs {actual_carrier}")
    if abs((ox + bx) - button_center[0]) > 0.05 or abs((oy + by) - button_center[1]) > 0.05:
        issues.append("J6 button does not match lid button centre")

    psu_holes = []
    for ref in ("H1", "H3", "H4"):
        x, y, _ = compare(psu, ref, psu_pl[ref], ("x_mm", "y_mm"))
        psu_holes.append((x, y))
    for ref in ("PS1", "F1", "TB1", "TB2", "TF1", "MOV1", "J5", "J6", "J7"):
        compare(psu, ref, psu_pl[ref], ("x_mm", "y_mm"))

    psu_ox, psu_oy = 44.0, -55.0
    expected_psu = {(x, y) for x, y in psu_bosses}
    actual_psu = {(psu_ox + x, psu_oy + y) for x, y in psu_holes}
    if expected_psu != actual_psu:
        issues.append(f"PSU boss/hole mismatch: {expected_psu} vs {actual_psu}")

    f1 = psu.FindFootprintByReference("F1")
    fx, fy, frot = pos(f1)
    f1_x = (psu_ox + fx - 4.75, psu_ox + fx + 4.75)
    f1_y = (psu_oy + fy - 21.75, psu_oy + fy + 0.25)
    f1_top = 11.6 + 18.0
    socket_y_min = socket_center[1] - 22.7
    if not (f1_y[1] < socket_y_min):
        issues.append(f"F1 body y={f1_y} does not clear socket can y_min={socket_y_min:.2f}")
    if not (f1_top < relay_z):
        issues.append(f"F1 top {f1_top} does not clear relay shelf {relay_z}")

    ps1 = psu.FindFootprintByReference("PS1")
    hx, hy, _ = pos(ps1)
    hlk = (psu_ox + hx - 19.0, psu_ox + hx + 19.0, psu_oy + hy - 11.5, psu_oy + hy + 11.5, 11.6 + 18.0)
    if not (hlk[4] < relay_z):
        issues.append(f"HLK top {hlk[4]} does not clear relay shelf")
    if not (hlk[3] < socket_y_min):
        issues.append(f"HLK y max {hlk[3]} does not clear socket can y_min {socket_y_min:.2f}")

    psu_right = psu_ox + 50.0
    lid_boss_left = 100.0 - 4.0
    if not (psu_right < lid_boss_left):
        issues.append(f"PSU right edge {psu_right} overlaps lid boss at x={lid_boss_left}")

    result = {
        "artifact": "hardware/mechanical/PLACEMENT_AUDIT.json",
        "status": "PASS" if not issues else "FAIL",
        "issues": issues,
        "carrier_origin": [ox, oy],
        "psu_origin": [psu_ox, psu_oy],
        "carrier_holes_enclosure": sorted([list(x) for x in actual_carrier]),
        "psu_holes_enclosure": sorted([list(x) for x in actual_psu]),
        "button_enclosure": [ox + bx, oy + by],
        "f1_body_enclosure_x": [round(f1_x[0], 2), round(f1_x[1], 2)],
        "f1_body_enclosure_y": [round(f1_y[0], 2), round(f1_y[1], 2)],
        "f1_top_z": f1_top,
        "socket_can_y_min": round(socket_y_min, 2),
        "hlk_enclosure": [round(v, 2) for v in hlk],
        "psu_right_edge": psu_right,
        "lid_boss_left_edge": lid_boss_left,
        "footprints": checks,
        "limitations": [
            "Placement consistency only; not a physical fit or DRC.",
            "F1/TB/HLK body dimensions are envelope values.",
            "No thermal, IP, creepage, or safety test.",
        ],
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": result["status"], "issues": issues}, indent=2))
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
