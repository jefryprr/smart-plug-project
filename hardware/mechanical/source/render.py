"""Render actual STL exports and generate fit/drawing artifacts."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from components import fit_report, module_list

ROOT = Path(__file__).resolve().parents[3]
EXPORT = ROOT / "hardware" / "mechanical" / "export"
RENDER = ROOT / "hardware" / "mechanical" / "render"
DRAWINGS = ROOT / "hardware" / "mechanical" / "drawings"
RENDER.mkdir(parents=True, exist_ok=True)
DRAWINGS.mkdir(parents=True, exist_ok=True)

COLOR_TOP = "#7fb8a8"
COLOR_BOTTOM = "#4d8f7d"


def load_mesh(name: str) -> trimesh.Trimesh:
    mesh = trimesh.load(EXPORT / name, force="mesh")
    if isinstance(mesh, trimesh.Scene):
        mesh = mesh.to_mesh()
    return mesh


def add_mesh(ax, mesh: trimesh.Trimesh, color: str, alpha: float = 1.0, offset=(0, 0, 0)) -> None:
    vertices = np.array(mesh.vertices) + np.array(offset)
    faces = np.array(mesh.faces)
    collection = Poly3DCollection(vertices[faces], alpha=alpha, facecolor=color, edgecolor="none")
    ax.add_collection3d(collection)


def set_view(ax, meshes: list[trimesh.Trimesh], elev: float, azim: float) -> None:
    all_vertices = np.vstack([np.array(mesh.vertices) for mesh in meshes])
    minimum = all_vertices.min(axis=0)
    maximum = all_vertices.max(axis=0)
    center = (minimum + maximum) / 2
    span = (maximum - minimum).max() / 2
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(min(0, center[2] - span), center[2] + span)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()


def render_view(name: str, elev: float, azim: float, exploded: bool = False, cutaway: bool = False, preset: str = "recommended") -> None:
    top = load_mesh(f"body_top_{preset}.stl")
    bottom = load_mesh(f"body_bottom_{preset}.stl")
    fig = plt.figure(figsize=(12, 9), dpi=120)
    ax = fig.add_subplot(111, projection="3d")
    top_offset = (0, 0, 35) if exploded else (0, 0, 0)
    top_alpha = 0.28 if cutaway else 1.0
    add_mesh(ax, bottom, COLOR_BOTTOM, 0.95)
    add_mesh(ax, top, COLOR_TOP, top_alpha, top_offset)
    set_view(ax, [bottom, top], elev, azim)
    ax.set_title(
        f"Smart Plug enclosure - {name}\nREV_D_CORE_ONLY / MECH_R2 · {preset} · APPROXIMATE DIMENSIONS · NOT FOR MAINS",
        fontsize=11,
    )
    fig.tight_layout()
    fig.savefig(RENDER / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


def dimensions_svg() -> None:
    fig, ax = plt.subplots(figsize=(10, 7), dpi=120)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), 220, 120, fill=False, linewidth=1.5))
    ax.annotate("", xy=(220, -8), xytext=(0, -8), arrowprops=dict(arrowstyle="<->", linewidth=1))
    ax.text(110, -14, "220 mm (Q06=C confirmed 2026-11-15)", ha="center", fontsize=10)
    ax.annotate("", xy=(228, 120), xytext=(228, 0), arrowprops=dict(arrowstyle="<->", linewidth=1))
    ax.text(234, 60, "120 mm (recommended)", va="center", rotation=90, fontsize=10)
    ax.text(5, 125, "Height 70 mm · wall 2.5 mm · corner R3 · 150x100 and 180x120 fail clearance review", fontsize=9)
    ax.set_xlim(-20, 255)
    ax.set_ylim(-25, 140)
    ax.axis("off")
    ax.set_title("Enclosure external dimensions - REV_D_CORE_ONLY", fontsize=12)
    fig.tight_layout()
    fig.savefig(DRAWINGS / "dimensions.svg", format="svg")
    fig.savefig(DRAWINGS / "dimensions.png", dpi=150)
    plt.close(fig)


def mounting_plan_svg() -> None:
    fig, ax = plt.subplots(figsize=(10, 7), dpi=120)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((-110, -60), 220, 120, fill=False, linewidth=1.5))
    ax.add_patch(Rectangle((-105, -35), 100, 70, fill=False, linewidth=1, linestyle="--", color="#0f6b5c"))
    ax.text(-104, 37, "Carrier PCB 100x70", fontsize=8, color="#0f6b5c")
    ax.add_patch(Rectangle((1.5, -40), 37, 80, fill=False, linewidth=1, linestyle="--", color="#b42318"))
    ax.text(2, 42, "PZEM V4 74x31 + bracket 37x80", fontsize=8, color="#b42318")
    ax.add_patch(Rectangle((50, -28.5), 50, 41, fill=False, linewidth=1, linestyle="--", color="#b42318"))
    ax.text(51, 14, "2CH relay 50x41 at y=-10", fontsize=8, color="#b42318")
    ax.add_patch(Rectangle((54, -45), 38, 23, fill=False, linewidth=1, linestyle="--", color="#b42318"))
    ax.text(55, -48, "HLK-5M05 38x23", fontsize=8, color="#b42318")
    ax.add_patch(Circle((87.5, 34.5), 22.7, fill=False, linewidth=1, linestyle="--", color="#b42318"))
    ax.add_patch(Rectangle((62.5, 9.6), 50, 50, fill=False, linewidth=0.8, linestyle=":", color="#b42318"))
    ax.text(60, 61, "DV round can 45.4; flange 50x50; cutout 46.0", fontsize=8, color="#b42318")
    ax.add_patch(Rectangle((65, -55), 20, 10, fill=False, linewidth=1, linestyle="--", color="#b42318"))
    ax.text(66, -58, "Fuse/MOV", fontsize=8, color="#b42318")
    ax.add_patch(Rectangle((85, -56), 20, 12, fill=False, linewidth=1, linestyle="--", color="#b42318"))
    ax.text(86, -59, "Terminals", fontsize=8, color="#b42318")
    ax.add_patch(Rectangle((5, 27), 30, 30, fill=False, linewidth=1, linestyle="--", color="#b42318"))
    ax.text(6, 59, "CT clamp", fontsize=8, color="#b42318")
    ax.add_patch(Rectangle((40, 45), 10, 10, fill=False, linewidth=1, linestyle="--", color="#b42318"))
    ax.text(41, 42, "PE M4", fontsize=8, color="#b42318")
    ax.axvline(-4, color="#b42318", linewidth=2)
    ax.text(-3, 53, "Isolation barrier", color="#b42318", fontsize=8)
    ax.add_patch(Rectangle((-106, 21), 28, 14, fill=False, linewidth=1, color="#175cd3"))
    ax.add_patch(Circle((-62, 28), 6, fill=False, linewidth=1, color="#175cd3"))
    
    ax.text(-108, 18, "BTN on top lid; onboard RGB left-wall 5 mm window", fontsize=8, color="#175cd3")
    ax.text(-108, -57, "SELV zone", fontsize=10, color="#0f6b5c")
    ax.text(-27, -57, "MAINS zone", fontsize=10, color="#b42318")
    ax.set_xlim(-120, 120)
    ax.set_ylim(-68, 75)
    ax.axis("off")
    ax.set_title("Mounting plan - top view - NOT A CLEARANCE DRAWING", fontsize=11)
    fig.tight_layout()
    fig.savefig(DRAWINGS / "mounting_plan.svg", format="svg")
    fig.savefig(DRAWINGS / "mounting_plan.png", dpi=150)
    plt.close(fig)


def service_access_svg() -> None:
    fig, ax = plt.subplots(figsize=(10, 5), dpi=120)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((-110, 60), 220, 10, fill=False, linewidth=1.5))
    ax.text(-108, 72, "Lid top view (z=70)", fontsize=9)
    ax.add_patch(Circle((-62, 28), 6, fill=False, linewidth=1, color="#175cd3"))
    ax.text(-74, 32, "Button 12 + plunger", fontsize=8, color="#175cd3")
    ax.add_patch(Circle((-61.4, -19.2), 3, fill=False, linewidth=1, color="#175cd3"))
    ax.text(-55, -25, "RGB lid light pipe 6", fontsize=8, color="#175cd3")
    ax.add_patch(Rectangle((-54, -67), 24, 14, fill=False, linewidth=1.2, color="#9a5b00"))
    ax.text(-53, -63, "USB service cover 24x14", fontsize=8, color="#9a5b00")
    ax.text(-108, -5, "Right wall: socket round can 45.4 at y=34.5, z=35; flange 50x50, fixing 38x38, cutout 46.0", fontsize=8, color="#b42318")
    ax.text(-108, -12, "Back wall: M16 gland at x=20, z=18; no vent hole (M12 deferred)", fontsize=8, color="#b42318")
    ax.text(-108, -19, "No USB while mains energized; remove cover only with mains OFF", fontsize=8, color="#9a5b00")
    ax.set_xlim(-120, 120)
    ax.set_ylim(-65, 78)
    ax.axis("off")
    ax.set_title("Service access - panel features - REVIEW REQUIRED", fontsize=11)
    fig.tight_layout()
    fig.savefig(DRAWINGS / "service_access.svg", format="svg")
    fig.savefig(DRAWINGS / "service_access.png", dpi=150)
    plt.close(fig)


def assembly_pdf() -> None:
    target = DRAWINGS / "assembly.pdf"
    temp = DRAWINGS / "assembly.tmp.pdf"
    if temp.exists():
        temp.unlink()
    with PdfPages(temp) as pdf:
        for name in ["isometric", "front", "back", "top", "bottom", "exploded", "cutaway"]:
            image = plt.imread(RENDER / f"{name}.png")
            fig, ax = plt.subplots(figsize=(11, 8.5))
            ax.imshow(image)
            ax.axis("off")
            ax.set_title(f"Assembly view: {name} — REV_D_CORE_ONLY — NOT FOR FABRICATION", fontsize=11)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)
        fig, ax = plt.subplots(figsize=(11, 8.5))
        ax.axis("off")
        ax.text(
            0.05, 0.95,
            "Smart Plug enclosure assembly\n"
            "REV_D_CORE_ONLY / MECH_R2\n\n"
            "This drawing is a mechanical concept generated from CadQuery source.\n"
            "Module dimensions are approximate; no physical fit validation exists.\n"
            "3D printed enclosure is prototype-only and not a certified electrical enclosure.\n"
            "Mains assembly and energization require a qualified engineer and lab.\n",
            va="top", fontsize=11, family="monospace"
        )
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)
    if target.exists():
        target.unlink()
    temp.replace(target)


def write_fit_reports() -> None:
    report = {"recommended": fit_report()}
    (ROOT / "hardware" / "mechanical" / "CLASH_REPORT.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = ["# Fit Analysis - REV_D_CORE_ONLY / MECH_R2", ""]
    lines.append("**Status:** coarse digital fit check only. Dimensions are approximate; no physical fit validation.")
    lines.append("")
    data = report["recommended"]
    lines.append("## Preset: recommended (220 x 120 x 70)")
    lines.append("")
    lines.append(f"- Status: **{data['status']}**")
    lines.append(f"- Modules checked: {data['module_count']}")
    lines.append(f"- Enclosure internal bounds (mm): {data['enclosure_internal_bounds_mm']}")
    if data["outside_enclosure"]:
        lines.append("- Outside enclosure:")
        for item in data["outside_enclosure"]:
            lines.append(f"  - {item['module']}: {item['bounds']}")
    if data["clashes"]:
        lines.append("- AABB clashes:")
        for item in data["clashes"]:
            lines.append(f"  - {item['a']} / {item['b']}")
    if data["barrier_crossings"]:
        lines.append("- Barrier crossings:")
        for item in data["barrier_crossings"]:
            lines.append(f"  - {item['module']}: {item['bounds']}")
    lines.append("")
    lines.append("## Limitations")
    for limitation in report["recommended"]["limitations"]:
        lines.append(f"- {limitation}")
    lines.append("")
    lines.append("## Interpretation")
    lines.append("- A `PASS` is not a safety or manufacturing release.")
    lines.append("- Only the confirmed 220 x 120 x 70 preset is generated; 150 x 100 and 180 x 120 are rejected.")
    lines.append("- Physical fit requires measured samples, tolerance stack, cable bend, and assembly trial.")
    lines.append("")
    lines.append("## MECH_R2 changes (2026-11-27)")
    lines.append("- Carrier outline (100 x 70 mm) and four mounting holes are unchanged; four 1.0 mm printed spacers are added under the M3x8 carrier screws so they do not bottom in the 5 mm inserts.")
    lines.append("- PSU board outline (50 x 65 mm), H1/H3/H4, HLK, BLX-A F1, TCO, MOV, and terminals are unchanged. The board is shifted left to origin (44,-55) so the rear-right lid boss at (100,-50) clears the PCB; PZEM is shifted to x=20. BLX-A body y=-13.75..8.25 vs socket can y=11.8 gives ~3.55 mm clearance. No PSU electrical change.")
    lines.append("- Relay shelf is now an L-bracket on the front wall: plate x=50..106, y=-49.5..11.0, z=34..37; tab x=64.5..94.5, y=-49.5..-47.5, z=34..50; two M3x8 at x=70/90, z=44. The rear-right lid boss at (100,-50) is relieved. The relay is cable-tie retained; module hole spacing is not required.")
    lines.append("- USB cover is 40x26x3 mm with a 23.6x13.6x5 mm lip; opening 24x14; two M3x8 into M3x5 inserts at x=-58/-26. The old 30x20 opening and vertical boss are removed.")
    lines.append("- Gasket is 3.0 mm wide (218x118 / 212x112) in a 3.2x0.6 mm groove on a 5 mm body land. Lid pressure ring remains 10 mm wide. Leak test is still required.")
    lines.append("- PE stud is a through-floor M4 metal path: 12 mm boss, 9x2.5 mm recessed head, ring terminal + star/flat washer + M4 nut inside. PE is never switched or fused.")
    lines.append("- DevKit key is a left-wall L-bracket on two M3x8 bosses; the arm at z=20..23 sits above the antenna end. The carrier inserts are no longer used for the key.")
    lines.append("- Button plunger is 56.9 mm long, running in a 16/6.4 mm lid guide boss; the purchased 15 mm cap is a spare.")
    lines.append("- Onboard RGB is visible through a 6 mm lid port at (-61.4,-19.2) with an 8.2x2 mm recess; the optional 5.8x47 mm light pipe reaches z=21 above the LED.")
    lines.append("- Socket is modeled as a 45.4 mm round can in a 46.0 mm printed cutout at y=34.5; the old 40x40 square body and left-wall RGB window are removed.")
    lines.append("- Open items: socket can diameter/depth, relay height, BLX-A cover swing, gasket leak, material/flame/thermal/IP, PE continuity, creepage, hipot. No safety claim.")

    (ROOT / "hardware" / "mechanical" / "FIT_ANALYSIS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_mechanical_bom() -> None:
    rows = [
        ("M-001", "Enclosure body + lid", "220x120x70, 60 mm body + 10 mm lid, ABS/PC FR target; MECH_R2", "1 set", "PROVISIONAL"),
        ("M-002", "M3x16 lid screws", "Stainless steel, pan head, 4 pcs", "4 pcs", "PROVISIONAL"),
        ("M-003", "M3 heat-set inserts", "M3x5 mm brass, OD 4.2 mm, 10 pcs (4 lid + 4 carrier + 2 USB cover)", "10 pcs", "PROVISIONAL"),
        ("M-004", "M3x8 module screws", "Stainless steel, button/pan head, 17 pcs (4 carrier + 3 PSU + 4 PZEM + 2 shelf + 2 USB + 2 key)", "17 pcs", "PROVISIONAL"),
        ("M-005", "M16 cable gland", "IP68, PA66, M16x1.5, 16.3 mm cutout, 5-10 mm cable", "1 pcs", "PROVISIONAL"),
        ("M-006", "DV DSMS-2P-16A Schuko socket", "Surface mounting, 16A/250V IP44, round can, flange 50x50, fixing 38x38, cutout 45.6 nominal / 46.0 printed", "1 pcs", "PROVISIONAL"),
        ("M-007", "Type F cord plug", "DV DIP-2P+E-16A, 16 A / 250 V, schuko, IP44", "1 pcs", "PROVISIONAL"),
        ("M-008", "PE stud/screw/lock washer", "Through-floor M4x12 truss preferred + M4 nut + star/flat washer + M4 ring terminal; 9x2.5 mm recessed head; M4x16 fallback only if stack >1.3 mm thicker", "1 set", "PROVISIONAL"),
        ("M-009", "Thermal pad / barrier", "Flame-retardant, placement TBD", "1 pcs", "PROVISIONAL"),
        ("M-010", "Safety/rating label", "Content TBD after rating chain", "1 pcs", "BLOCKED"),
        ("M-011", "PZEM mounting plate", "Printed/FR plate, 37x80x2 mm, 4xM3, holes 65x23", "1 pcs", "PROVISIONAL"),
        ("M-012", "Relay module mounting plate (optional)", "Not needed with the L-shelf; retained as optional", "0 pcs", "DEFERRED"),
        ("M-013", "PSU mounting plate", "Printed/FR plate, 50x65x2 mm, 3xM3 at board holes", "1 pcs", "PROVISIONAL"),
        ("M-014", "Lid gasket", "Silicone/EPDM 1.0 mm, 3.0 mm wide frame 218x118 / 212x112, in 3.2x0.6 mm groove; leak test required", "1 pcs", "PROVISIONAL"),
        ("M-015", "M12 ePTFE pressure vent", "DEFERRED; no through-hole in body; no blind knockout in final model", "0 pcs", "DEFERRED"),
        ("M-016", "USB service cover", "Printed, 40x26x3 mm plate + 23.6x13.6x5 mm lip, 2x M3x8", "1 pcs", "PROVISIONAL"),
        ("M-017", "DevKit reverse-insertion key", "Printed left-wall L-bracket, 2x M3x8 into wall bosses", "1 pcs", "PROVISIONAL"),
        ("M-018", "Cable ties / anchors", "PA66, 100 mm; 4 for relay shelf + spares", "8 pcs", "PROVISIONAL"),
        ("M-019", "Relay L-shelf", "Printed, 56x60.5x3 mm plate, front-wall tab 30x2x16 mm, 2x M3x8, 4 cable-tie slots", "1 pcs", "PROVISIONAL"),
        ("M-020", "Socket M4x16 screws", "Stainless, truss head, 4 pcs for DV flange 38x38", "4 pcs", "PROVISIONAL"),
        ("M-021", "M3 nylon standoff", "Optional/spare; direct insert mounting preferred", "0 pcs", "DEFERRED"),
        ("M-022", "Button plunger", "Printed, 14 mm cap + 11.8 mm stem + 6 mm shaft + 8 mm foot, 56.9 mm overall", "1 pcs", "PROVISIONAL"),
        ("M-023", "RGB light pipe", "Printed clear/translucent, 5.8 mm shaft x 47 mm + 8 mm flange, lid port at (-61.4,-19.2)", "1 pcs", "PROVISIONAL"),
        ("M-024", "M3 carrier spacer", "Printed, 7 mm OD x 3.2 mm ID x 1.0 mm; prevents M3x8 bottoming in the 5 mm insert", "4 pcs", "PROVISIONAL"),
    ]
    path = ROOT / "hardware" / "mechanical" / "MECHANICAL_BOM.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        import csv
        writer = csv.writer(handle)
        writer.writerow(["item_id", "description", "specification", "qty", "status"])
        writer.writerows(rows)


def main() -> None:
    for name, elev, azim in [
        ("isometric", 25, -45),
        ("front", 5, -90),
        ("back", 5, 90),
        ("top", 90, -90),
        ("bottom", -90, -90),
    ]:
        render_view(name, elev, azim)
    render_view("exploded", 25, -45, exploded=True)
    render_view("cutaway", 20, -55, cutaway=True)
    dimensions_svg()
    mounting_plan_svg()
    service_access_svg()
    assembly_pdf()
    write_fit_reports()
    write_mechanical_bom()
    print("Rendered views, drawings, fit report, and mechanical BOM.")


if __name__ == "__main__":
    main()
