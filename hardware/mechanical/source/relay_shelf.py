#!/usr/bin/env python3
"""Printable relay shelf for the CORE_ONLY_SHOPEE enclosure, MECH_R2.

An L-bracket screwed to the front wall, not a cantilever into right-wall bosses
at shelf level. The plate sits at z=34..37 above the PSU board; two M3x8 screws
enter the front-wall bosses from inside at z=44. The relay module is retained
with four cable ties through 3 x 8 mm slots; its screw-hole spacing is not
required. Prototype only; not a certified electrical enclosure.
"""
from __future__ import annotations

from pathlib import Path

import cadquery as cq
import yaml

ROOT = Path(__file__).resolve().parents[3]
PARAMS = ROOT / "hardware" / "mechanical" / "parameters.yaml"
EXPORT = ROOT / "hardware" / "mechanical" / "export"
EXPORT.mkdir(parents=True, exist_ok=True)


def build_shelf() -> cq.Workplane:
    p = yaml.safe_load(PARAMS.read_text(encoding="utf-8"))
    x0, x1 = p["relay_shelf_plate_x_mm"]
    y0, y1 = p["relay_shelf_plate_y_mm"]
    z0 = float(p["relay_shelf_z_mm"])
    t = float(p["relay_shelf_thickness_mm"])
    plate = cq.Workplane("XY").box(x1 - x0, y1 - y0, t).translate(((x0 + x1) / 2, (y0 + y1) / 2, z0 + t / 2))

    ty0, ty1 = p["relay_shelf_tab_y_mm"]
    tz0, tz1 = p["relay_shelf_tab_z_mm"]
    tx0, tx1 = p["relay_shelf_tab_x_mm"]
    tab = cq.Workplane("XY").box(tx1 - tx0, ty1 - ty0, tz1 - tz0).translate(
        ((tx0 + tx1) / 2, (ty0 + ty1) / 2, (tz0 + tz1) / 2)
    )
    shelf = plate.union(tab)

    # Two ribs behind the tab, clear of the relay module footprint (y >= -30.5).
    for rx in (tx0 + 2.0, tx1 - 6.0):
        rib = cq.Workplane("XY").box(4.0, 5.0, 10.0).translate((rx + 2.0, y0 + 2.5, z0 + 5.0))
        shelf = shelf.union(rib)

    # M3x8 clearance holes through the tab into the front-wall bosses.
    for sx in p["relay_shelf_screw_x"]:
        shelf = shelf.cut(
            cq.Solid.makeCylinder(1.6, 6.0, cq.Vector(sx, ty1 + 1.0, p["relay_shelf_screw_z"]), cq.Vector(0, -1, 0))
        )

    # Clearance for the rear-right lid screw boss at (100, -50).
    shelf = shelf.cut(
        cq.Solid.makeCylinder(5.25, t + 2.0, cq.Vector(100.0, -50.0, z0 - 1.0), cq.Vector(0, 0, 1))
    )

    # Cable-tie slots for the relay module.
    sw, sh = p["relay_shelf_slot_mm"]
    for sx, sy in p["relay_shelf_slot_xy"]:
        shelf = shelf.cut(cq.Workplane("XY").box(sw, sh, t + 2.0).translate((sx, sy, z0 + t / 2)))
    return shelf


def main() -> None:
    shelf = build_shelf()
    cq.exporters.export(shelf, str(EXPORT / "relay_shelf.step"), exportType="STEP")
    cq.exporters.export(shelf, str(EXPORT / "relay_shelf.stl"), exportType="STL", tolerance=0.05)
    print("wrote relay_shelf.step/.stl (56 x 60.5 L-bracket, front-wall mount)")


if __name__ == "__main__":
    main()
