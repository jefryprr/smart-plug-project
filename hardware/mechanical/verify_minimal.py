#!/usr/bin/env python3
"""Verification for the 5-print MINIMAL variant (MECH_R2).

Checks, in order:
1. mesh/STEP watertightness and bounds;
2. minimal body/lid feature removal (no USB opening/bosses, no RGB port);
3. boss positions against the actual carrier/PSU placement files;
4. component envelopes against the enclosure and each other;
5. screw-stack arithmetic;
6. minimal package file set.

This is a digital check only. It is not a safety, thermal, IP, or electrical
test. The printed enclosure remains PROTOTYPE_ONLY / NOT_FOR_MAINS_USE.
"""
from __future__ import annotations

import json
from math import hypot
from pathlib import Path

import cadquery as cq
import trimesh
import yaml

ROOT = Path(__file__).resolve().parents[2]
MECH = ROOT / "hardware" / "mechanical"
EXPORT = MECH / "export"
PKG = EXPORT / "MINIMAL_PRINT_PACKAGE"
OUT = MECH / "BOM_FIT_CHECK_MINIMAL.json"


def solid(name: str) -> cq.Solid:
    return cq.importers.importStep(str(EXPORT / name)).val()


def cyl(r: float, h: float, x: float, y: float, z: float, axis=(1, 0, 0)) -> cq.Solid:
    return cq.Solid.makeCylinder(r, h, cq.Vector(x, y, z), cq.Vector(*axis))


def box(dx: float, dy: float, dz: float, cx: float, cy: float, cz: float) -> cq.Solid:
    return cq.Solid.makeBox(dx, dy, dz, cq.Vector(cx - dx / 2, cy - dy / 2, cz - dz / 2))


def main() -> None:
    p = yaml.safe_load((MECH / "parameters.yaml").read_text(encoding="utf-8"))
    carrier = json.loads((ROOT / "hardware" / "carrier" / "placement.json").read_text(encoding="utf-8"))
    psu = json.loads((ROOT / "hardware" / "psu" / "placement.json").read_text(encoding="utf-8"))
    issues: list[str] = []
    notes: list[str] = []

    def check(cond: bool, message: str) -> None:
        if not cond:
            issues.append(message)

    def near(a: float, b: float, tol: float = 0.05) -> bool:
        return abs(a - b) <= tol

    # ------------------------------------------------------------------ meshes
    names = [
        "body_bottom_minimal.stl",
        "body_top_minimal.stl",
        "relay_shelf.stl",
        "button_plunger.stl",
        "devkit_key.stl",
        "socket_test_coupon.stl",
    ]
    mesh = {}
    for name in names:
        path = EXPORT / name
        check(path.exists(), f"missing {name}")
        if path.exists():
            m = trimesh.load(path, force="mesh")
            mesh[name] = {"watertight": bool(m.is_watertight), "bounds_mm": m.bounds.round(2).tolist()}
            check(bool(m.is_watertight), f"{name} not watertight")
    body_mesh = mesh.get("body_bottom_minimal.stl", {}).get("bounds_mm")
    if body_mesh:
        check(near(body_mesh[1][0] - body_mesh[0][0], 220.0, 0.5), "minimal body X != 220")
        check(near(body_mesh[1][1] - body_mesh[0][1], 120.0, 0.5), "minimal body Y != 120")
        check(near(body_mesh[1][2] - body_mesh[0][2], 60.0, 0.5), "minimal body Z != 60")

    body = solid("body_bottom_minimal.step")
    top = solid("body_top_minimal.step")
    shelf = solid("relay_shelf.step")
    key = solid("devkit_key.step")
    plunger = solid("button_plunger.step").translate(
        cq.Vector(p["button_center_xy"][0], p["button_center_xy"][1], p["button_plunger_bottom_z_mm"])
    )
    gasket = solid("gasket.step").translate(cq.Vector(0, 0, 60.0 - p["gasket_groove_depth_mm"]))

    # ------------------------------------------------- minimal body features
    body_checks = {
        "usb_wall_solid": body.isInside(cq.Vector(-42.0, -59.5, 30.0)),
        "usb_boss_left_solid": body.isInside(cq.Vector(-58.0, -59.5, 30.0)),
        "usb_boss_right_solid": body.isInside(cq.Vector(-26.0, -59.5, 30.0)),
        "socket_bore_void": not body.isInside(cq.Vector(110.0, 34.5, 35.0)),
        "pe_bore_void": not body.isInside(cq.Vector(45.0, 50.0, 4.0)),
        "gland_bore_void": not body.isInside(cq.Vector(20.0, 60.0, 18.0)),
        "gasket_groove_void": not body.isInside(cq.Vector(107.5, 0.0, 59.7)),
        "relay_shelf_pilot_void": not body.isInside(cq.Vector(70.0, -52.0, 44.0)),
        "devkit_key_pilot_void": not body.isInside(cq.Vector(-101.0, 28.5, 30.0)),
    }
    for name, ok in body_checks.items():
        check(ok, f"minimal body check failed: {name}")

    # --------------------------------------------------- minimal lid features
    lid_checks = {
        "button_guide_bore_void": not top.isInside(cq.Vector(-62.0, 28.0, 63.0)),
        "button_guide_ring_solid": top.isInside(cq.Vector(-54.5, 28.0, 63.0)),
        "button_top_hole_void": not top.isInside(cq.Vector(-62.0, 28.0, 69.0)),
        "rgb_port_solid": top.isInside(cq.Vector(-61.4, -19.2, 69.5)),
        "rgb_recess_solid": top.isInside(cq.Vector(-61.4, -19.2, 69.0)),
        "lid_screw_hole_void": not top.isInside(cq.Vector(100.0, 50.0, 65.0)),
        "lid_counterbore_void": not top.isInside(cq.Vector(100.0, 50.0, 69.0)),
    }
    for name, ok in lid_checks.items():
        check(ok, f"minimal lid check failed: {name}")

    # --------------------------------------------------------- intersections
    socket_can = cyl(22.7, 45.0, 65.0, 34.5, 35.0)
    f1_body = box(9.5, 22.0, 18.0, 87.5, -2.75, 20.6)  # BLX-A body between pads
    pzem = box(31.0, 74.0, 18.0, 20.0, 0.0, 19.0)
    psu_env = box(50.0, 65.0, 30.0, 69.0, -22.5, 25.0)
    relay = box(50.0, 41.0, 18.5, 79.0, -10.0, 46.25)
    carrier_pcb = box(100.0, 70.0, 1.6, -55.0, 0.0, 8.8)

    volumes = {
        "body_socket_can": body.intersect(socket_can).Volume(),
        "body_relay_shelf": body.intersect(shelf).Volume(),
        "body_devkit_key": body.intersect(key).Volume(),
        "top_button_plunger": top.intersect(plunger).Volume(),
        "body_gasket": body.intersect(gasket).Volume(),
        "body_f1": body.intersect(f1_body).Volume(),
        "body_pzem": body.intersect(pzem).Volume(),
        "body_psu": body.intersect(psu_env).Volume(),
        "body_relay": body.intersect(relay).Volume(),
        "shelf_socket_can": shelf.intersect(socket_can).Volume(),
        "shelf_relay": shelf.intersect(relay).Volume(),
    }
    for name, volume in volumes.items():
        check(volume < 1.0, f"{name} = {volume:.2f} mm3 (expected 0)")
    compression = top.intersect(gasket).Volume()
    check(400.0 < compression < 1200.0, f"lid/gasket compression {compression:.1f} mm3 outside 400..1200")
    check(body.intersect(carrier_pcb).Volume() < 1.0, "body intersects carrier PCB envelope")

    # ---------------------------------------------------- boss vs PCB holes
    ox, oy = p["pcb_origin_mm"]
    expected_carrier = {(ox + x, oy + y) for x, y in p["pcb_hole_positions_board_mm"]}
    actual_carrier = {(h["x"] + ox, h["y"] + oy) for h in carrier if h["ref"].startswith("H")}
    check(expected_carrier == actual_carrier, f"carrier boss/hole mismatch: {expected_carrier} vs {actual_carrier}")
    check(len(actual_carrier) == 4, "carrier must have 4 mounting holes")

    psu_ox, psu_oy = 44.0, -55.0
    expected_psu = {(x, y) for x, y in p["module_bosses"]["psu_board"]}
    actual_psu = {(psu_ox + h["x_mm"], psu_oy + h["y_mm"]) for h in psu if h["ref"].startswith("H")}
    check(expected_psu == actual_psu, f"PSU boss/hole mismatch: {expected_psu} vs {actual_psu}")
    check(len(actual_psu) == 3, "PSU must have 3 mounting holes")

    pzem_xs = sorted({x for x, _ in p["module_bosses"]["pzem"]})
    pzem_ys = sorted({y for _, y in p["module_bosses"]["pzem"]})
    check(near(pzem_xs[1] - pzem_xs[0], 23.0), "PZEM boss X spacing != 23")
    check(near(pzem_ys[1] - pzem_ys[0], 65.0), "PZEM boss Y spacing != 65")
    check(len(p["module_bosses"]["pzem"]) == 4, "PZEM must have 4 bosses")

    # J6 button position from the carrier placement -> enclosure.
    j6 = next((x for x in carrier if x["ref"] == "J6"), None)
    check(j6 is not None, "J6 button not found in carrier placement")
    if j6:
        bx, by = j6["x"] + ox, j6["y"] + oy
        check(near(bx, p["button_center_xy"][0], 0.1), f"button X {bx} != lid {p['button_center_xy'][0]}")
        check(near(by, p["button_center_xy"][1], 0.1), f"button Y {by} != lid {p['button_center_xy'][1]}")

    # --------------------------------------------------- envelope clearances
    socket_back_clear = 57.5 - (p["socket_center"][1] + 22.7)
    socket_shelf_clear = (p["socket_center"][1] - 22.7) - p["relay_shelf_plate_y_mm"][1]
    socket_f1_clear = (p["socket_center"][1] - 22.7) - 8.25
    relay_socket_clear = (p["socket_center"][1] - 22.7) - 10.5
    relay_lid_clear = 60.0 - 55.5
    socket_ledge_clear = 58.5 - (p["socket_center"][2] + 22.7)
    check(socket_back_clear > 0.0, f"socket/back wall clearance {socket_back_clear:.2f} <= 0")
    check(socket_shelf_clear > 0.0, f"socket/relay shelf clearance {socket_shelf_clear:.2f} <= 0")
    check(socket_f1_clear > 0.0, f"socket/F1 clearance {socket_f1_clear:.2f} <= 0")
    check(relay_socket_clear > 0.0, f"relay/socket clearance {relay_socket_clear:.2f} <= 0")
    check(relay_lid_clear > 3.0, f"relay/lid clearance {relay_lid_clear:.2f} <= 3")
    check(socket_ledge_clear > 0.0, f"socket/ledge clearance {socket_ledge_clear:.2f} <= 0")

    # PSU HLK and BLX-A tops below the shelf.
    hlk_top = 11.6 + 18.0
    fuse_top = 11.6 + 18.0
    tb1_top = 11.6 + 13.0
    check(hlk_top < p["relay_shelf_z_mm"], f"HLK top {hlk_top} >= shelf {p['relay_shelf_z_mm']}")
    check(fuse_top < p["relay_shelf_z_mm"], f"BLX-A top {fuse_top} >= shelf {p['relay_shelf_z_mm']}")
    check(tb1_top < p["relay_shelf_z_mm"], f"TB1 top {tb1_top} >= shelf {p['relay_shelf_z_mm']}")
    # TB1 corner vs round socket can at its top height.
    tb1_y_max = 7.0 + 4.5
    tb1_corner_radius = hypot(p["socket_center"][1] - tb1_y_max, p["socket_center"][2] - tb1_top)
    check(tb1_corner_radius > 22.7, f"TB1 corner {tb1_corner_radius:.2f} inside socket can")

    # DevKit key vs DevKit board.
    devkit_edge_x = -99.83
    devkit_pcb_top = 8.8 + 8.5 + 1.6  # carrier top + socket + PCB
    check(p["devkit_key_plate_z_mm"][0] >= devkit_pcb_top + 0.5, "key plate <0.5 mm above DevKit PCB")
    check(p["devkit_key_arm_z_mm"][0] >= devkit_pcb_top + 1.0, "key arm <1.0 mm above DevKit PCB")
    check(p["devkit_key_arm_z_mm"][1] > p["devkit_key_arm_z_mm"][0], "key arm z range invalid")
    check(p["devkit_key_plate_x_mm"][1] > devkit_edge_x, "key plate does not overlap board edge")
    check(p["devkit_key_arm_x_mm"][1] > p["devkit_key_plate_x_mm"][1], "key arm is not inboard")

    # ----------------------------------------------------- screw stack math
    stacks = {
        "carrier": {"spacer": 1.0, "pcb": 1.6, "insert": 5.0, "screw": 8.0},
        "pzem_direct": {"spacer": 2.0, "pcb": 1.6, "pilot": 5.5, "screw": 8.0},
        "psu_direct": {"spacer": 2.0, "pcb": 1.6, "pilot": 5.5, "screw": 8.0},
        "relay_shelf": {"tab": 2.0, "pilot": 5.5, "screw": 8.0},
        "devkit_key": {"plate": 2.0, "pilot": 5.5, "screw": 8.0},
        "lid": {"lid": 10.0, "insert": 5.0, "screw": 16.0},
        "socket": {"flange": 5.0, "wall": 2.5, "clearance": 2.0, "engagement": 6.5, "screw": 16.0},
        "pe": {"boss": 6.0, "ring": 1.0, "star": 0.5, "nut": 3.2, "screw": 12.0},
    }
    stack_result = {}
    for name, s in stacks.items():
        total = sum(v for k, v in s.items() if k != "screw")
        screw = s["screw"]
        stack_result[name] = {"stack_mm": round(total, 2), "screw_mm": screw, "delta_mm": round(screw - total, 2)}
        if name in {"carrier", "relay_shelf", "devkit_key", "lid"}:
            check(screw >= total - 0.05, f"{name} screw too short: {screw} < {total}")
        if name in {"pzem_direct", "psu_direct"}:
            check(screw < total, f"{name} screw bottoms: {screw} >= {total}")
            if screw - total > -2.0:
                notes.append(f"{name}: M3x8 engages {screw - (s['spacer'] + s['pcb']):.1f} mm; marginal but does not bottom.")
        if name == "pe":
            check(0.0 < screw - total < 3.0, f"PE screw delta {screw-total:.1f} mm outside 0..3")
            notes.append(f"PE: M4x12 leaves {screw-total:.1f} mm thread; M4x16 would leave {16-total:.1f} mm (too long).")
        if name == "socket":
            check(near(total, screw, 0.1), f"socket stack {total} != M4x16")

    # ------------------------------------------------------ package contents
    required_pkg = {
        "body_bottom_minimal.stl",
        "body_bottom_minimal.step",
        "body_top_minimal.stl",
        "body_top_minimal.step",
        "relay_shelf.stl",
        "relay_shelf.step",
        "button_plunger.stl",
        "button_plunger.step",
        "devkit_key.stl",
        "devkit_key.step",
        "socket_test_coupon.stl",
        "socket_test_coupon.step",
        "assembly_minimal.step",
        "MINIMAL_PRINT_README.md",
        "BOM_FIT_CHECK_MINIMAL.json",
    }
    for name in required_pkg:
        check((PKG / name).exists(), f"minimal package missing {name}")
    check((EXPORT / "MINIMAL_PRINT_PACKAGE.zip").exists(), "MINIMAL_PRINT_PACKAGE.zip missing")

    result = {
        "artifact": "hardware/mechanical/BOM_FIT_CHECK_MINIMAL.json",
        "variant": "minimal_print",
        "mechanical_revision": p.get("mechanical_revision"),
        "status": "PASS" if not issues else "FAIL",
        "issues": issues,
        "notes": notes,
        "body_feature_checks": body_checks,
        "lid_feature_checks": lid_checks,
        "intersections_mm3": {k: round(v, 3) for k, v in volumes.items()},
        "lid_gasket_compression_mm3": round(compression, 1),
        "clearances_mm": {
            "socket_back_wall": round(socket_back_clear, 2),
            "socket_relay_shelf": round(socket_shelf_clear, 2),
            "socket_f1": round(socket_f1_clear, 2),
            "relay_socket": round(relay_socket_clear, 2),
            "relay_lid_ring": round(relay_lid_clear, 2),
            "socket_gasket_ledge": round(socket_ledge_clear, 2),
        },
        "screw_stacks": stack_result,
        "placement": {
            "carrier_holes": sorted([list(x) for x in actual_carrier]),
            "psu_holes": sorted([list(x) for x in actual_psu]),
            "pzem_bosses": p["module_bosses"]["pzem"],
            "button_xy": [bx, by] if j6 else None,
        },
        "mesh": mesh,
        "limitations": [
            "Digital checks only; no physical fit.",
            "PZEM/PSU direct mount uses 2 mm insulating spacers; PSU board flex/creepage still needs review.",
            "M3x8 engagement in PZEM/PSU pilots is ~4.4 mm; M3x10 would be better if available.",
            "Socket can/flange, relay height, BLX-A cover swing, gland, and PZEM holes must be measured.",
            "No thermal, IP, PE continuity, hipot, creepage, or flammability test.",
            "Not for mains use.",
        ],
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": result["status"], "issues": issues, "notes": notes}, indent=2))
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
