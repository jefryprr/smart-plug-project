#!/usr/bin/env python3
"""Verify a KiCad Gerber/drill fabrication set against the source boards.

This is a *geometry and file-set* verification, not a fabrication release.
It checks the exported files, not whether the design is safe or approved.

Run with KiCad's Python (pcbnew is required):

    tools/kicad/bin/python.exe scripts/verify_fabset.py \
        --fabset hardware/manufacturing/provisional/fabset_REV_D_2026-11-27 \
        --carrier-board hardware/kicad/smartplug.kicad_pcb \
        --psu-board hardware/kicad/psu_rev_d.kicad_pcb \
        --carrier-drc reports/.../carrier_drc.json \
        --psu-drc reports/.../psu_drc.json \
        --out reports/.../verification.json

PyGerber and Pillow are used for mask/silkscreen raster checks. If they are
not importable, the script adds .venv/Lib/site-packages from the repo root.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VENV_SITE = REPO_ROOT / ".venv" / "Lib" / "site-packages"
if VENV_SITE.exists() and str(VENV_SITE) not in sys.path:
    sys.path.append(str(VENV_SITE))

try:
    import pcbnew
except ImportError as exc:
    raise SystemExit(
        "pcbnew is not importable. Run this with KiCad's Python, e.g. "
        "tools/kicad/bin/python.exe scripts/verify_fabset.py"
    ) from exc

try:
    from PIL import Image
    from pygerber.common.rgba import RGBA
    from pygerber.gerberx3.api.v2 import (
        ColorScheme,
        GerberFile,
        ImageFormatEnum,
        PixelFormatEnum,
    )
except ImportError as exc:
    raise SystemExit(
        "PyGerber/Pillow are not importable. Install them in .venv or run "
        "with a Python that can see .venv/Lib/site-packages. "
        f"Original error: {exc}"
    ) from exc


EXPECTED_FUNCTIONS = {
    "copper,l1,top",
    "copper,l2,bot",
    "legend,top",
    "legend,bot",
    "soldermask,top",
    "soldermask,bot",
    "profile",
}

GERBER_SUFFIXES = {".gtl", ".gbl", ".gts", ".gbs", ".gto", ".gbo", ".gm1"}


@dataclass
class Check:
    name: str
    status: str
    detail: str
    data: dict = field(default_factory=dict)


class Report:
    def __init__(self, title: str) -> None:
        self.title = title
        self.checks: list[Check] = []

    def add(self, name: str, status: str, detail: str, **data) -> None:
        self.checks.append(Check(name, status, detail, data))

    def pass_(self, name: str, detail: str, **data) -> None:
        self.add(name, "PASS", detail, **data)

    def warn(self, name: str, detail: str, **data) -> None:
        self.add(name, "WARN", detail, **data)

    def fail(self, name: str, detail: str, **data) -> None:
        self.add(name, "FAIL", detail, **data)

    def info(self, name: str, detail: str, **data) -> None:
        self.add(name, "INFO", detail, **data)

    @property
    def status(self) -> str:
        if any(c.status == "FAIL" for c in self.checks):
            return "FAIL"
        if any(c.status == "WARN" for c in self.checks):
            return "WARN"
        return "PASS"

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "status": self.status,
            "checks": [c.__dict__ for c in self.checks],
        }

    def print(self) -> None:
        print(f"\n=== {self.title} ===")
        for c in self.checks:
            print(f"[{c.status:4s}] {c.name}: {c.detail}")
        print(f"OVERALL: {self.status}")


@dataclass
class BoardCfg:
    key: str
    board: Path
    prefix: str
    expected_w: float
    expected_h: float
    fabset: Path
    drc: Path | None
    notch: tuple[float, float, float, float] | None = None
    expected_copper_oz: int = 1


def mm(value: int | float) -> float:
    return float(value) / 1_000_000.0


def load_board(path: Path):
    board = pcbnew.LoadBoard(str(path))
    if board is None:
        raise SystemExit(f"Could not load board: {path}")
    return board


def parse_drill(path: Path) -> dict:
    tools: dict[int, float] = {}
    current: int | None = None
    hits: list[tuple[float, float, float]] = []
    file_function = ""
    for raw in path.read_text(errors="replace").splitlines():
        line = raw.strip()
        if "TF.FileFunction" in line:
            m = re.search(r"TF\.FileFunction,([^*]+)", line)
            if m:
                file_function = m.group(1).strip()
        m = re.match(r"^T(\d+)C([\d.]+)$", line)
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            continue
        m = re.match(r"^T(\d+)$", line)
        if m:
            current = int(m.group(1))
            continue
        m = re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)$", line)
        if m and current is not None:
            hits.append((float(m.group(1)), float(m.group(2)), tools.get(current, 0.0)))
    return {"tools": tools, "hits": hits, "file_function": file_function}


def parse_edge_segments(path: Path) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    text = path.read_text(errors="replace")
    segments = []
    last = None
    for line in text.splitlines():
        m = re.search(r"X(-?\d+)Y(-?\d+)D0?([12])\*", line)
        if not m:
            continue
        x = int(m.group(1)) / 1e6
        y = int(m.group(2)) / 1e6
        op = m.group(3)
        if op == "2":
            last = (x, y)
        elif op == "1" and last is not None:
            segments.append((last, (x, y)))
            last = (x, y)
    return segments


def _scheme(rgb: tuple[int, int, int] = (255, 255, 255), alpha: int = 255) -> ColorScheme:
    solid = RGBA(r=rgb[0], g=rgb[1], b=rgb[2], a=alpha)
    clear = RGBA(r=0, g=0, b=0, a=0)
    return ColorScheme(
        background_color=clear,
        clear_color=clear,
        solid_color=solid,
        clear_region_color=clear,
        solid_region_color=solid,
        debug_1_color=solid,
        debug_2_color=solid,
    )


def render_to_bbox(
    path: Path,
    min_x: float,
    min_y: float,
    max_x: float,
    max_y: float,
    dpmm: int = 20,
) -> tuple[Image.Image, object]:
    """Render a Gerber file into a common board-coordinate canvas.

    Board coordinates are KiCad's y-down mm; Gerber y is negated.
    """
    parsed = GerberFile.from_file(path).parse()
    info = parsed.get_info()
    buffer = BytesIO()
    parsed.render_raster(
        buffer,
        color_scheme=_scheme(),
        dpmm=dpmm,
        image_format=ImageFormatEnum.PNG,
        pixel_format=PixelFormatEnum.RGBA,
    )
    buffer.seek(0)
    image = Image.open(buffer).convert("RGBA")
    width = int((max_x - min_x) * dpmm) + 2
    height = int((max_y - min_y) * dpmm) + 2
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    offset_x = int((float(info.min_x_mm) - min_x) * dpmm)
    offset_y = int((-min_y - float(info.max_y_mm)) * dpmm)
    canvas.alpha_composite(image, (offset_x, offset_y))
    return canvas, info


def sample_alpha(image: Image.Image, x: float, y: float, min_x: float, min_y: float, dpmm: int) -> int:
    px = int((x - min_x) * dpmm)
    py = int((y - min_y) * dpmm)
    if px < 0 or py < 0 or px >= image.width or py >= image.height:
        return -1
    return image.getpixel((px, py))[3]


def iter_pixels(image: Image.Image):
    if hasattr(image, "get_flattened_data"):
        return image.get_flattened_data()
    return image.getdata()


def gerber_points(path: Path) -> list[tuple[float, float]]:
    text = path.read_text(errors="replace")
    return [
        (int(m.group(1)) / 1e6, int(m.group(2)) / 1e6)
        for m in re.finditer(r"X(-?\d+)Y(-?\d+)D0?[123]\*", text)
    ]


def normalize_function(value: str) -> str:
    value = value.strip().lower()
    if value.startswith("profile"):
        return "profile"
    return value


def check_drc(report: Report, cfg: BoardCfg) -> None:
    if not cfg.drc or not cfg.drc.exists():
        report.warn("drc", f"DRC report not supplied for {cfg.key}")
        return
    data = json.loads(cfg.drc.read_text())
    violations = data.get("violations", [])
    unconnected = data.get("unconnected_items", [])
    if violations or unconnected:
        report.fail(
            "drc",
            f"{cfg.key}: {len(violations)} violations, {len(unconnected)} unconnected",
            violations=violations[:5],
        )
    else:
        ignored = [x.get("key", "?") for x in data.get("ignored_checks", [])]
        report.pass_(
            "drc",
            f"{cfg.key}: 0 violations, 0 unconnected; ignored checks={ignored}",
        )


def check_board(report: Report, cfg: BoardCfg, board) -> tuple[float, float, float, float]:
    bbox = board.GetBoardEdgesBoundingBox()
    min_x, min_y = mm(bbox.GetX()), mm(bbox.GetY())
    max_x = min_x + mm(bbox.GetWidth())
    max_y = min_y + mm(bbox.GetHeight())
    width, height = max_x - min_x, max_y - min_y
    thickness = mm(board.GetDesignSettings().GetBoardThickness())
    copper_layers = board.GetCopperLayerCount()
    pads = sum(len(fp.Pads()) for fp in board.GetFootprints())
    vias = [t for t in board.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]

    if abs(width - cfg.expected_w) > 0.2 or abs(height - cfg.expected_h) > 0.2:
        report.fail(
            "board_size",
            f"{cfg.key}: {width:.2f}x{height:.2f} mm, expected {cfg.expected_w}x{cfg.expected_h}",
        )
    else:
        report.pass_("board_size", f"{cfg.key}: {width:.2f}x{height:.2f} mm (including 0.1 mm outline stroke)")

    if thickness != 1.6:
        report.fail("board_thickness", f"{cfg.key}: {thickness} mm, expected 1.6 mm")
    else:
        report.pass_("board_thickness", f"{cfg.key}: 1.6 mm")

    if copper_layers != 2:
        report.fail("copper_layers", f"{cfg.key}: {copper_layers}, expected 2")
    else:
        report.pass_("copper_layers", f"{cfg.key}: 2 copper layers")

    blind = sum(1 for v in vias if v.GetViaType() != pcbnew.VIATYPE_THROUGH)
    if blind:
        report.fail("via_types", f"{cfg.key}: {blind} non-through vias")
    else:
        report.pass_("via_types", f"{cfg.key}: all {len(vias)} vias are through-hole")

    report.info(
        "board_stats",
        f"{cfg.key}: {len(board.GetFootprints())} footprints, {pads} pads, {len(vias)} vias",
        footprints=len(board.GetFootprints()),
        pads=pads,
        vias=len(vias),
    )
    return min_x, min_y, max_x, max_y


def check_job(report: Report, cfg: BoardCfg, bbox: tuple[float, float, float, float]) -> None:
    path = cfg.fabset / cfg.key / "Gerber" / f"{cfg.prefix}-job.gbrjob"
    if not path.exists():
        report.fail("job_file", f"{cfg.key}: missing {path.name}")
        return
    job = json.loads(path.read_text())
    specs = job.get("GeneralSpecs", {})
    size = specs.get("Size", {})
    width, height = float(size.get("X", 0)), float(size.get("Y", 0))
    board_w = bbox[2] - bbox[0]
    board_h = bbox[3] - bbox[1]
    if abs(width - board_w) > 0.2 or abs(height - board_h) > 0.2:
        report.fail(
            "job_size",
            f"{cfg.key}: job {width}x{height}, board {board_w:.1f}x{board_h:.1f}",
        )
    else:
        report.pass_("job_size", f"{cfg.key}: job size {width}x{height} mm matches board + stroke")

    if int(specs.get("LayerNumber", 0)) != 2:
        report.fail("job_layers", f"{cfg.key}: LayerNumber={specs.get('LayerNumber')}")
    else:
        report.pass_("job_layers", f"{cfg.key}: LayerNumber=2")

    if abs(float(specs.get("BoardThickness", 0)) - 1.6) > 0.001:
        report.fail("job_thickness", f"{cfg.key}: BoardThickness={specs.get('BoardThickness')}")
    else:
        report.pass_("job_thickness", f"{cfg.key}: BoardThickness=1.6")

    files = job.get("FilesAttributes", [])
    functions = {normalize_function(a.get("FileFunction", "")) for a in files}
    missing = EXPECTED_FUNCTIONS - functions
    extra = functions - EXPECTED_FUNCTIONS
    if missing:
        report.fail("job_functions", f"{cfg.key}: missing functions {sorted(missing)}")
    elif extra:
        report.warn("job_functions", f"{cfg.key}: unexpected functions {sorted(extra)}")
    else:
        report.pass_("job_functions", f"{cfg.key}: all 7 fabrication functions present")

    for attr in files:
        path = cfg.fabset / cfg.key / "Gerber" / attr["Path"]
        if not path.exists():
            report.fail("job_file_refs", f"{cfg.key}: referenced file missing: {attr['Path']}")
            return
    report.pass_("job_file_refs", f"{cfg.key}: every job-file reference exists")

    finish = specs.get("Finish")
    if finish in (None, "", "None"):
        report.warn("job_finish", f"{cfg.key}: job Finish={finish!r}; set finish in the PO")
    revision = specs.get("ProjectId", {}).get("Revision")
    if revision in (None, "", "rev?"):
        report.warn("job_revision", f"{cfg.key}: job Revision={revision!r}; set revision in the PO")
    copper = [
        item.get("Thickness")
        for item in job.get("MaterialStackup", [])
        if item.get("Type") == "Copper"
    ]
    if cfg.expected_copper_oz == 2 and copper and all(abs(float(x) - 0.035) < 0.001 for x in copper):
        report.warn(
            "job_copper_weight",
            f"{cfg.key}: job stackup says 1 oz; PO must state 2 oz target",
        )


def check_gerber_files(
    report: Report, cfg: BoardCfg, bbox: tuple[float, float, float, float]
) -> None:
    gdir = cfg.fabset / cfg.key / "Gerber"
    files = sorted(p for p in gdir.iterdir() if p.suffix.lower() in GERBER_SUFFIXES)
    if not files:
        report.fail("gerber_files", f"{cfg.key}: no Gerber files in {gdir}")
        return

    functions = set()
    for path in files:
        text = path.read_text(errors="replace")
        m = re.search(r"%TF\.FileFunction,([^*]+)\*%", text)
        function = m.group(1).strip() if m else ""
        functions.add(normalize_function(function))
        if not m:
            report.fail("gerber_header", f"{cfg.key}/{path.name}: missing TF.FileFunction")
            continue
        if "%MOMM*%" not in text:
            report.fail("gerber_units", f"{cfg.key}/{path.name}: not metric (MOMM)")
        if not re.search(r"%FSLAX46Y46\*%", text):
            report.fail("gerber_format", f"{cfg.key}/{path.name}: unexpected coordinate format")
        if not text.rstrip().endswith("M02*"):
            report.fail("gerber_end", f"{cfg.key}/{path.name}: missing M02 end-of-file")
        if path.stat().st_size < 100:
            report.fail("gerber_size", f"{cfg.key}/{path.name}: suspiciously small")

    missing = EXPECTED_FUNCTIONS - functions
    if missing:
        report.fail("gerber_functions", f"{cfg.key}: missing layers {sorted(missing)}")
    else:
        report.pass_("gerber_functions", f"{cfg.key}: 7 expected layers present")

    # Empty legend (e.g. carrier B.Silkscreen) is allowed but called out.
    for path in files:
        info = GerberFile.from_file(path).parse().get_info()
        if float(info.width_mm) == 0 and float(info.height_mm) == 0:
            report.info("empty_layer", f"{cfg.key}/{path.name}: empty layer (no drawn content)")


def check_edge(report: Report, cfg: BoardCfg, bbox: tuple[float, float, float, float]) -> None:
    path = next((cfg.fabset / cfg.key / "Gerber").glob("*Edge_Cuts*"), None)
    if not path:
        report.fail("edge_cuts", f"{cfg.key}: Edge_Cuts file missing")
        return
    segments = parse_edge_segments(path)
    if not segments:
        report.fail("edge_cuts", f"{cfg.key}: no Edge_Cuts segments")
        return
    degree: dict[tuple[float, float], int] = defaultdict(int)
    adjacency: dict[tuple[float, float], set] = defaultdict(set)
    for a, b in segments:
        degree[a] += 1
        degree[b] += 1
        adjacency[a].add(b)
        adjacency[b].add(a)
    bad = {k: v for k, v in degree.items() if v != 2}
    if bad:
        report.fail("edge_closure", f"{cfg.key}: non-degree-2 vertices {bad}")
    else:
        seen = set()
        components = 0
        for vertex in adjacency:
            if vertex in seen:
                continue
            components += 1
            stack = [vertex]
            seen.add(vertex)
            while stack:
                node = stack.pop()
                for nxt in adjacency[node]:
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
        if components != 1:
            report.fail("edge_closure", f"{cfg.key}: {components} disconnected outline components")
        else:
            report.pass_("edge_closure", f"{cfg.key}: closed outline, one component, {len(segments)} segments")

    info = GerberFile.from_file(path).parse().get_info()
    width = float(info.max_x_mm) - float(info.min_x_mm)
    height = float(info.max_y_mm) - float(info.min_y_mm)
    board_w = bbox[2] - bbox[0]
    board_h = bbox[3] - bbox[1]
    if abs(width - board_w) > 0.02 or abs(height - board_h) > 0.02:
        report.fail(
            "edge_extents",
            f"{cfg.key}: Edge_Cuts {width:.2f}x{height:.2f}, board {board_w:.2f}x{board_h:.2f}",
        )
    else:
        report.pass_("edge_extents", f"{cfg.key}: Edge_Cuts extents match board bbox")


def check_extents(report: Report, cfg: BoardCfg, bbox: tuple[float, float, float, float]) -> None:
    min_x, min_y, max_x, max_y = bbox
    tolerance = 0.11
    gdir = cfg.fabset / cfg.key / "Gerber"
    for path in sorted(p for p in gdir.iterdir() if p.suffix.lower() in GERBER_SUFFIXES):
        info = GerberFile.from_file(path).parse().get_info()
        if float(info.width_mm) == 0 and float(info.height_mm) == 0:
            continue
        layer_min_x, layer_max_x = float(info.min_x_mm), float(info.max_x_mm)
        layer_min_y, layer_max_y = float(info.min_y_mm), float(info.max_y_mm)
        name = path.name.lower()
        is_silk = "silkscreen" in name
        is_edge = "edge_cuts" in name
        if is_edge:
            continue
        outside = max(
            0.0,
            min_x - layer_min_x,
            layer_max_x - max_x,
            min_y - (-layer_max_y),
            (-layer_min_y) - max_y,
        )
        if outside > tolerance:
            if is_silk:
                report.warn(
                    "extent_silk",
                    f"{cfg.key}/{path.name}: {outside:.2f} mm outside board (fab CAM should clip)",
                )
            else:
                report.fail(
                    "extent_copper_mask",
                    f"{cfg.key}/{path.name}: {outside:.2f} mm outside board",
                )
    report.pass_("extent_copper_mask", f"{cfg.key}: copper and mask are inside the board outline")


def check_drill(report: Report, cfg: BoardCfg, board, bbox: tuple[float, float, float, float]) -> None:
    min_x, min_y, max_x, max_y = bbox
    expected_pth: list[tuple[float, float, float]] = []
    expected_npth: list[tuple[float, float, float]] = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            size = pad.GetDrillSize()
            if size.x == 0 and size.y == 0:
                continue
            pos = pad.GetPosition()
            diameter = mm(size.x)
            rec = (mm(pos.x), mm(pos.y), diameter)
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                expected_npth.append(rec)
            else:
                expected_pth.append(rec)
    for track in board.GetTracks():
        if isinstance(track, pcbnew.PCB_VIA):
            pos = track.GetPosition()
            expected_pth.append((mm(pos.x), mm(pos.y), mm(track.GetDrillValue())))

    for label, expected, filename in (
        ("PTH", expected_pth, f"{cfg.prefix}-PTH.drl"),
        ("NPTH", expected_npth, f"{cfg.prefix}-NPTH.drl"),
    ):
        path = cfg.fabset / cfg.key / "Drill" / filename
        if not path.exists():
            report.fail("drill_files", f"{cfg.key}: missing {filename}")
            continue
        data = parse_drill(path)
        hits = data["hits"]
        if not hits:
            report.fail("drill_hits", f"{cfg.key}/{filename}: no drill hits")
            continue
        expected_count = len(expected)
        if len(hits) != expected_count:
            report.fail(
                "drill_count",
                f"{cfg.key}/{label}: {len(hits)} hits, expected {expected_count}",
            )
        else:
            report.pass_("drill_count", f"{cfg.key}/{label}: {len(hits)} hits")

        maxima = []
        bad = []
        outside = []
        for x, y, diameter in hits:
            distance = min(
                (math.hypot(x - ex, (-y) - ey) for ex, ey, _ in expected),
                default=1e9,
            )
            maxima.append(distance)
            if distance > 0.01:
                bad.append((round(x, 3), round(y, 3), diameter, round(distance, 3)))
            if not (min_x - 0.01 <= x <= max_x + 0.01 and min_y - 0.01 <= (-y) <= max_y + 0.01):
                outside.append((round(x, 3), round(y, 3)))
        if bad:
            report.fail(
                "drill_alignment",
                f"{cfg.key}/{label}: {len(bad)} hits not on a pad/via",
                first=bad[:5],
            )
        elif outside:
            report.fail("drill_outside", f"{cfg.key}/{label}: {len(outside)} hits outside board", first=outside[:5])
        else:
            report.pass_(
                "drill_alignment",
                f"{cfg.key}/{label}: max nearest-target distance {max(maxima):.4f} mm",
            )

        tools = sorted({round(d, 3) for _, _, d in hits})
        if label == "NPTH" and tools != [3.2]:
            report.fail("npth_tools", f"{cfg.key}/NPTH: tools {tools}, expected [3.2]")
        else:
            report.pass_("drill_tools", f"{cfg.key}/{label}: tools {tools}")


def check_mask_and_silk(report: Report, cfg: BoardCfg, board, bbox: tuple[float, float, float, float]) -> None:
    min_x, min_y, max_x, max_y = bbox
    dpmm = 20
    gdir = cfg.fabset / cfg.key / "Gerber"
    masks: dict[str, Image.Image] = {}
    for side in ("F", "B"):
        path = next(gdir.glob(f"*{side}_Mask*"), None)
        if not path:
            report.fail("mask_files", f"{cfg.key}: {side}.Mask missing")
            continue
        masks[side], _ = render_to_bbox(path, min_x, min_y, max_x, max_y, dpmm)

    missing = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            pos = pad.GetPosition()
            x, y = mm(pos.x), mm(pos.y)
            for side, layer in (("F", pcbnew.F_Mask), ("B", pcbnew.B_Mask)):
                if pad.IsOnLayer(layer) and side in masks:
                    if sample_alpha(masks[side], x, y, min_x, min_y, dpmm) < 128:
                        missing.append((fp.GetReference(), pad.GetNumber(), side, round(x, 2), round(y, 2)))
    if missing:
        report.fail("mask_openings", f"{cfg.key}: {len(missing)} pads without mask opening", first=missing[:8])
    else:
        report.pass_("mask_openings", f"{cfg.key}: every pad has a mask opening on its copper side")

    pad_positions = [
        (mm(pad.GetPosition().x), mm(pad.GetPosition().y))
        for fp in board.GetFootprints()
        for pad in fp.Pads()
    ]
    exposed = []
    for track in board.GetTracks():
        if not isinstance(track, pcbnew.PCB_VIA):
            continue
        pos = track.GetPosition()
        x, y = mm(pos.x), mm(pos.y)
        sides = [side for side in ("F", "B") if side in masks and sample_alpha(masks[side], x, y, min_x, min_y, dpmm) >= 128]
        if not sides:
            continue
        nearest = min((math.hypot(x - px, y - py) for px, py in pad_positions), default=1e9)
        if nearest <= 0.05:
            kind = "via-in-pad"
        elif nearest <= 1.0:
            kind = "near-pad"
        else:
            kind = "standalone"
        exposed.append((sides, round(x, 2), round(y, 2), round(nearest, 3), kind))

    standalone = [e for e in exposed if e[4] == "standalone"]
    near = [e for e in exposed if e[4] == "near-pad"]
    in_pad = [e for e in exposed if e[4] == "via-in-pad"]
    if standalone:
        report.fail("via_tenting", f"{cfg.key}: {len(standalone)} standalone vias exposed by mask", first=standalone[:6])
    elif near:
        report.warn(
            "via_tenting",
            f"{cfg.key}: {len(near)} vias exposed by nearby pad mask openings; "
            f"{len(in_pad)} via-in-pad exposed. Confirm assembly intent.",
            near=near[:6],
        )
    elif in_pad:
        report.warn(
            "via_tenting",
            f"{cfg.key}: {len(in_pad)} via-in-pad exposed; vias are tented but not plugged/filled",
            in_pad=in_pad[:6],
        )
    else:
        report.pass_("via_tenting", f"{cfg.key}: no via is exposed by mask openings")

    for side in ("F", "B"):
        mask_path = next(gdir.glob(f"*{side}_Mask*"), None)
        silk_path = next(gdir.glob(f"*{side}_Silkscreen*"), None)
        if not mask_path or not silk_path:
            continue
        mask_img, mask_info = render_to_bbox(mask_path, min_x, min_y, max_x, max_y, dpmm)
        silk_img, silk_info = render_to_bbox(silk_path, min_x, min_y, max_x, max_y, dpmm)
        mask_px = sum(1 for value in iter_pixels(mask_img.getchannel("A")) if value > 128)
        silk_px = sum(1 for value in iter_pixels(silk_img.getchannel("A")) if value > 128)
        if silk_px == 0:
            report.info("silk_mask_overlap", f"{cfg.key}/{side}.Silkscreen: empty layer")
            continue
        overlap = 0
        for mask_value, silk_value in zip(
            iter_pixels(mask_img.getchannel("A")),
            iter_pixels(silk_img.getchannel("A")),
        ):
            if mask_value > 128 and silk_value > 128:
                overlap += 1
        ratio = overlap / silk_px
        if ratio > 0.005:
            report.warn(
                "silk_mask_overlap",
                f"{cfg.key}/{side}.Silkscreen: {overlap} px overlap ({ratio:.2%}) with mask openings",
            )
        else:
            report.pass_(
                "silk_mask_overlap",
                f"{cfg.key}/{side}.Silkscreen: {overlap} px overlap ({ratio:.3%})",
            )


def check_notch(report: Report, cfg: BoardCfg) -> None:
    if not cfg.notch:
        return
    x1, x2, y1, y2 = cfg.notch
    gdir = cfg.fabset / cfg.key / "Gerber"
    for path in sorted(p for p in gdir.iterdir() if p.suffix.lower() in GERBER_SUFFIXES):
        name = path.name.lower()
        if "edge_cuts" in name or "silkscreen" in name:
            continue
        inside = [
            (x, y)
            for x, y in gerber_points(path)
            if x1 + 0.05 < x < x2 - 0.05 and y1 - 0.05 < y < y2 + 0.05
        ]
        if inside:
            report.fail(
                "psu_notch",
                f"{cfg.key}/{path.name}: {len(inside)} points inside the routed notch",
                first=inside[:5],
            )
            return
    report.pass_("psu_notch", f"{cfg.key}: no copper or mask inside the routed notch")


def verify_board(cfg: BoardCfg) -> Report:
    report = Report(f"FABSET {cfg.key} ({cfg.board.name})")
    check_drc(report, cfg)
    board = load_board(cfg.board)
    bbox = check_board(report, cfg, board)
    check_job(report, cfg, bbox)
    check_gerber_files(report, cfg, bbox)
    check_edge(report, cfg, bbox)
    check_extents(report, cfg, bbox)
    check_drill(report, cfg, board, bbox)
    check_mask_and_silk(report, cfg, board, bbox)
    check_notch(report, cfg)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fabset", required=True, type=Path)
    parser.add_argument("--carrier-board", required=True, type=Path)
    parser.add_argument("--psu-board", type=Path)
    parser.add_argument("--carrier-drc", type=Path)
    parser.add_argument("--psu-drc", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    fabset = args.fabset.resolve()
    carrier = BoardCfg(
        key="carrier",
        board=args.carrier_board.resolve(),
        prefix="smartplug",
        expected_w=100.0,
        expected_h=70.0,
        fabset=fabset,
        drc=args.carrier_drc.resolve() if args.carrier_drc else None,
        expected_copper_oz=1,
    )
    boards = [carrier]
    if args.psu_board:
        boards.append(
            BoardCfg(
                key="psu",
                board=args.psu_board.resolve(),
                prefix="psu_rev_d",
                expected_w=50.0,
                expected_h=65.0,
                fabset=fabset,
                drc=args.psu_drc.resolve() if args.psu_drc else None,
                notch=(19.0, 21.0, 0.0, 45.0),
                expected_copper_oz=2,
            )
        )

    reports = [verify_board(cfg) for cfg in boards]
    for report in reports:
        report.print()

    overall = "FAIL" if any(r.status == "FAIL" for r in reports) else (
        "WARN" if any(r.status == "WARN" for r in reports) else "PASS"
    )
    payload = {
        "title": "SMART-PLUG-V2 fabset verification",
        "overall": overall,
        "boards": [r.to_dict() for r in reports],
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(payload, indent=2) + "\n")
        print(f"\nWrote {args.out}")
    print(f"\nOVERALL: {overall}")
    return 0 if overall != "FAIL" else 1


if __name__ == "__main__":
    raise SystemExit(main())
