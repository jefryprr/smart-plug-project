"""Small vector drawing library for PCB engineering sheets.

Coordinates are millimetres with a top-left origin. PDF and SVG use the same
drawing calls, so the same geometry can be emitted to both formats.
"""
from __future__ import annotations

import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas as pdfcanvas

MM_TO_PT = 72.0 / 25.4
PAGE_A3 = (420.0, 297.0)
PAGE_A4 = (297.0, 210.0)


def natural_key(text: str):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", str(text))]


class BaseSheet:
    def __init__(self, path: Path, width_mm: float, height_mm: float):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.w = float(width_mm)
        self.h = float(height_mm)

    def line(self, x1, y1, x2, y2, width=0.25, color="#000000", dash=None):
        raise NotImplementedError

    def rect(self, x, y, w, h, width=0.25, color="#000000", fill=None, dash=None):
        raise NotImplementedError

    def polygon(self, points, width=0.25, color="#000000", fill=None, close=True, dash=None):
        raise NotImplementedError

    def circle(self, cx, cy, r, width=0.25, color="#000000", fill=None, dash=None):
        raise NotImplementedError

    def text(self, x, y, text, size=2.5, color="#000000", anchor="start", bold=False, font=None):
        raise NotImplementedError

    def text_block(self, x, y, lines, size=2.5, leading=3.2, color="#000000", bold=False, anchor="start"):
        for i, line in enumerate(lines):
            self.text(x, y + i * leading, str(line), size=size, color=color, anchor=anchor, bold=bold)

    def save(self):
        raise NotImplementedError


class PDFSheet(BaseSheet):
    def __init__(self, path, width_mm, height_mm):
        super().__init__(path, width_mm, height_mm)
        self.c = pdfcanvas.Canvas(str(self.path), pagesize=(self.w * MM_TO_PT, self.h * MM_TO_PT))
        self.c.setLineJoin(1)
        self.c.setLineCap(1)

    def _y(self, y):
        return (self.h - y) * MM_TO_PT

    def _color(self, value):
        if value is None:
            return None
        return HexColor(value) if isinstance(value, str) else value

    def _dash(self, dash):
        if dash:
            self.c.setDash([float(d) * MM_TO_PT for d in dash])
        else:
            self.c.setDash([])

    def line(self, x1, y1, x2, y2, width=0.25, color="#000000", dash=None):
        self.c.setStrokeColor(self._color(color))
        self.c.setLineWidth(width * MM_TO_PT)
        self._dash(dash)
        self.c.line(x1 * MM_TO_PT, self._y(y1), x2 * MM_TO_PT, self._y(y2))

    def rect(self, x, y, w, h, width=0.25, color="#000000", fill=None, dash=None):
        self.c.setStrokeColor(self._color(color))
        self.c.setLineWidth(width * MM_TO_PT)
        self._dash(dash)
        if fill:
            self.c.setFillColor(self._color(fill))
            self.c.rect(x * MM_TO_PT, self._y(y + h), w * MM_TO_PT, h * MM_TO_PT, stroke=1, fill=1)
        else:
            self.c.rect(x * MM_TO_PT, self._y(y + h), w * MM_TO_PT, h * MM_TO_PT, stroke=1, fill=0)

    def polygon(self, points, width=0.25, color="#000000", fill=None, close=True, dash=None):
        if len(points) < 2:
            return
        p = self.c.beginPath()
        p.moveTo(points[0][0] * MM_TO_PT, self._y(points[0][1]))
        for x, y in points[1:]:
            p.lineTo(x * MM_TO_PT, self._y(y))
        if close:
            p.close()
        self.c.setStrokeColor(self._color(color))
        self.c.setLineWidth(width * MM_TO_PT)
        self._dash(dash)
        if fill:
            self.c.setFillColor(self._color(fill))
            self.c.drawPath(p, stroke=1, fill=1)
        else:
            self.c.drawPath(p, stroke=1, fill=0)

    def circle(self, cx, cy, r, width=0.25, color="#000000", fill=None, dash=None):
        self.c.setStrokeColor(self._color(color))
        self.c.setLineWidth(width * MM_TO_PT)
        self._dash(dash)
        if fill:
            self.c.setFillColor(self._color(fill))
            self.c.circle(cx * MM_TO_PT, self._y(cy), r * MM_TO_PT, stroke=1, fill=1)
        else:
            self.c.circle(cx * MM_TO_PT, self._y(cy), r * MM_TO_PT, stroke=1, fill=0)

    def text(self, x, y, text, size=2.5, color="#000000", anchor="start", bold=False, font=None):
        self.c.setFillColor(self._color(color))
        name = font or ("Helvetica-Bold" if bold else "Helvetica")
        self.c.setFont(name, size * MM_TO_PT)
        if anchor == "middle":
            self.c.drawCentredString(x * MM_TO_PT, self._y(y), str(text))
        elif anchor == "end":
            self.c.drawRightString(x * MM_TO_PT, self._y(y), str(text))
        else:
            self.c.drawString(x * MM_TO_PT, self._y(y), str(text))

    def save(self):
        self.c.showPage()
        self.c.save()


class SVGSheet(BaseSheet):
    def __init__(self, path, width_mm, height_mm):
        super().__init__(path, width_mm, height_mm)
        self.elements = []

    def _style(self, width, color, fill, dash):
        style = f'stroke="{color}" stroke-width="{width}" fill="{fill or "none"}"'
        if dash:
            style += ' stroke-dasharray="' + ",".join(str(d) for d in dash) + '"'
        return style

    def line(self, x1, y1, x2, y2, width=0.25, color="#000000", dash=None):
        self.elements.append(
            f'<line x1="{x1:.4f}" y1="{y1:.4f}" x2="{x2:.4f}" y2="{y2:.4f}" {self._style(width, color, None, dash)} />'
        )

    def rect(self, x, y, w, h, width=0.25, color="#000000", fill=None, dash=None):
        self.elements.append(
            f'<rect x="{x:.4f}" y="{y:.4f}" width="{w:.4f}" height="{h:.4f}" {self._style(width, color, fill, dash)} />'
        )

    def polygon(self, points, width=0.25, color="#000000", fill=None, close=True, dash=None):
        if not points:
            return
        pts = " ".join(f"{x:.4f},{y:.4f}" for x, y in points)
        tag = "polygon" if close else "polyline"
        self.elements.append(f'<{tag} points="{pts}" {self._style(width, color, fill, dash)} />')

    def circle(self, cx, cy, r, width=0.25, color="#000000", fill=None, dash=None):
        self.elements.append(
            f'<circle cx="{cx:.4f}" cy="{cy:.4f}" r="{r:.4f}" {self._style(width, color, fill, dash)} />'
        )

    def text(self, x, y, text, size=2.5, color="#000000", anchor="start", bold=False, font=None):
        anchor_map = {"start": "start", "middle": "middle", "end": "end"}
        weight = ' font-weight="bold"' if bold else ""
        family = font or "Helvetica, Arial, sans-serif"
        self.elements.append(
            f'<text x="{x:.4f}" y="{y:.4f}" font-family="{family}" font-size="{size}" '
            f'fill="{color}" text-anchor="{anchor_map.get(anchor, "start")}"{weight}>{escape(str(text))}</text>'
        )

    def save(self):
        body = "\n".join(self.elements)
        svg = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="#ffffff" />\n'
            f'{body}\n</svg>\n'
        )
        self.path.write_text(svg, encoding="utf-8")


def sheet_for(path: Path, size, kind: str):
    if kind == "pdf":
        return PDFSheet(path, *size)
    return SVGSheet(path, *size)


class BoardTransform:
    def __init__(self, board, area, mirror=False, margin=5.0, scale=None):
        self.board = board
        self.area = area  # (x, y, w, h) top-left origin
        bbox = board.GetBoardEdgesBoundingBox()
        self.min_x = bbox.GetX() / 1e6
        self.min_y = bbox.GetY() / 1e6
        self.max_x = self.min_x + bbox.GetWidth() / 1e6
        self.max_y = self.min_y + bbox.GetHeight() / 1e6
        self.mirror = mirror
        x, y, w, h = area
        bw = self.max_x - self.min_x
        bh = self.max_y - self.min_y
        self.scale = scale or min((w - 2 * margin) / bw, (h - 2 * margin) / bh)
        self.off_x = x + (w - bw * self.scale) / 2
        self.off_y = y + (h - bh * self.scale) / 2

    def __call__(self, x_mm, y_mm):
        if self.mirror:
            x_mm = self.min_x + self.max_x - x_mm
        return (
            self.off_x + (x_mm - self.min_x) * self.scale,
            self.off_y + (y_mm - self.min_y) * self.scale,
        )

    @property
    def mm_per_page_mm(self):
        return self.scale


class RegionTransform:
    def __init__(self, min_x, min_y, max_x, max_y, area, mirror=False, margin=2.0, scale=None):
        self.min_x, self.min_y = min_x, min_y
        self.max_x, self.max_y = max_x, max_y
        self.mirror = mirror
        x, y, w, h = area
        bw = max_x - min_x
        bh = max_y - min_y
        self.scale = scale or min((w - 2 * margin) / bw, (h - 2 * margin) / bh)
        self.off_x = x + (w - bw * self.scale) / 2
        self.off_y = y + (h - bh * self.scale) / 2

    def __call__(self, x_mm, y_mm):
        if self.mirror:
            x_mm = self.min_x + self.max_x - x_mm
        return (
            self.off_x + (x_mm - self.min_x) * self.scale,
            self.off_y + (y_mm - self.min_y) * self.scale,
        )

def board_polygons(board):
    poly = __import__("pcbnew").SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(poly, True)
    result = []
    for i in range(poly.OutlineCount()):
        outline = poly.Outline(i)
        pts = [(outline.CPoint(j).x / 1e6, outline.CPoint(j).y / 1e6) for j in range(outline.PointCount())]
        result.append(pts)
    return result


def draw_board_outline(sheet, board, tf, width=0.35, color="#000000"):
    for pts in board_polygons(board):
        sheet.polygon([tf(x, y) for x, y in pts], width=width, color=color)


def draw_pads(sheet, board, tf, side="F", style="assembly", only=None):
    """Draw pads on the requested side. side F/B; style assembly/padmap/tht."""
    import pcbnew

    layer = pcbnew.F_Cu if side == "F" else pcbnew.B_Cu
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if only and not only(fp, pad):
                continue
            on_side = pad.IsOnLayer(layer)
            if not on_side:
                continue
            poly = pad.GetEffectivePolygon(layer)
            for i in range(poly.OutlineCount()):
                o = poly.Outline(i)
                pts = [(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]
                fill = "#e6e6e6"
                stroke = "#777777"
                if style == "padmap":
                    fill = "#d9d9d9" if pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD else "#f2f2f2"
                    stroke = "#000000"
                sheet.polygon([tf(x, y) for x, y in pts], width=0.12, color=stroke, fill=fill)
            drill = pad.GetDrillSize()
            if drill.x > 0 or drill.y > 0:
                cx, cy = tf(pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6)
                rx = (drill.x / 1e6) / 2 * tf.scale
                ry = (drill.y / 1e6) / 2 * tf.scale
                if abs(rx - ry) < 0.01:
                    sheet.circle(cx, cy, max(rx, 0.15), width=0.12, color="#000000", fill="#ffffff")
                else:
                    # approximate oval with a polygon
                    pts = []
                    for k in range(24):
                        a = 2 * math.pi * k / 24
                        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
                    sheet.polygon(pts, width=0.12, color="#000000", fill="#ffffff")


def _shape_points(shape, tf):
    import pcbnew

    st = shape.GetShape()
    start = shape.GetStart()
    end = shape.GetEnd()
    if st == pcbnew.SHAPE_T_SEGMENT:
        return [tf(start.x / 1e6, start.y / 1e6), tf(end.x / 1e6, end.y / 1e6)], False
    if st == pcbnew.SHAPE_T_RECT:
        # Use the shape's bounding box; rectangles in footprints are axis-aligned
        bb = shape.GetBoundingBox()
        x, y = tf(bb.GetX() / 1e6, bb.GetY() / 1e6)
        x2, y2 = tf((bb.GetX() + bb.GetWidth()) / 1e6, (bb.GetY() + bb.GetHeight()) / 1e6)
        return [(x, y), (x2, y), (x2, y2), (x, y2)], True
    if st == pcbnew.SHAPE_T_CIRCLE:
        c = shape.GetCenter()
        r = shape.GetRadius() / 1e6
        pts = []
        for k in range(32):
            a = 2 * math.pi * k / 32
            pts.append(tf(c.x / 1e6 + r * math.cos(a), c.y / 1e6 + r * math.sin(a)))
        return pts, True
    if st == pcbnew.SHAPE_T_ARC:
        c = shape.GetCenter()
        r = shape.GetRadius() / 1e6
        a0 = math.degrees(math.atan2((start.y - c.y) / 1e6, (start.x - c.x) / 1e6))
        sweep = shape.GetArcAngle().AsDegrees()
        pts = []
        for k in range(17):
            a = math.radians(a0 + sweep * k / 16)
            pts.append(tf(c.x / 1e6 + r * math.cos(a), c.y / 1e6 + r * math.sin(a)))
        return pts, False
    if st == pcbnew.SHAPE_T_POLY:
        try:
            poly = shape.GetPolyShape()
            if poly.OutlineCount():
                o = poly.Outline(0)
                pts = [(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]
                return [tf(x, y) for x, y in pts], True
        except Exception:
            pass
    return [], False


def draw_graphics(sheet, board, tf, side="F", include_silk=True, include_fab=True, include_courtyard=False):
    import pcbnew

    layers = set()
    if include_fab:
        layers.add(pcbnew.F_Fab if side == "F" else pcbnew.B_Fab)
    if include_silk:
        layers.add(pcbnew.F_SilkS if side == "F" else pcbnew.B_SilkS)
    if include_courtyard:
        layers.add(pcbnew.F_CrtYd if side == "F" else pcbnew.B_CrtYd)
    for layer in layers:
        color = "#555555" if layer in (pcbnew.F_Fab, pcbnew.B_Fab) else "#000000"
        width = 0.18 if layer in (pcbnew.F_Fab, pcbnew.B_Fab) else 0.16
        dash = (1.2, 0.8) if include_courtyard and layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd) else None
        for item in board.GetDrawings():
            if item.GetLayer() != layer:
                continue
            _draw_item(sheet, item, tf, color, width, dash)
        for fp in board.GetFootprints():
            for item in fp.GraphicalItems():
                if item.GetLayer() != layer:
                    continue
                _draw_item(sheet, item, tf, color, width, dash)


def _draw_item(sheet, item, tf, color, width, dash):
    import pcbnew

    if isinstance(item, pcbnew.PCB_TEXT):
        if hasattr(item, "IsVisible") and not item.IsVisible():
            return
        if str(item.GetText()).strip().upper() in {"REFERENCE", "VALUE", "${REFERENCE}", "${VALUE}"}:
            return
        p = item.GetPosition()
        x, y = tf(p.x / 1e6, p.y / 1e6)
        size = max(1.4, item.GetTextSize().x / 1e6 * tf.scale * 0.75)
        sheet.text(x, y, str(item.GetText()), size=size, color=color, anchor="middle")
        return
    if not isinstance(item, pcbnew.PCB_SHAPE):
        return
    pts, close = _shape_points(item, tf)
    if len(pts) >= 2:
        sheet.polygon(pts, width=width, color=color, fill=None, close=close, dash=dash)


def draw_pin1_markers(sheet, board, tf, side="F", radius_mm=1.0, label=False, only_refs=None):
    import pcbnew

    layer = pcbnew.F_Cu if side == "F" else pcbnew.B_Cu
    for fp in board.GetFootprints():
        pad = fp.FindPadByNumber("1")
        if not pad or not pad.IsOnLayer(layer):
            continue
        if only_refs and fp.GetReference() not in only_refs:
            continue
        p = pad.GetPosition()
        x, y = tf(p.x / 1e6, p.y / 1e6)
        rr = max(0.8, radius_mm * tf.scale)
        sheet.circle(x, y, rr, width=0.2, color="#000000", fill="#000000")
        if label:
            sheet.text(x, y - rr - 0.6, "1", size=1.7, color="#000000", anchor="middle", bold=True)


def draw_balloons(sheet, board, tf, items, area, table_area=None):
    """Place numbered balloons near footprints with simple collision avoidance."""
    placed = []
    for item in items:
        fp = item["fp"]
        p = fp.GetPosition()
        cx, cy = tf(p.x / 1e6, p.y / 1e6)
        candidates = []
        for r in (5.0, 7.0, 9.0, 12.0, 16.0, 22.0):
            for dx, dy in ((0, -r), (r, 0), (0, r), (-r, 0), (r, -r), (r, r), (-r, r), (-r, -r)):
                candidates.append((cx + dx, cy + dy))
        chosen = None
        for x, y in candidates:
            if x < area[0] + 2 or x > area[0] + area[2] - 2 or y < area[1] + 2 or y > area[1] + area[3] - 2:
                continue
            if table_area and table_area[0] <= x <= table_area[0] + table_area[2] and table_area[1] <= y <= table_area[1] + table_area[3]:
                continue
            if any((x - px) ** 2 + (y - py) ** 2 < 6.0 ** 2 for px, py in placed):
                continue
            chosen = (x, y)
            break
        if not chosen:
            # perimeter fallback
            k = len(placed)
            x = area[0] + 8 + (k * 13) % max(10, area[2] - 16)
            y = area[1] + 6 + (k * 9) % max(10, area[3] - 12)
            chosen = (x, y)
        placed.append(chosen)
        sheet.line(cx, cy, chosen[0], chosen[1], width=0.12, color="#666666", dash=(0.8, 0.6))
        sheet.circle(chosen[0], chosen[1], 3.2, width=0.2, color="#000000", fill="#ffffff")
        sheet.text(chosen[0], chosen[1] + 1.0, str(item["item"]), size=2.2, anchor="middle", bold=True)


def draw_table(sheet, rows, x, y, col_widths, row_height=5.5, font_size=2.1, header=True, aligns=None):
    total_w = sum(col_widths)
    for r, row in enumerate(rows):
        yy = y + r * row_height
        h = row_height
        if r == 0 and header:
            sheet.rect(x, yy, total_w, h, width=0.2, color="#000000", fill="#e8e8e8")
        else:
            sheet.rect(x, yy, total_w, h, width=0.12, color="#888888", fill=None)
        cx = x
        for c, cell in enumerate(row):
            w = col_widths[c]
            if c > 0:
                sheet.line(cx, yy, cx, yy + h, width=0.12, color="#888888")
            align = aligns[c] if aligns and c < len(aligns) else "start"
            tx = cx + 1.0 if align == "start" else (cx + w / 2 if align == "middle" else cx + w - 1.0)
            text = str(cell)
            max_chars = max(4, int(w / (font_size * 0.52)))
            if len(text) > max_chars:
                text = text[: max_chars - 1] + "…"
            sheet.text(tx, yy + h * 0.67, text, size=font_size, anchor=align, bold=(r == 0 and header))
            cx += w
    return y + len(rows) * row_height


def draw_refdes_labels(sheet, board, tf, area, font_size=2.2, table_area=None, only_refs=None):
    """Place readable reference designators near footprints with simple collision checks."""
    placed = []
    for fp in board.GetFootprints():
        p = fp.GetPosition()
        cx, cy = tf(p.x / 1e6, p.y / 1e6)
        ref = fp.GetReference()
        if only_refs and ref not in only_refs:
            continue
        if ref.startswith("H") or ref.startswith("FID"):
            continue
        tw = len(ref) * font_size * 0.58 + 1.2
        th = font_size * 1.2
        candidates = []
        for r in (5.0, 7.0, 9.0, 12.0):
            for dx, dy in ((0, -r), (0, r), (r, 0), (-r, 0), (r, -r), (r, r), (-r, r), (-r, -r)):
                candidates.append((cx + dx, cy + dy))
        chosen = None
        for x, y in candidates:
            if x - tw / 2 < area[0] + 1 or x + tw / 2 > area[0] + area[2] - 1:
                continue
            if y - th < area[1] + 1 or y + th > area[1] + area[3] - 1:
                continue
            if table_area and table_area[0] - 1 <= x <= table_area[0] + table_area[2] + 1 and table_area[1] - 1 <= y <= table_area[1] + table_area[3] + 1:
                continue
            if any(abs(x - px) < (tw + pw) / 2 + 0.8 and abs(y - py) < 3.2 for px, py, pw in placed):
                continue
            chosen = (x, y)
            break
        if not chosen:
            chosen = (cx, cy)
        placed.append((chosen[0], chosen[1], tw))
        sheet.rect(chosen[0] - tw / 2, chosen[1] - th * 0.75, tw, th, width=0.0, color="#ffffff", fill="#ffffff")
        sheet.text(chosen[0], chosen[1] + 0.7, ref, size=font_size, anchor="middle", bold=True)


def draw_balloons_perimeter(sheet, board, tf, items, area, table_area=None):
    """Place balloon callouts in the left/right margins with leader lines."""
    board_cx = area[0] + area[2] / 2
    left = []
    right = []
    for item in items:
        p = item["fp"].GetPosition()
        x, y = tf(p.x / 1e6, p.y / 1e6)
        (left if x < board_cx else right).append((y, x, item))
    left.sort(key=lambda t: t[0])
    right.sort(key=lambda t: t[0])
    for side, entries, bx in (("L", left, area[0] - 14), ("R", right, area[0] + area[2] + 14)):
        n = len(entries)
        if not n:
            continue
        top = area[1] + 10
        bottom = area[1] + area[3] - 10
        step = (bottom - top) / max(1, n - 1) if n > 1 else 0
        for i, (cy, cx, item) in enumerate(entries):
            by = top + i * step
            sheet.line(cx, cy, bx, by, width=0.12, color="#666666", dash=(0.8, 0.5))
            sheet.circle(bx, by, 3.4, width=0.2, color="#000000", fill="#ffffff")
            sheet.text(bx, by + 1.0, str(item["item"]), size=2.2, anchor="middle", bold=True)

def draw_legend(sheet, x, y, w=120, h=18):
    sheet.rect(x, y, w, h, width=0.25, color="#000000", fill="#ffffff")
    sheet.text(x + 2, y + 4, "LEGEND / SYMBOL", size=2.0, bold=True)
    y0 = y + 9
    sheet.rect(x + 3, y0, 8, 3.2, width=0.12, color="#777777", fill="#e6e6e6")
    sheet.text(x + 13, y0 + 2.4, "SMD pad", size=1.8)
    sheet.circle(x + 38, y0 + 1.6, 1.6, width=0.15, color="#000000", fill="#ffffff")
    sheet.circle(x + 38, y0 + 1.6, 0.7, width=0.1, color="#000000", fill="#ffffff")
    sheet.text(x + 43, y0 + 2.4, "THT pad + hole", size=1.8)
    sheet.circle(x + 78, y0 + 1.6, 1.0, width=0.15, color="#000000", fill="#000000")
    sheet.text(x + 82, y0 + 2.4, "pin 1 dot", size=1.8)
    sheet.circle(x + 104, y0 + 1.6, 1.6, width=0.15, color="#000000", fill="#ffffff")
    sheet.text(x + 108, y0 + 2.4, "fiducial / hole", size=1.8)
    sheet.text(x + 3, y0 + 6.2, "FAB outline = component body     SILK = production silkscreen     gray = pad/copper", size=1.6)
    sheet.text(x + 3, y0 + 8.0, "Do not solder fiducials or mounting holes. Pin 1 dot marks the connector/IC orientation.", size=1.6)

def draw_title_block(sheet, meta, x, y, w, h):
    sheet.rect(x, y, w, h, width=0.35, color="#000000", fill=None)
    rows = [
        ("PROJECT", meta.get("project", "SMART-PLUG-V2"), "BOARD", meta.get("board", "")),
        ("DRAWING", meta.get("title", ""), "DWG NO.", meta.get("drawing_no", "")),
        ("PCB REV", meta.get("pcb_rev", ""), "DOC REV", meta.get("doc_rev", "A")),
        ("DATE", meta.get("date", ""), "SCALE", meta.get("scale", "NTS")),
        ("SHEET", meta.get("sheet", ""), "SIZE", meta.get("size", "A3")),
        ("SOURCE", meta.get("source_file", ""), "SHA-256", meta.get("source_sha", "")[:16] + "…"),
        ("STATUS", meta.get("status", "PROVISIONAL"), "UNIT", "mm"),
    ]
    row_h = h / len(rows)
    for i, (k1, v1, k2, v2) in enumerate(rows):
        yy = y + i * row_h
        if i:
            sheet.line(x, yy, x + w, yy, width=0.12, color="#888888")
        sheet.line(x + w * 0.16, yy, x + w * 0.16, yy + row_h, width=0.1, color="#aaaaaa")
        sheet.line(x + w * 0.60, yy, x + w * 0.60, yy + row_h, width=0.1, color="#aaaaaa")
        sheet.text(x + 1.0, yy + row_h * 0.65, k1, size=1.6, bold=True)
        sheet.text(x + w * 0.17, yy + row_h * 0.65, v1, size=1.9)
        sheet.text(x + w * 0.61, yy + row_h * 0.65, k2, size=1.6, bold=True)
        sheet.text(x + w * 0.75, yy + row_h * 0.65, v2, size=1.9)


def draw_border(sheet, margin=8.0):
    sheet.rect(margin, margin, sheet.w - 2 * margin, sheet.h - 2 * margin, width=0.4, color="#000000")
    sheet.line(margin + 4, margin, margin + 4, sheet.h - margin, width=0.15, color="#000000")
    sheet.line(margin, sheet.h - margin - 4, sheet.w - margin, sheet.h - margin - 4, width=0.15, color="#000000")


def dim_h(sheet, x1, x2, y, label, offset=8.0, size=2.0):
    sheet.line(x1, y, x1, y + offset + 1.5, width=0.12, color="#000000")
    sheet.line(x2, y, x2, y + offset + 1.5, width=0.12, color="#000000")
    sheet.line(x1, y + offset, x2, y + offset, width=0.15, color="#000000")
    for xx in (x1, x2):
        sheet.polygon([(xx, y + offset), (xx + 1.2, y + offset + 0.6), (xx + 1.2, y + offset - 0.6)], width=0.1, color="#000000", fill="#000000")
    sheet.text((x1 + x2) / 2, y + offset - 1.4, label, size=size, anchor="middle")


def dim_v(sheet, y1, y2, x, label, offset=8.0, size=2.0):
    sheet.line(x, y1, x - offset - 1.5, y1, width=0.12, color="#000000")
    sheet.line(x, y2, x - offset - 1.5, y2, width=0.12, color="#000000")
    sheet.line(x - offset, y1, x - offset, y2, width=0.15, color="#000000")
    for yy in (y1, y2):
        sheet.polygon([(x - offset, yy), (x - offset + 0.6, yy + 1.2), (x - offset - 0.6, yy + 1.2)], width=0.1, color="#000000", fill="#000000")
    sheet.text(x - offset - 1.0, (y1 + y2) / 2, label, size=size, anchor="middle")
