"""Vector drawing engine for the Smart Plug mechanical package.

The engine consumes CadQuery SVG projections (model-space polylines) and draws
dimensioned A3 sheets with Matplotlib. It does not use HTML/CSS/browser print.
"""
from __future__ import annotations

import math
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch, Circle
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanical_data as md  # noqa: E402

import cadquery as cq  # noqa: E402
from cadquery import exporters  # noqa: E402

MM = 1.0
A3_W, A3_H = 420.0, 297.0
A4_W, A4_H = 297.0, 210.0

INK = "#111111"
HIDDEN = "#777777"
DIM = "#003b6f"
CENTER = "#8a1c1c"
ZONE_FILL = "#e8f1f7"
MAINS_FILL = "#fdeaea"
SELV_FILL = "#eaf4ea"


def _parse_svg_path(d):
    """Parse a CadQuery SVG path (M/L) into a list of polylines."""
    tokens = re.findall(r"([ML])\s*(-?\d+(?:\.\d+)?(?:e[-+]?\d+)?)\s*,\s*(-?\d+(?:\.\d+)?(?:e[-+]?\d+)?)", d)
    polys = []
    current = []
    for cmd, xs, ys in tokens:
        p = (float(xs), float(ys))
        if cmd == "M":
            if len(current) > 1:
                polys.append(current)
            current = [p]
        else:
            current.append(p)
    if len(current) > 1:
        polys.append(current)
    return polys


def _wire_points(wire, n=8):
    pts = []
    for e in wire.Edges():
        for i in range(n):
            p = e.positionAt(i / (n - 1))
            pts.append((p.x, p.y, p.z))
    return pts


def section_faces(shape, axis, value, tol=0.3):
    """Return (outer_polygons, inner_polygons) of faces on a cut plane.

    axis: 0=X, 1=Y. 2D output is (X,Z) for axis=1 and (Y,Z) for axis=0.
    Inner wires are returned separately so they can be filled white.
    """
    outer, inner = [], []
    for f in shape.faces():
        c = f.Center()
        if abs((c.x, c.y, c.z)[axis] - value) > tol:
            continue
        n = f.normalAt(c)
        if abs((n.x, n.y, n.z)[axis]) < 0.8:
            continue
        for w in [f.outerWire()] + list(f.innerWires()):
            pts3 = _wire_points(w)
            pts2 = [(p[0], p[2]) if axis == 1 else (p[1], p[2]) for p in pts3]
            # remove consecutive duplicates
            clean = []
            for p in pts2:
                if not clean or abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
                    clean.append(p)
            if len(clean) >= 3:
                (outer if w is f.outerWire() else inner).append(clean)
    return outer, inner


def parse_svg_lines(svg_path):
    """Return solid/hidden line segments and bbox from a CadQuery SVG export."""
    tree = ET.parse(svg_path)
    root = tree.getroot()
    solid, hidden = [], []

    def walk(node, stroke=None):
        tag = node.tag.split("}")[-1]
        if tag == "g":
            stroke = node.attrib.get("stroke", stroke)
        if tag == "path":
            d = node.attrib.get("d", "")
            st = node.attrib.get("stroke", stroke) or ""
            target = hidden if ("0.5" in st or "0.6" in st or "0.7" in st or "gray" in st.lower()) else solid
            for poly in _parse_svg_path(d):
                for a, b in zip(poly, poly[1:]):
                    target.append((a, b))
        for child in list(node):
            walk(child, stroke)

    walk(root)
    xs = [p[0] for seg in solid + hidden for p in seg]
    ys = [p[1] for seg in solid + hidden for p in seg]
    bbox = (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 1, 1)
    return {"solid": solid, "hidden": hidden, "bbox": bbox}


def project(shape, direction, size=(1600, 1000), hidden=False):
    tmp = Path(tempfile.gettempdir()) / "smartplug_projection.svg"
    exporters.export(shape, str(tmp), opt={
        "width": size[0], "height": size[1], "marginLeft": 20, "marginTop": 20,
        "showAxes": False, "projectionDir": direction, "strokeWidth": 0.25,
        "strokeColor": (0, 0, 0), "hiddenColor": (0.6, 0.6, 0.6),
        "showHidden": hidden,
    })
    return parse_svg_lines(tmp)


def component_box(comp, z_override=None, scale=1.0):
    """Box in CadQuery centred coordinates (same system as build_bottom())."""
    x, y, z = comp["center_cad_mm"]
    sx, sy, sz = comp["size_mm"]
    if z_override is not None:
        z = z_override
    return cq.Workplane("XY").box(sx * scale, sy * scale, sz * scale).translate((x, y, z))


def to_global(proj, offset=(110.0, 60.0), swap=False, flip_y=False):
    """Apply optional axis swap/flip and a 2D offset to a projected view.

    Top/bottom: 2D = (X,Y), offset (110,60), swap=False, flip_y=False.
    Front/rear: exporter returns (-Z,X); swap -> (X,-Z); flip_y -> (X,Z),
                offset (110,0).
    Left/right: exporter returns (-Z,Y); swap -> (Y,-Z); flip_y -> (Y,Z),
                offset (60,0).
    Isometric: keep projected coordinates, offset (0,0) or layout offset.
    """
    dx, dy = offset
    out = {"solid": [], "hidden": [], "bbox": None}
    for key in ("solid", "hidden"):
        for a, b in proj[key]:
            aa = (a[1], a[0]) if swap else a
            bb = (b[1], b[0]) if swap else b
            if flip_y:
                aa = (aa[0], -aa[1])
                bb = (bb[0], -bb[1])
            out[key].append(((aa[0] + dx, aa[1] + dy), (bb[0] + dx, bb[1] + dy)))
    x0, y0, x1, y1 = proj["bbox"]
    if swap:
        x0, y0, x1, y1 = y0, x0, y1, x1
    if flip_y:
        y0, y1 = -y1, -y0
    out["bbox"] = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
    return out


def functional_scene(include_lid=False):
    """A compound of the enclosure body, PCB and functional module envelopes."""
    sys.path.insert(0, str(md.SOURCE))
    from enclosure import build_bottom, build_top
    body = build_bottom()
    shapes = [body.val()]
    if include_lid:
        shapes.append(build_top().val())
    for c in md.COMPONENTS:
        if c["id"] in {"ENC-BOT", "ENC-LID", "GSK-01", "SPACER-M3"}:
            continue
        if c["id"] in {"PZEM-BRK", "PSU-BRK", "USB-COVER", "KEY-01", "RLY-SHELF"}:
            # structural printed parts; include their envelopes
            pass
        if c["id"] in {"G1"}:
            continue
        shapes.append(component_box(c).val())
    return cq.Compound.makeCompound(shapes)


class Sheet:
    def __init__(self, title, drawing_no, scale_text="AUTO", page=(A3_W, A3_H),
                 project="SMART-PLUG-V2", revision="MECH_R2 / REV_D_CORE_ONLY",
                 status="PROVISIONAL — MEASUREMENT REQUIRED", sheet_no="1/1",
                 projection="THIRD ANGLE"):
        self.w, self.h = page
        self.fig = plt.figure(figsize=(self.w / 25.4, self.h / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, self.w)
        self.ax.set_ylim(0, self.h)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self.title = title
        self.drawing_no = drawing_no
        self.scale_text = scale_text
        self.project = project
        self.revision = revision
        self.status = status
        self.sheet_no = sheet_no
        self.projection = projection
        self.transform = None
        self.model_bbox = None
        self._border()
        self._title_block()

    def _border(self):
        ax = self.ax
        ax.add_patch(Rectangle((8, 8), self.w - 16, self.h - 16, fill=False, lw=0.8, ec=INK))
        ax.add_patch(Rectangle((10, 10), self.w - 20, self.h - 20, fill=False, lw=0.4, ec=INK))
        # zone marks: 8 columns x 6 rows
        for i in range(1, 8):
            x = 10 + (self.w - 20) * i / 8
            ax.plot([x, x], [10, 14], color=INK, lw=0.3)
            ax.plot([x, x], [self.h - 14, self.h - 10], color=INK, lw=0.3)
            ax.text(x, 11.5, str(i + 1), ha="center", va="center", fontsize=5, color=INK)
        for j in range(1, 6):
            y = 10 + (self.h - 20) * j / 6
            ax.plot([10, 14], [y, y], color=INK, lw=0.3)
            ax.plot([self.w - 14, self.w - 10], [y, y], color=INK, lw=0.3)
            ax.text(11.5, y, "ABCDE"[j - 1], ha="center", va="center", fontsize=5, color=INK)

    def _title_block(self):
        ax = self.ax
        x0, y0, x1, y1 = 250, 14, self.w - 12, 58
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, lw=0.8, ec=INK))
        # rows
        rows = [y1 - 8, y1 - 16, y1 - 24, y1 - 32]
        for y in rows:
            ax.plot([x0, x1], [y, y], color=INK, lw=0.4)
        # columns
        ax.plot([x0 + 95, x0 + 95], [y0, y1 - 24], color=INK, lw=0.4)
        ax.plot([x0 + 55, x0 + 55], [y0, y1 - 32], color=INK, lw=0.4)
        ax.text(x0 + 3, y1 - 4, self.project, fontsize=7, weight="bold", color=INK, va="center")
        ax.text(x0 + 3, y1 - 12, self.title, fontsize=6, color=INK, va="center")
        ax.text(x0 + 3, y1 - 20, "DWG " + self.drawing_no, fontsize=6, color=INK, va="center")
        ax.text(x0 + 3, y1 - 28, self.revision, fontsize=5, color=INK, va="center")
        ax.text(x0 + 3, y0 + 4, self.status, fontsize=5, color="#8a1c1c", va="center")
        ax.text(x0 + 98, y1 - 4, "SCALE", fontsize=4.5, color=INK, va="center")
        self.scale_artist = ax.text(x0 + 118, y1 - 4, self.scale_text, fontsize=5.5, color=INK, va="center")
        ax.text(x0 + 98, y1 - 12, "UNIT  mm", fontsize=5, color=INK, va="center")
        ax.text(x0 + 98, y1 - 20, "SHEET " + self.sheet_no, fontsize=5, color=INK, va="center")
        ax.text(x0 + 98, y1 - 28, self.projection, fontsize=5, color=INK, va="center")
        ax.text(x0 + 58, y0 + 4, "UNVERIFIED DIMENSIONS — DO NOT USE FOR MAINS", fontsize=4.2, color="#8a1c1c")
        ax.text(x0 + 3, y0 + 10, "REV", fontsize=4, color=INK)
        ax.text(x0 + 20, y0 + 10, "DATE 2026-12-09", fontsize=4, color=INK)
        ax.text(x0 + 58, y0 + 10, "CAD SOURCE: hardware/mechanical/source", fontsize=4, color=INK)

    def fit(self, bbox, area=(18, 64, 405, 282), scale=None):
        x0, y0, x1, y1 = bbox
        ax0, ay0, ax1, ay1 = area
        bw, bh = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
        if scale is None:
            s = min((ax1 - ax0) / bw, (ay1 - ay0) / bh)
        else:
            s = scale
        ox = ax0 + ((ax1 - ax0) - bw * s) / 2 - x0 * s
        oy = ay0 + ((ay1 - ay0) - bh * s) / 2 - y0 * s
        self.transform = (s, ox, oy)
        self.model_bbox = bbox
        if hasattr(self, "scale_artist"):
            self.scale_artist.set_text(f"{s:.2f}:1" if s >= 1 else f"1:{1/s:.2f}")
        return s

    def p(self, x, y):
        s, ox, oy = self.transform
        return ox + x * s, oy + y * s

    def line(self, a, b, color=INK, lw=0.5, ls="-", alpha=1.0):
        p1 = self.p(*a); p2 = self.p(*b)
        self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=lw, ls=ls, alpha=alpha)

    def polyline(self, pts, color=INK, lw=0.5, ls="-"):
        if len(pts) < 2:
            return
        xy = [self.p(*q) for q in pts]
        self.ax.plot([q[0] for q in xy], [q[1] for q in xy], color=color, lw=lw, ls=ls)

    def rect(self, bbox, ec=INK, fill=None, lw=0.4, ls="-", alpha=1.0, hatch=None):
        if len(bbox) == 6:
            x0, y0, x1, y1 = bbox[0], bbox[1], bbox[3], bbox[4]
        else:
            x0, y0, x1, y1 = bbox
        p0 = self.p(x0, y0); p1 = self.p(x1, y1)
        self.ax.add_patch(Rectangle((p0[0], p0[1]), p1[0] - p0[0], p1[1] - p0[1],
                                    fill=fill is not None, fc=fill, ec=ec, lw=lw, ls=ls,
                                    alpha=alpha, hatch=hatch))

    def polygon(self, pts, fill=None, ec=INK, lw=0.4, hatch=None, alpha=1.0, ls="-"):
        xy = [self.p(*q) for q in pts]
        self.ax.add_patch(Polygon(xy, closed=True, fill=fill is not None, fc=fill,
                                  ec=ec, lw=lw, hatch=hatch, alpha=alpha, ls=ls))

    def circle(self, center, r, ec=INK, fill=None, lw=0.4, ls="-"):
        c = self.p(*center)
        rr = r * self.transform[0]
        self.ax.add_patch(Circle(c, rr, fill=fill is not None, fc=fill, ec=ec, lw=lw, ls=ls))

    def text(self, x, y, s, size=5, color=INK, ha="left", va="bottom", weight="normal", rotation=0):
        self.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, weight=weight, rotation=rotation)

    def model_text(self, x, y, s, size=5, color=INK, ha="center", va="bottom", rotation=0):
        p = self.p(x, y)
        self.ax.text(p[0], p[1], s, fontsize=size, color=color, ha=ha, va=va, rotation=rotation)

    def arrow(self, a, b, color=DIM, lw=0.4, style="-|>", ms=4):
        p1 = self.p(*a); p2 = self.p(*b)
        self.ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=ms,
                                          color=color, lw=lw, shrinkA=0, shrinkB=0))

    def dim_h(self, x1, x2, y, label, offset=8, size=5, color=DIM):
        """Horizontal dimension between model x1..x2 at model y."""
        yl = y + offset
        self.line((x1, y), (x1, yl), color=color, lw=0.3)
        self.line((x2, y), (x2, yl), color=color, lw=0.3)
        self.arrow((x1, yl), (x2, yl), color=color)
        self.arrow((x2, yl), (x1, yl), color=color)
        p1 = self.p(x1, yl); p2 = self.p(x2, yl)
        self.text((p1[0] + p2[0]) / 2, p1[1] + 1.2, label, size=size, color=color, ha="center", va="bottom")

    def dim_v(self, y1, y2, x, label, offset=8, size=5, color=DIM):
        xl = x + offset
        self.line((x, y1), (xl, y1), color=color, lw=0.3)
        self.line((x, y2), (xl, y2), color=color, lw=0.3)
        self.arrow((xl, y1), (xl, y2), color=color)
        self.arrow((xl, y2), (xl, y1), color=color)
        p1 = self.p(xl, y1); p2 = self.p(xl, y2)
        self.text(p1[0] - 1.2, (p1[1] + p2[1]) / 2, label, size=size, color=color,
                  ha="right", va="center", rotation=90)

    def leader(self, target, text_xy, label, size=5, color=DIM):
        self.arrow(target, text_xy, color=color, style="-|>", ms=4)
        self.text(text_xy[0] + 1.5, text_xy[1] + 1.0, label, size=size, color=color, ha="left", va="bottom")

    def centerline(self, x1, y1, x2, y2, color=CENTER, lw=0.3):
        self.line((x1, y1), (x2, y2), color=color, lw=lw, ls=(0, (8, 2, 1, 2)))

    def marker(self, x, y, label, dx=5, dy=5, size=4.5, color=CENTER):
        p = self.p(x, y)
        self.ax.add_patch(Circle(p, 1.3, fill=True, fc="white", ec=color, lw=0.4))
        self.ax.plot([p[0], p[0] + dx], [p[1], p[1] + dy], color=color, lw=0.25)
        self.ax.text(p[0] + dx + 1.0, p[1] + dy + 1.0, label, fontsize=size, color=color)

    def datum(self, x, y, label, side="top"):
        p = self.p(x, y)
        self.ax.add_patch(Rectangle((p[0] - 2.2, p[1] - 2.2), 4.4, 4.4, fill=False, ec=CENTER, lw=0.5))
        self.ax.text(p[0], p[1], label, fontsize=4.5, color=CENTER, ha="center", va="center", weight="bold")

    def balloon(self, x, y, n, tx, ty):
        p = self.p(x, y)
        self.ax.add_patch(Circle(p, 4.0, fill=True, fc="white", ec=INK, lw=0.5))
        self.ax.text(p[0], p[1], str(n), fontsize=5.5, color=INK, ha="center", va="center", weight="bold")
        self.line((x, y), self._invert(tx, ty), color=INK, lw=0.3)
        self.ax.text(tx, ty, "", fontsize=4)

    def _invert(self, tx, ty):
        s, ox, oy = self.transform
        return ((tx - ox) / s, (ty - oy) / s)

    def save(self, pdf, svg=None, png=None, dpi=300):
        self.fig.savefig(pdf, format="pdf", dpi=dpi)
        if svg:
            self.fig.savefig(svg, format="svg", dpi=dpi)
        if png:
            self.fig.savefig(png, format="png", dpi=dpi)
        plt.close(self.fig)
