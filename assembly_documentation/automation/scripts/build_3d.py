import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / ".venv" / "Lib" / "site-packages"))
sys.path.append(str(Path(__file__).resolve().parent))
import pcbnew
import drawing_lib as dl

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "assembly_documentation"
KICAD_CLI = ROOT / "tools" / "kicad" / "bin" / "kicad-cli.exe"
DATE = "2026-12-04"
BOARDS = {
    "CARRIER": {
        "title": "CARRIER SELV", "pcb": ROOT / "hardware/kicad/smartplug.kicad_pcb",
        "inv": DOC / "01_carrier_pcb/13_source_data/CARRIER_inventory.json",
        "base": DOC / "01_carrier_pcb", "rev": "REV_D_CORE_ONLY / FAB_RULES_2026-11-28",
    },
    "PSU": {
        "title": "PSU REV D", "pcb": ROOT / "hardware/kicad/psu_rev_d.kicad_pcb",
        "inv": DOC / "02_psu_pcb/13_source_data/PSU_inventory.json",
        "base": DOC / "02_psu_pcb", "rev": "REV_D_CORE_ONLY",
    },
}


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        print("CMD FAILED", " ".join(cmd), p.stdout[-500:], p.stderr[-500:], flush=True)
    return p


def isometric_point(x, y, z):
    # standard isometric projection, z up
    return ((x - y) * math.cos(math.radians(30)), (x + y) * math.sin(math.radians(30)) - z)


def draw_bare_iso(key, cfg, board):
    out = cfg["base"] / "09_3d_assembly" / f"{key}_3D_Bare_Isometric"
    polys = dl.board_polygons(board)
    pts = [(p[0], p[1]) for poly in polys for p in poly]
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    thick = 1.6
    def iso(x, y, z):
        return isometric_point(x - cx, y - cy, z)
    # fit projected bounds
    sample = [iso(x, y, z) for poly in polys for x, y in poly for z in (0, -thick)]
    minX, maxX = min(p[0] for p in sample), max(p[0] for p in sample)
    minY, maxY = min(p[1] for p in sample), max(p[1] for p in sample)
    area = (35, 55, 330, 190)
    scale = min((area[2] - 20) / (maxX - minX), (area[3] - 20) / (maxY - minY))
    ox = area[0] + (area[2] - (maxX - minX) * scale) / 2 - minX * scale
    oy = area[1] + (area[3] - (maxY - minY) * scale) / 2 - minY * scale
    def page(x, y, z):
        X, Y = iso(x, y, z)
        return (ox + X * scale, oy + Y * scale)
    for kind in ("pdf", "svg"):
        sheet = dl.sheet_for(out.with_suffix(f".{kind}"), dl.PAGE_A3, kind)
        dl.draw_border(sheet)
        sheet.text(15, 20, "SMART-PLUG-V2  |  " + cfg["title"] + "  |  BARE PCB 3D ISOMETRIC", size=3.4, bold=True)
        sheet.text(15, 26, "Geometric extrusion from Edge.Cuts (1.6 mm). Not a manufacturer STEP render; no component models.", size=2.0)
        # sides: draw each polygon edge as a quad
        for poly in polys:
            for i in range(len(poly)):
                x1, y1 = poly[i]
                x2, y2 = poly[(i + 1) % len(poly)]
                quad = [page(x1, y1, 0), page(x2, y2, 0), page(x2, y2, -thick), page(x1, y1, -thick)]
                sheet.polygon(quad, width=0.2, color="#444444", fill="#b0b0b0")
        # bottom
        for poly in polys:
            sheet.polygon([page(x, y, -thick) for x, y in poly], width=0.25, color="#333333", fill="#888888")
        # top
        for poly in polys:
            sheet.polygon([page(x, y, 0) for x, y in poly], width=0.3, color="#000000", fill="#e8e8e8")
        # board label
        sheet.text(15, 270, "BARE PCB ONLY. Component heights, sockets, and modules are not represented.", size=2.0, bold=True)
        sheet.text(15, 277, "For populated 3D, inspect the exported STEP/STL and the model-status report; do not infer component height from this drawing.", size=1.8)
        dl.draw_title_block(sheet, {"project": "SMART-PLUG-V2", "board": cfg["title"], "title": "BARE PCB 3D ISOMETRIC", "drawing_no": f"{key}-09-ISO", "pcb_rev": cfg["rev"], "doc_rev": "A", "date": DATE, "scale": f"{scale:.2f}:1", "sheet": "1 / 1", "size": "A3", "source_file": str(cfg["pcb"].relative_to(ROOT)).replace("\\", "/"), "source_sha": json.loads(cfg["inv"].read_text())["sha256"], "status": "GEOMETRIC EXTRUSION - NOT MANUFACTURER MODEL"}, 280, 260, 125, 27)
        sheet.save()
        if kind == "pdf":
            import pymupdf
            doc = pymupdf.open(sheet.path)
            doc[0].get_pixmap(dpi=170).save(out.with_suffix(".png"))
        print("wrote", sheet.path, flush=True)


def main():
    for key, cfg in BOARDS.items():
        out = cfg["base"] / "09_3d_assembly"
        out.mkdir(parents=True, exist_ok=True)
        inv = json.loads(cfg["inv"].read_text())
        board = pcbnew.LoadBoard(str(cfg["pcb"]))
        # exports
        run([str(KICAD_CLI), "pcb", "export", "step", "--board-only", "--force", "--output", str(out / f"{key}_3D_Bare.step"), str(cfg["pcb"])])
        run([str(KICAD_CLI), "pcb", "export", "step", "--force", "--output", str(out / f"{key}_3D_Populated.step"), str(cfg["pcb"])])
        run([str(KICAD_CLI), "pcb", "export", "stl", "--board-only", "--force", "--output", str(out / f"{key}_3D_Bare.stl"), str(cfg["pcb"])])
        run([str(KICAD_CLI), "pcb", "export", "stl", "--force", "--output", str(out / f"{key}_3D_Populated.stl"), str(cfg["pcb"])])
        draw_bare_iso(key, cfg, board)
        missing = [(fp["ref"], fp["footprint"]) for fp in inv["footprints"] if not fp.get("models")]
        status = [
            f"# 3D Model Status - {key}", "",
            f"Board: {cfg['pcb'].name}", f"Revision: {cfg['rev']}", "",
            "## Exports", "",
            f"- `{key}_3D_Bare.step` - board-only STEP.",
            f"- `{key}_3D_Populated.step` - populated STEP; validity depends on available 3D models.",
            f"- `{key}_3D_Bare.stl` - board-only STL.",
            f"- `{key}_3D_Populated.stl` - populated STL; available models only.",
            f"- `{key}_3D_Bare_Isometric.pdf/svg/png` - vector extrusion from Edge.Cuts (1.6 mm).",
            "",
            "## Model coverage", "",
            f"- Footprints with a 3D model reference: {sum(1 for fp in inv['footprints'] if fp.get('models'))}/{len(inv['footprints'])}",
            f"- Footprints without a 3D model reference: {len(missing)}",
            "",
        ]
        for ref, fp in missing:
            status.append(f"- `{ref}` ({fp}) - no 3D model reference")
        bare_size = (out / f"{key}_3D_Bare.step").stat().st_size if (out / f"{key}_3D_Bare.step").exists() else 0
        pop_size = (out / f"{key}_3D_Populated.step").stat().st_size if (out / f"{key}_3D_Populated.step").exists() else 0
        status += [
            "", "## Export observation", "",
            f"- Bare STEP size: {bare_size} bytes; populated STEP size: {pop_size} bytes.",
            "- The populated STEP/STL are effectively the same as the bare board: the portable KiCad 3D model library is not installed. No component models were loaded.",
            "- Therefore populated 3D is **NOT VERIFIED** and must not be used as mechanical proof.",
            "", "## Limit", "",
            "The isometric drawing is a geometric extrusion of the board outline, not a manufacturer STEP render.",
            "Populated 3D is not claimed complete. Inspect the STEP/STL and verify component models before mechanical use.",
            "No component height is inferred where a validated model is missing.",
        ]
        (out / "3D_MODEL_STATUS.md").write_text("\n".join(status) + "\n", encoding="utf-8")
        print("wrote", out / "3D_MODEL_STATUS.md", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
