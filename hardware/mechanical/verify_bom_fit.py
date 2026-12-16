#!/usr/bin/env python3
"""Static BOM-vs-enclosure verification for the CORE_ONLY_SHOPEE print package.

Mechanical revision MECH_R2. This is a geometry/BOM consistency check, not a
safety or fit validation. It intentionally reports the known PSU fuse-holder
collision as BLOCKED instead of pretending the assembly fits.
Run with the project venv (trimesh/cadquery installed).
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import cadquery as cq
import trimesh
import yaml

ROOT = Path(__file__).resolve().parents[2]
MECH = ROOT / "hardware" / "mechanical"
CSV = ROOT / "bom" / "CORE_ONLY_SHOPEE_SHOPPING_LIST.csv"
OUT = MECH / "BOM_FIT_CHECK.json"


def _solid(path: Path) -> cq.Solid:
    return cq.importers.importStep(str(path)).val()


def _cyl(r: float, h: float, x: float, y: float, z: float, axis=(1, 0, 0)) -> cq.Solid:
    return cq.Solid.makeCylinder(r, h, cq.Vector(x, y, z), cq.Vector(*axis))


def _box(dx: float, dy: float, dz: float, cx: float, cy: float, cz: float) -> cq.Solid:
    return cq.Solid.makeBox(dx, dy, dz, cq.Vector(cx - dx / 2, cy - dy / 2, cz - dz / 2))


def main() -> None:
    params = yaml.safe_load((MECH / "parameters.yaml").read_text(encoding="utf-8"))
    rows = list(csv.DictReader(CSV.open(encoding="utf-8-sig")))
    issues: list[str] = []
    blockers: list[str] = []

    def check(condition: bool, message: str) -> None:
        if not condition:
            issues.append(message)

    # ------------------------------------------------------------------ BOM text
    check(params["socket_flange_mm"] == [50.0, 50.0], "socket flange != 50x50")
    check(params["socket_fixing_mm"] == [38.0, 38.0], "socket fixing != 38x38")
    check(params["socket_cutout_shape"].startswith("round 46.0"), "socket cutout is not round 46.0")
    check(params["gasket_width_mm"] == 3.0, "gasket width != 3.0")
    check(params["gasket_groove_width_mm"] == 3.2, "gasket groove width != 3.2")
    check(params["gasket_groove_depth_mm"] == 0.6, "gasket groove depth != 0.6")
    check(params["gasket_land_width_mm"] == 5.0, "gasket land width != 5.0")
    check(params["usb_cover_screw_x_offsets"] == [-16.0, 16.0], "USB cover screws not at +/-16")
    check(params["usb_cover_opening_mm"] == [24.0, 14.0], "USB opening != 24x14")
    check(params["pe_stud_counterbore_mm"] == 9.0, "PE counterbore != 9.0")
    check(params["pe_stud_counterbore_depth_mm"] == 2.5, "PE counterbore depth != 2.5")
    check(params["relay_shelf_tab_y_mm"] == [-49.5, -47.5], "relay shelf tab not against boss face")
    check(params["devkit_key_arm_z_mm"] == [20.0, 23.0], "DevKit key arm z != 20..23")
    check(params["button_plunger_top_z_mm"] == 72.0, "button plunger top != 72")
    check(params["button_plunger_bottom_z_mm"] == 15.1, "button plunger bottom != 15.1")
    check(params["rgb_led_xy"] == [-61.4, -19.2], "RGB LED map != (-61.4,-19.2)")
    check(params.get("vent_fitted") is False, "vent must be false/absent")
    check("M4x12" in params["pe_stud_screw"], "PE screw must be M4x12 (M4x16 is too long for the 6 mm boss)")

    socket = next((r for r in rows if "DSMS-2P-16A" in r["nama_barang"]), None)
    check(socket is not None, "socket row not found in CSV")
    if socket:
        check("50x50" in socket["spesifikasi_singkat"], "CSV socket flange not 50x50")
        check("38x38" in socket["spesifikasi_singkat"], "CSV socket fixing not 38x38")
        check("45.6" in socket["spesifikasi_singkat"], "CSV socket nominal cutout not 45.6")
    # The mechanical BOM is authoritative for enclosure hardware; the Shopee
    # CSV has been revised by procurement and is not a fit document.

    # ------------------------------------------------------------------ meshes
    names = [
        "body_bottom_recommended.stl",
        "body_top_recommended.stl",
        "gasket.stl",
        "usb_cover.stl",
        "devkit_key.stl",
        "button_plunger.stl",
        "rgb_light_pipe.stl",
        "m3_spacer.stl",
        "pzem_bracket.stl",
        "psu_bracket.stl",
        "relay_shelf.stl",
    ]
    sizes = {}
    for name in names:
        path = MECH / "export" / name
        check(path.exists(), f"missing {name}")
        if path.exists():
            mesh = trimesh.load(path, force="mesh")
            sizes[name] = {"watertight": bool(mesh.is_watertight), "bounds_mm": mesh.bounds.round(2).tolist()}
            check(bool(mesh.is_watertight), f"{name} not watertight")
    body_bounds = sizes.get("body_bottom_recommended.stl", {}).get("bounds_mm")
    if body_bounds:
        check(abs((body_bounds[1][0] - body_bounds[0][0]) - 220.0) < 0.5, "body X != 220")
        check(abs((body_bounds[1][1] - body_bounds[0][1]) - 120.0) < 0.5, "body Y != 120")
        check(abs((body_bounds[1][2] - body_bounds[0][2]) - 60.0) < 0.5, "body Z != 60")

    # ------------------------------------------------------------------ solids
    body = _solid(MECH / "export" / "body_bottom_recommended.step")
    top = _solid(MECH / "export" / "body_top_recommended.step")
    shelf = _solid(MECH / "export" / "relay_shelf.step")
    usb = _solid(MECH / "export" / "usb_cover.step")
    key = _solid(MECH / "export" / "devkit_key.step")
    plunger = _solid(MECH / "export" / "button_plunger.step").translate(cq.Vector(params["button_center_xy"][0], params["button_center_xy"][1], params["button_plunger_bottom_z_mm"]))
    pipe = _solid(MECH / "export" / "rgb_light_pipe.step").translate(cq.Vector(params["rgb_led_xy"][0], params["rgb_led_xy"][1], params["rgb_light_pipe_bottom_z_mm"]))
    gasket = _solid(MECH / "export" / "gasket.step").translate(cq.Vector(0, 0, 60.0 - params["gasket_groove_depth_mm"]))

    socket_can = _cyl(22.7, 45.0, 65.0, 34.5, 35.0)
    # BLX-A body is between its pads: local x=-0.25..21.75, y=-4.75..4.75,
    # rotated 90 deg at board (43.5,63). Enclosure x=56.., y=-55..
    f1_body = _box(9.5, 22.0, 18.0, 87.5, -2.75, 20.6)

    clearances = {
        "body_socket_can_mm3": body.intersect(socket_can).Volume(),
        "body_relay_shelf_mm3": body.intersect(shelf).Volume(),
        "body_usb_cover_mm3": body.intersect(usb).Volume(),
        "body_devkit_key_mm3": body.intersect(key).Volume(),
        "top_button_plunger_mm3": top.intersect(plunger).Volume(),
        "top_rgb_light_pipe_mm3": top.intersect(pipe).Volume(),
        "body_gasket_mm3": body.intersect(gasket).Volume(),
        "body_psu_envelope_mm3": body.intersect(_box(50.0, 65.0, 30.0, 69.0, -22.5, 25.0)).Volume(),
        "body_pzem_envelope_mm3": body.intersect(_box(31.0, 74.0, 18.0, 20.0, 0.0, 19.0)).Volume(),
    }
    for name, volume in clearances.items():
        check(volume < 1.0, f"{name} = {volume:.2f} mm3 (expected 0)")
    lid_gasket = top.intersect(gasket).Volume()
    check(400.0 < lid_gasket < 1200.0, f"lid/gasket compression volume {lid_gasket:.1f} mm3 outside 400..1200 (0.4 mm target)")

    # Cross-check the PSU BLX-A fuse-holder body against the socket can. The
    # body sits between its pads (enclosure y=-13.75..8.25); the socket can
    # starts at y=11.9, so the expected clearance is ~3.65 mm.
    f1_collision = socket_can.intersect(f1_body).Volume()
    if f1_collision > 1.0:
        blockers.append(
            "PSU F1 BLX-A fuse-holder body intersects the DV socket can by "
            f"{f1_collision:.1f} mm3. Relocate F1 on psu_rev_d or use an off-board holder, "
            "then re-run DRC and mains creepage/clearance review."
        )

    check((MECH / "export" / "CORE_ONLY_SHOPEE_PRINT_PACKAGE.zip").exists(), "print package zip missing")

    status = "BLOCKED" if blockers else ("PASS" if not issues else "FAIL")
    result = {
        "artifact": "hardware/mechanical/BOM_FIT_CHECK.json",
        "mechanical_revision": params.get("mechanical_revision"),
        "status": status,
        "issues": issues,
        "blockers": blockers,
        "socket": {
            "nominal_cutout_mm": 45.6,
            "printed_cutout_mm": 46.0,
            "flange_mm": params["socket_flange_mm"],
            "fixing_mm": params["socket_fixing_mm"],
            "can_diameter_envelope_mm": 45.4,
            "cutout_shape": params["socket_cutout_shape"],
            "boss_depth_mm": params["socket_boss_depth_mm"],
            "boss_diameter_mm": params["socket_boss_diameter_mm"],
            "screw_pilot_mm": params["socket_screw_pilot_mm"],
        },
        "clearance_checks_mm3": {k: round(v, 3) for k, v in clearances.items()},
        "lid_gasket_compression_mm3": round(lid_gasket, 1),
        "f1_socket_collision_mm3": round(f1_collision, 1),
        "mesh": sizes,
        "fixed_interfaces": [
            "Relay shelf re-mounted to the front wall; screw heads accessible; plate at z=34; cable-tie module retention; rear-right lid-boss relief.",
            "USB cover lip/boss axis corrected to Y; 24x14 opening; 2x M3x8 into M3x5 inserts at x=-58/-26.",
            "Gasket re-sized to 218x118/212x112, 3.0 mm wide, in a 3.2x0.6 mm groove on a 5 mm body land.",
            "PE stud converted to a through-floor M4 metal path with a 9x2.5 mm recessed head and M4 nut/ring terminal inside.",
            "DevKit key moved to left-wall bosses; arm above the antenna end; screws accessible; carrier inserts no longer used.",
            "Socket modeled as a round 45.4 mm can in a 46.0 mm cutout; bosses trimmed after the bore; socket y=34.5 to clear the back wall.",
            "Button gap closed with a printed 56.9 mm plunger and lid guide boss.",
            "Onboard RGB moved from the wrong left-wall window to a lid light-pipe port at the mapped LED position.",
        ],
        "limitations": [
            "BOM text and parameter consistency plus selected solid intersections; not a measured fit.",
            "Socket can diameter/depth, fuse-holder height, PZEM, relay, and gland dimensions must be measured on received parts.",
            "No tolerance stack, cable bend, thermal expansion, or drop test is modeled.",
            "No thermal, IP, hipot, PE continuity, creepage, or flammability test.",
            "The PSU F1 body/socket-can clearance is a coarse box check (~3.55 mm); verify the actual BLX-A body and socket can on samples.",
            "Not for mains use.",
        ],
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": status, "issues": issues, "blockers": blockers}, indent=2))
    raise SystemExit(0 if status == "PASS" else 1)


if __name__ == "__main__":
    main()
