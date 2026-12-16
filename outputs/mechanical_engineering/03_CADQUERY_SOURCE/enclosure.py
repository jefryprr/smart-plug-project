"""Parametric 220 x 120 x 70 CORE_ONLY enclosure, mechanical revision MECH_R2.

Prototype mechanical design only. It is not a certified electrical enclosure.
The model is sized for the CORE_ONLY_SHOPEE shopping list:
- DV DSMS-2P-16A surface socket: round can, 50x50 flange, 38x38 fixing
- PZEM-004T V4 PCB approx 74 x 31 x 18 mm
- HW-383 class 2-channel relay, 50 x 41 x 18.5 mm, cable-tie retained
- M3 x 5 mm heat-set inserts (10): 4 lid + 4 carrier + 2 USB cover
- M3 x 8 module screws, M3 x 16 lid screws, M4 x 16 socket/PE
- No M12 vent fitted and no vent hole in this revision (deferred)
- 3.0 x 1.0 mm gasket in a 3.2 x 0.6 mm body groove
- Printed button plunger and lid light pipe for the onboard RGB

Run:
  .venv\\Scripts\\python.exe hardware\\mechanical\\source\\enclosure.py --preset recommended
  .venv\\Scripts\\python.exe hardware\\mechanical\\source\\enclosure.py --variant minimal
"""
from __future__ import annotations

import argparse
from pathlib import Path

import cadquery as cq
import yaml

ROOT = Path(__file__).resolve().parents[3]
PARAMS = ROOT / "hardware" / "mechanical" / "parameters.yaml"
EXPORT = ROOT / "hardware" / "mechanical" / "export"
EXPORT.mkdir(parents=True, exist_ok=True)


def load_params() -> dict:
    return yaml.safe_load(PARAMS.read_text(encoding="utf-8"))


def _rounded_box(length: float, width: float, height: float, radius: float, z: float = 0.0) -> cq.Workplane:
    box = cq.Workplane("XY").box(length, width, height, centered=(True, True, False)).translate((0, 0, z))
    if radius > 0:
        box = box.edges("|Z").fillet(radius)
    return box


def _rounded_ring(
    outer: tuple[float, float],
    inner: tuple[float, float],
    height: float,
    z: float,
    outer_radius: float,
    inner_radius: float,
) -> cq.Workplane:
    shell = _rounded_box(outer[0], outer[1], height, outer_radius, z)
    hole = _rounded_box(inner[0], inner[1], height + 1.0, inner_radius, z - 0.5)
    return shell.cut(hole)


def _cylinder(radius: float, height: float, x: float, y: float, z: float, axis: tuple[float, float, float] = (0, 0, 1)) -> cq.Workplane:
    solid = cq.Solid.makeCylinder(radius, height, cq.Vector(x, y, z), cq.Vector(*axis))
    return cq.Workplane(obj=solid)


def _box(dx: float, dy: float, dz: float, x: float, y: float, z: float) -> cq.Workplane:
    return cq.Workplane("XY").box(dx, dy, dz).translate((x, y, z))


def _board_to_enclosure(params: dict, bx: float, by: float) -> tuple[float, float]:
    ox, oy = params["pcb_origin_mm"]
    return (ox + bx, oy + by)


def build_bottom(include_usb: bool = True) -> cq.Workplane:
    p = load_params()
    length = float(p["enclosure_length_mm"])
    width = float(p["width_mm"])
    bottom_h = float(p["bottom_height_mm"])
    wall = float(p["wall_thickness_mm"])
    radius = float(p["corner_radius_mm"])

    body = _rounded_box(length, width, bottom_h, radius).faces(">Z").shell(-wall)

    # Lid screw bosses with M3x5 heat-set insert holes.
    for x, y in p["lid_screw_positions"]:
        body = body.union(_cylinder(float(p["lid_screw_boss_diameter_mm"]) / 2, bottom_h - wall, x, y, wall))
    for x, y in p["lid_screw_positions"]:
        body = body.cut(_cylinder(float(p["lid_insert_hole_mm"]) / 2, float(p["lid_insert_depth_mm"]), x, y, bottom_h - float(p["lid_insert_depth_mm"])))

    # Carrier bosses with M3x5 heat-set insert holes.
    for bx, by in p["pcb_hole_positions_board_mm"]:
        x, y = _board_to_enclosure(p, bx, by)
        body = body.union(_cylinder(float(p["carrier_standoff_diameter_mm"]) / 2, 5.5, x, y, wall))
        body = body.cut(_cylinder(float(p["carrier_insert_hole_mm"]) / 2, float(p["carrier_insert_depth_mm"]), x, y, wall))

    # Module bosses (self-tapping M3x8 into 2.5 mm pilots).
    for name, points in p["module_bosses"].items():
        top = float(p["module_boss_height_mm"][name])
        for x, y in points:
            body = body.union(_cylinder(float(p["module_boss_diameter_mm"]) / 2, top - wall, x, y, wall))
            body = body.cut(_cylinder(float(p["module_boss_pilot_mm"]) / 2, float(p["module_boss_pilot_depth_mm"]), x, y, top - float(p["module_boss_pilot_depth_mm"])))

    # PE stud: through-floor M4 metal path. The 9 mm counterbore from below
    # leaves a 1.5 mm annular shelf on the 12 mm boss; the screw head is recessed.
    pe_x, pe_y = p["pe_stud_xy"]
    pe_boss_d = float(p["pe_stud_boss_diameter_mm"])
    pe_boss_h = float(p["pe_stud_boss_height_mm"])
    body = body.union(_cylinder(pe_boss_d / 2, pe_boss_h, pe_x, pe_y, wall))
    body = body.cut(_cylinder(float(p["pe_stud_hole_mm"]) / 2, 10.0, pe_x, pe_y, -1.0))
    body = body.cut(_cylinder(float(p["pe_stud_counterbore_mm"]) / 2, float(p["pe_stud_counterbore_depth_mm"]) + 0.1, pe_x, pe_y, -0.1))

    # Internal barrier with two grommet holes.
    barrier_x = float(p["barrier_x_mm"])
    barrier_h = float(p["barrier_height_mm"])
    y0, y1 = p["barrier_y_mm"]
    body = body.union(
        cq.Workplane("XY").box(2.0, y1 - y0, barrier_h, centered=(True, True, False)).translate((barrier_x, (y0 + y1) / 2, wall))
    )
    for hy, hz in p["barrier_hole_yz"]:
        body = body.cut(_cylinder(float(p["barrier_hole_diameter_mm"]) / 2, 4.0, barrier_x, hy, hz, axis=(1, 0, 0)))

    # DV surface socket: round 46.0 mm cutout, 50x50 flange land, 38x38 M4 fixing.
    # Bosses are unioned first, then the socket bore trims their inner crescents
    # so the 45.6 mm can cannot rub on a boss. Pilot/clearance holes follow.
    sx, sy, sz = p["socket_center"]
    cw, ch = p["socket_cutout_mm"]
    boss_outer_x = length / 2 - wall  # inner face of the right wall
    boss_depth = float(p["socket_boss_depth_mm"])
    boss_start = boss_outer_x - boss_depth
    fx, fz = p["socket_fixing_mm"]
    for dy in (-fx / 2, fx / 2):
        for dz in (-fz / 2, fz / 2):
            body = body.union(_cylinder(float(p["socket_boss_diameter_mm"]) / 2, boss_depth, boss_start, sy + dy, sz + dz, axis=(1, 0, 0)))
    body = body.cut(_cylinder(max(cw, ch) / 2, 20.5, boss_start, sy, sz, axis=(1, 0, 0)))
    fw, fh = p["socket_flange_mm"]
    body = body.cut(_box(float(p["socket_flange_recess_mm"]), fw, fh, length / 2 - float(p["socket_flange_recess_mm"]) / 2, sy, sz))
    for dy in (-fx / 2, fx / 2):
        for dz in (-fz / 2, fz / 2):
            body = body.cut(_cylinder(float(p["socket_screw_pilot_mm"]) / 2, boss_depth, boss_start, sy + dy, sz + dz, axis=(1, 0, 0)))
            body = body.cut(_cylinder(float(p["socket_screw_hole_mm"]) / 2, 5.0, boss_outer_x - 2.0, sy + dy, sz + dz, axis=(1, 0, 0)))

    # M16 cable gland on the back wall (away from socket/PSU).
    gx, _gy, gz = p["cable_gland_center"]
    body = body.union(_cylinder(float(p["cable_gland_boss_diameter_mm"]) / 2, float(p["cable_gland_boss_depth_mm"]), gx, width / 2 - wall, gz, axis=(0, -1, 0)))
    body = body.cut(_cylinder(float(p["cable_gland_thread_mm"]) / 2, 12.0, gx, width / 2, gz, axis=(0, -1, 0)))

    # No M12 vent fitted and no vent hole in this revision.

    # Front USB service opening (24 x 14) and two Y-axis insert bosses.
    # The minimal variant omits this whole feature; USB is accessed by opening
    # the lid instead.
    if include_usb:
        ux, uy, uz = p["usb_cover_center"]
        uw, uh = p["usb_cover_opening_mm"]
        for dx in p["usb_cover_screw_x_offsets"]:
            body = body.union(_cylinder(float(p["usb_cover_boss_diameter_mm"]) / 2, float(p["usb_cover_boss_depth_mm"]), ux + dx, -width / 2 + wall, uz, axis=(0, 1, 0)))
            body = body.cut(_cylinder(float(p["usb_cover_insert_hole_mm"]) / 2, float(p["usb_cover_insert_depth_mm"]), ux + dx, -width / 2, uz, axis=(0, 1, 0)))
        body = body.cut(_box(uw, 12.0, uh, ux, uy, uz))

    # Relay shelf front-wall bosses. Screws enter from inside (+Y to -Y).
    for bx, by, bz in p["relay_shelf_bosses"]:
        body = body.union(_cylinder(float(p["relay_shelf_boss_diameter_mm"]) / 2, float(p["relay_shelf_boss_depth_mm"]), bx, by, bz, axis=(0, 1, 0)))
        body = body.cut(_cylinder(float(p["relay_shelf_pilot_mm"]) / 2, float(p["relay_shelf_pilot_depth_mm"]), bx, by + float(p["relay_shelf_boss_depth_mm"]), bz, axis=(0, -1, 0)))

    # DevKit key left-wall bosses. Screws enter from inside (+X to -X).
    for bx, by, bz in p["devkit_key_bosses"]:
        body = body.union(_cylinder(float(p["devkit_key_boss_diameter_mm"]) / 2, float(p["devkit_key_boss_depth_mm"]), bx, by, bz, axis=(1, 0, 0)))
        body = body.cut(_cylinder(float(p["devkit_key_pilot_mm"]) / 2, float(p["devkit_key_pilot_depth_mm"]), bx + float(p["devkit_key_boss_depth_mm"]), by, bz, axis=(-1, 0, 0)))

    # Gasket land: 5 mm ledge on the body rim with a 3.2 x 0.6 mm groove.
    land_h = float(p["gasket_land_thickness_mm"])
    land_z = float(p["gasket_land_bottom_z_mm"])
    body = body.union(_rounded_ring(
        (length - 0.2, width - 0.2),
        (length - 10.0, width - 10.0),
        land_h,
        land_z,
        radius - 0.1,
        0.0,
    ))
    groove_w = float(p["gasket_groove_width_mm"])
    gasket_center = p["gasket_centerline_mm"]
    groove_outer = (gasket_center[0] + groove_w, gasket_center[1] + groove_w)
    groove_inner = (gasket_center[0] - groove_w, gasket_center[1] - groove_w)
    body = body.cut(_rounded_ring(
        groove_outer,
        groove_inner,
        float(p["gasket_groove_depth_mm"]),
        bottom_h - float(p["gasket_groove_depth_mm"]),
        radius - 1.0,
        0.0,
    ))

    # Shallow label recess on the front wall.
    lx, ly, lz = p["label_recess_center"]
    lw, ld, lh = p["label_recess_mm"]
    body = body.cut(_box(lw, ld, lh, lx, ly, lz))
    return body


def build_top(include_rgb: bool = True) -> cq.Workplane:
    p = load_params()
    length = float(p["enclosure_length_mm"])
    width = float(p["width_mm"])
    bottom_h = float(p["bottom_height_mm"])
    top_h = float(p["top_height_mm"])
    wall = float(p["wall_thickness_mm"])
    radius = float(p["corner_radius_mm"])

    lid = _rounded_box(length, width, top_h, radius, bottom_h)
    lid = lid.faces("<Z").shell(-wall)

    # Lid pressure ring over the gasket groove.
    lid = lid.union(_rounded_ring(
        (length - 2.0, width - 2.0),
        (length - 12.0, width - 12.0),
        2.5,
        bottom_h,
        radius - 1.0,
        max(0.0, radius - 5.0),
    ))

    # Lid screws: clearance + counterbore from the top face.
    for x, y in p["lid_screw_positions"]:
        lid = lid.cut(_cylinder(float(p["lid_screw_clearance_mm"]) / 2, 12.0, x, y, bottom_h - 1.0))
        lid = lid.cut(_cylinder(float(p["lid_screw_counterbore_diameter_mm"]) / 2, float(p["lid_screw_counterbore_depth_mm"]), x, y, bottom_h + top_h - float(p["lid_screw_counterbore_depth_mm"])))

    # Button: 12 mm hole through the 2 mm top skin, with a printed guide boss
    # hanging below the lid to guide the long plunger down to the tactile switch.
    bx, by = p["button_center_xy"]
    lid = lid.union(_cylinder(float(p["button_guide_boss_od_mm"]) / 2, 8.0, bx, by, bottom_h))
    lid = lid.cut(_cylinder(float(p["button_guide_boss_id_mm"]) / 2, 8.5, bx, by, bottom_h - 0.5))
    lid = lid.cut(_cylinder(float(p["button_diameter_mm"]) / 2, float(p["button_hole_depth_mm"]), bx, by, p["button_guide_boss_top_z_mm"]))
    lid = lid.cut(_cylinder(float(p["button_diameter_mm"]) / 2, 1.0, bx, by, bottom_h + top_h))

    # Onboard RGB light-pipe port above the mapped LED position. The minimal
    # variant keeps the lid closed; the RGB is not visible from outside.
    if include_rgb:
        rx, ry = p["rgb_led_xy"]
        lid = lid.cut(_cylinder(float(p["rgb_light_pipe_hole_mm"]) / 2, top_h + 1.0, rx, ry, bottom_h - 0.5))
        lid = lid.cut(_cylinder(float(p["rgb_light_pipe_recess_diameter_mm"]) / 2, float(p["rgb_light_pipe_recess_mm"]), rx, ry, bottom_h + top_h - float(p["rgb_light_pipe_recess_mm"])))
    return lid


def build_gasket() -> cq.Workplane:
    p = load_params()
    ow, oh = p["gasket_outer_mm"]
    iw, ih = p["gasket_inner_mm"]
    t = float(p["gasket_thickness_mm"])
    return _rounded_ring(
        (float(ow), float(oh)),
        (float(iw), float(ih)),
        t,
        0.0,
        float(p["corner_radius_mm"]) - 1.0,
        1.0,
    )


def build_usb_cover() -> cq.Workplane:
    p = load_params()
    ux, uy, uz = p["usb_cover_center"]
    pw, ph, pt = p["usb_cover_plate_mm"]
    lw, lh, ld = p["usb_cover_lip_mm"]
    plate = _box(float(pw), float(pt), float(ph), ux, uy - float(pt) / 2, uz)
    lip = _box(float(lw), float(ld), float(lh), ux, uy + float(ld) / 2, uz)
    cover = plate.union(lip)
    cb_d, cb_depth = p["usb_cover_screw_counterbore_mm"]
    for dx in p["usb_cover_screw_x_offsets"]:
        cover = cover.cut(_cylinder(1.6, 12.0, ux + dx, uy - float(pt) - 1.0, uz, axis=(0, 1, 0)))
        cover = cover.cut(_cylinder(float(cb_d) / 2, float(cb_depth), ux + dx, uy - float(pt), uz, axis=(0, 1, 0)))
    return cover


def build_devkit_key() -> cq.Workplane:
    p = load_params()
    px0, px1 = p["devkit_key_plate_x_mm"]
    ax0, ax1 = p["devkit_key_arm_x_mm"]
    az0, az1 = p["devkit_key_arm_z_mm"]
    py0, py1 = p["devkit_key_plate_y_mm"]
    pz0, pz1 = p["devkit_key_plate_z_mm"]
    plate = _box(px1 - px0, py1 - py0, pz1 - pz0, (px0 + px1) / 2, (py0 + py1) / 2, (pz0 + pz1) / 2)
    arm = _box(ax1 - ax0, py1 - py0, az1 - az0, (ax0 + ax1) / 2, (py0 + py1) / 2, (az0 + az1) / 2)
    key = plate.union(arm)
    for y in p["devkit_key_screw_y"]:
        key = key.cut(_cylinder(1.6, 6.0, px0 - 1.0, y, p["devkit_key_screw_z"], axis=(1, 0, 0)))
    return key


def build_button_plunger() -> cq.Workplane:
    p = load_params()
    cap_d, cap_h = p["button_plunger_cap_mm"]
    stem_d, stem_h = p["button_plunger_stem_mm"]
    shaft_d = float(p["button_plunger_shaft_mm"])
    foot_d, foot_h = p["button_plunger_foot_mm"]
    total = p["button_plunger_top_z_mm"] - p["button_plunger_bottom_z_mm"]

    foot = _cylinder(float(foot_d) / 2, float(foot_h), 0, 0, 0)
    shaft_h = total - float(foot_h) - float(stem_h) - float(cap_h)
    shaft = _cylinder(float(shaft_d) / 2, shaft_h, 0, 0, float(foot_h))
    stem = _cylinder(float(stem_d) / 2, float(stem_h), 0, 0, float(foot_h) + shaft_h)
    cap = _cylinder(float(cap_d) / 2, float(cap_h), 0, 0, float(foot_h) + shaft_h + float(stem_h))
    plunger = foot.union(shaft).union(stem).union(cap)
    plunger = plunger.faces("<Z").chamfer(0.4)
    return plunger


def build_rgb_light_pipe() -> cq.Workplane:
    p = load_params()
    pipe_h = float(p["rgb_light_pipe_length_mm"])
    pipe_d = float(p["rgb_light_pipe_od_mm"])
    flange_d = float(p["rgb_light_pipe_recess_diameter_mm"]) - 0.2
    flange_h = float(p["rgb_light_pipe_recess_mm"])
    pipe = _cylinder(pipe_d / 2, pipe_h, 0, 0, 0)
    flange = _cylinder(flange_d / 2, flange_h, 0, 0, pipe_h)
    light_pipe = pipe.union(flange)
    light_pipe = light_pipe.faces("<Z").chamfer(0.5)
    return light_pipe


def build_socket_coupon() -> cq.Workplane:
    """70 x 70 x 8 mm socket-fit/insert test coupon.

    Tests the 46.0 mm socket can bore, the 50 x 50 flange recess, the 38 x 38
    M4 fixing pattern, one M3 heat-set insert hole, and one M3 pilot.
    Print this before the body if the socket can has not been measured.
    """
    plate = _rounded_box(70.0, 70.0, 8.0, 4.0)
    plate = plate.cut(_cylinder(23.0, 9.0, 0.0, 0.0, -0.5))
    plate = plate.cut(_box(50.0, 50.0, 0.8, 0.0, 0.0, 7.6))
    for dx in (-19.0, 19.0):
        for dy in (-19.0, 19.0):
            plate = plate.cut(_cylinder(1.65, 9.0, dx, dy, -0.5))
    # M3 insert test (4.2 x 5.5) and M3 self-tap pilot (2.5 x 5.5).
    plate = plate.cut(_cylinder(2.1, 5.5, 30.0, 30.0, 2.5))
    plate = plate.cut(_cylinder(1.25, 5.5, 30.0, -30.0, 2.5))
    return plate


def build_assembly(
    include_usb: bool = True,
    include_rgb: bool = True,
    include_brackets: bool = True,
    include_shelf: bool = False,
) -> cq.Assembly:
    from components import module_list

    p = load_params()
    name = "smartplug_core_only_shopee_mech_r2" if include_usb and include_rgb else "smartplug_core_only_minimal_print"
    assy = cq.Assembly(name=name)
    assy.add(build_bottom(include_usb), name="body_bottom", color=cq.Color(0.25, 0.55, 0.45, 1.0))
    assy.add(build_top(include_rgb), name="body_top", color=cq.Color(0.35, 0.65, 0.55, 1.0))
    assy.add(build_gasket().translate((0, 0, p["bottom_height_mm"] - p["gasket_groove_depth_mm"])), name="gasket", color=cq.Color(0.75, 0.75, 0.75, 1.0))
    if include_usb:
        assy.add(build_usb_cover(), name="usb_cover", color=cq.Color(0.4, 0.4, 0.4, 1.0))
    assy.add(build_devkit_key(), name="devkit_key", color=cq.Color(0.2, 0.2, 0.2, 1.0))
    assy.add(build_button_plunger().translate((p["button_center_xy"][0], p["button_center_xy"][1], p["button_plunger_bottom_z_mm"])), name="button_plunger", color=cq.Color(0.2, 0.2, 0.2, 1.0))
    if include_rgb:
        assy.add(build_rgb_light_pipe().translate((p["rgb_led_xy"][0], p["rgb_led_xy"][1], p["rgb_light_pipe_bottom_z_mm"])), name="rgb_light_pipe", color=cq.Color(0.8, 0.9, 1.0, 0.6))
    if include_shelf:
        from relay_shelf import build_shelf

        assy.add(build_shelf(), name="relay_shelf", color=cq.Color(0.45, 0.45, 0.45, 1.0))
    assy.add(cq.Workplane("XY").box(100, 70, 1.6).translate((-55, 0, 8.8)), name="carrier_pcb", color=cq.Color(0.1, 0.5, 0.2, 0.9))
    skip = {"carrier", "esp32", "devkit_key", "button", "rgb_light_pipe"}
    if not include_brackets:
        skip |= {"pzem_bracket", "psu_bracket"}
    if include_shelf:
        skip.add("relay_shelf")
    for module in module_list():
        if module.name in skip:
            continue
        box = cq.Workplane("XY").box(module.size_mm[0], module.size_mm[1], module.size_mm[2]).translate(module.center_mm)
        color = cq.Color(0.85, 0.2, 0.15, 0.55) if module.domain == "MAINS" else cq.Color(0.15, 0.45, 0.85, 0.45)
        assy.add(box, name=module.name, color=color)
    return assy


def export_minimal() -> None:
    """Export the 5-print minimal variant.

    Printed: body_bottom_minimal, body_top_minimal, relay_shelf,
    button_plunger, devkit_key.
    Not printed: gasket (cut from 1 mm sheet), PZEM/PSU brackets (direct
    mount with 2 mm insulating spacers), USB cover (opening removed), RGB
    light pipe (port removed), M3 carrier spacers (use 1 mm washers).
    """
    from relay_shelf import build_shelf

    for name, part in {
        "body_bottom_minimal": build_bottom(include_usb=False),
        "body_top_minimal": build_top(include_rgb=False),
        "relay_shelf": build_shelf(),
        "devkit_key": build_devkit_key(),
        "button_plunger": build_button_plunger(),
        "socket_test_coupon": build_socket_coupon(),
    }.items():
        cq.exporters.export(part, str(EXPORT / f"{name}.step"), exportType="STEP")
        cq.exporters.export(part, str(EXPORT / f"{name}.stl"), exportType="STL", tolerance=0.05)
    build_assembly(include_usb=False, include_rgb=False, include_brackets=False, include_shelf=True).save(
        str(EXPORT / "assembly_minimal.step")
    )
    print("Exported minimal print set: body_bottom_minimal, body_top_minimal, relay_shelf, button_plunger, devkit_key")


def export_all() -> None:
    for name, part in {
        "body_bottom_recommended": build_bottom(),
        "body_top_recommended": build_top(),
        "gasket": build_gasket(),
        "usb_cover": build_usb_cover(),
        "devkit_key": build_devkit_key(),
        "button_plunger": build_button_plunger(),
        "rgb_light_pipe": build_rgb_light_pipe(),
        "m3_spacer": _rounded_ring((7.0, 7.0), (3.2, 3.2), 1.0, 0.0, 3.4, 1.5),
    }.items():
        cq.exporters.export(part, str(EXPORT / f"{name}.step"), exportType="STEP")
        cq.exporters.export(part, str(EXPORT / f"{name}.stl"), exportType="STL", tolerance=0.05)
    build_assembly().save(str(EXPORT / "assembly_recommended.step"))
    print("Exported MECH_R2 enclosure, lid, gasket, covers, key, plunger, light pipe, spacer, assembly STEP")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preset", choices=["recommended", "both"], default="recommended")
    parser.add_argument("--variant", choices=["full", "minimal"], default="full")
    args = parser.parse_args()
    if args.variant == "minimal":
        export_minimal()
    else:
        export_all()


if __name__ == "__main__":
    main()
