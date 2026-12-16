"""Minimal engineering drawing library: PDF, SVG and PNG from one command list."""
from __future__ import annotations

import math
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas as rl_canvas

MM = 72.0 / 25.4

PAGE = {
    "A4": (297.0, 210.0),
    "A3": (420.0, 297.0),
    "A2": (594.0, 420.0),
    "A1": (841.0, 594.0),
}
PAGE_L = {
    "A4": (210.0, 297.0),
    "A3": (297.0, 420.0),
    "A2": (420.0, 594.0),
    "A1": (594.0, 841.0),
}


class Sheet:
    def __init__(self, w, h, meta=None):
        self.w = w
        self.h = h
        self.meta = meta or {}
        self.ops = []

    # primitives
    def line(self, x1, y1, x2, y2, width=0.25, color="#000000", dash=None):
        self.ops.append(("line", (x1, y1, x2, y2), {"width": width, "color": color, "dash": dash}))

    def rect(self, x, y, w, h, width=0.25, color="#000000", fill=None, dash=None):
        self.ops.append(("rect", (x, y, w, h), {"width": width, "color": color, "fill": fill, "dash": dash}))

    def circle(self, x, y, r, width=0.25, color="#000000", fill=None):
        self.ops.append(("circle", (x, y, r), {"width": width, "color": color, "fill": fill}))

    def poly(self, points, width=0.25, color="#000000", fill=None, close=False):
        self.ops.append(("poly", (points,), {"width": width, "color": color, "fill": fill, "close": close}))

    def text(self, x, y, s, size=2.5, anchor="start", bold=False, color="#000000", rotation=0, italic=False):
        self.ops.append(("text", (x, y, str(s)), {"size": size, "anchor": anchor, "bold": bold,
                                                   "color": color, "rotation": rotation, "italic": italic}))

    def junction(self, x, y, r=0.8):
        self.ops.append(("circle", (x, y, r), {"width": 0.1, "color": "#000000", "fill": "#000000"}))

    # symbols
    def wire(self, points, width=0.35):
        self.poly(points, width=width, close=False)

    def resistor(self, x, y, ref, value, horiz=True, length=16, label_side=1):
        # IEC rectangle, centered
        if horiz:
            w, h = length, 5.5
            self.rect(x - w / 2, y - h / 2, w, h, width=0.35)
            self.line(x - w / 2 - 4, y, x - w / 2, y, 0.35)
            self.line(x + w / 2, y, x + w / 2 + 4, y, 0.35)
            self.text(x, y - h / 2 - 3.2, ref, 2.4, "middle", True)
            self.text(x, y + h / 2 + 3.2, value, 2.2, "middle")
        else:
            w, h = 5.5, length
            self.rect(x - w / 2, y - h / 2, w, h, width=0.35)
            self.line(x, y - h / 2 - 4, x, y - h / 2, 0.35)
            self.line(x, y + h / 2, x, y + h / 2 + 4, 0.35)
            self.text(x + w / 2 + 2, y, ref, 2.4, "start", True)
            self.text(x + w / 2 + 2, y - 3.2, value, 2.2, "start")

    def capacitor(self, x, y, ref, value, horiz=True, polarized=False, length=5.5):
        gap = 1.8
        if horiz:
            self.line(x - gap, y - 6, x - gap, y + 6, 0.6)
            self.line(x + gap, y - 6, x + gap, y + 6, 0.6)
            self.line(x - gap - 5, y, x - gap, y, 0.35)
            self.line(x + gap, y, x + gap + 5, y, 0.35)
            self.text(x, y - 9, ref, 2.4, "middle", True)
            self.text(x, y + 9, value, 2.2, "middle")
            if polarized:
                self.text(x - gap - 5, y - 4.5, "+", 3.0, "middle", True)
        else:
            self.line(x - 6, y - gap, x + 6, y - gap, 0.6)
            self.line(x - 6, y + gap, x + 6, y + gap, 0.6)
            self.line(x, y - gap - 5, x, y - gap, 0.35)
            self.line(x, y + gap, x, y + gap + 5, 0.35)
            self.text(x + 8, y, ref, 2.4, "start", True)
            self.text(x + 8, y - 3.2, value, 2.2, "start")

    def diode(self, x, y, ref, value, tvS=False, horiz=True, length=6):
        # triangle pointing right, bar at tip
        s = 4.5
        if horiz:
            self.poly([(x - s, y - s), (x - s, y + s), (x + s, y)], width=0.35, close=True)
            self.line(x + s, y - s, x + s, y + s, 0.7)
            self.line(x - s - 5, y, x - s, y, 0.35)
            self.line(x + s, y, x + s + 5, y, 0.35)
            if tvS:
                self.line(x + s, y + s, x + s + 2.5, y + s + 2.5, 0.5)
                self.line(x + s + 2.5, y + s + 2.5, x + s + 2.5, y + s - 2.5, 0.5)
            self.text(x, y - s - 4, ref, 2.4, "middle", True)
            self.text(x, y + s + 5, value, 2.2, "middle")
        else:
            self.poly([(x - s, y + s), (x + s, y + s), (x, y - s)], width=0.35, close=True)
            self.line(x - s, y - s, x + s, y - s, 0.7)
            self.line(x, y + s, x, y + s + 5, 0.35)
            self.line(x, y - s, x, y - s - 5, 0.35)
            self.text(x + s + 2, y, ref, 2.4, "start", True)
            self.text(x + s + 2, y - 3.2, value, 2.2, "start")

    def fuse(self, x, y, ref, value, kind="F", horiz=True, length=14):
        if horiz:
            self.rect(x - length / 2, y - 3, length, 6, width=0.35)
            self.line(x - length / 2 - 4, y, x - length / 2, y, 0.35)
            self.line(x + length / 2, y, x + length / 2 + 4, y, 0.35)
            self.line(x - length / 2, y, x + length / 2, y, 0.25)
            self.text(x, y - 7, ref, 2.4, "middle", True)
            self.text(x, y + 7, value, 2.2, "middle")
        else:
            self.rect(x - 3, y - length / 2, 6, length, width=0.35)
            self.line(x, y - length / 2 - 4, x, y - length / 2, 0.35)
            self.line(x, y + length / 2, x, y + length / 2 + 4, 0.35)
            self.line(x, y - length / 2, x, y + length / 2, 0.25)
            self.text(x + 5, y, ref, 2.4, "start", True)
            self.text(x + 5, y - 3.2, value, 2.2, "start")

    def mov(self, x, y, ref, value, horiz=True):
        self.resistor(x, y, ref, value, horiz=horiz, length=14)
        # diagonal arrow through the body
        if horiz:
            self.line(x - 7, y - 4, x + 7, y + 4, 0.4)
            self.poly([(x + 7, y + 4), (x + 4.5, y + 4), (x + 7, y + 1.5)], width=0.4, close=True)
        else:
            self.line(x - 4, y - 7, x + 4, y + 7, 0.4)

    def mosfet(self, x, y, ref, value):
        # simplified N-channel MOSFET, gate left, drain top, source bottom
        self.circle(x, y, 11, width=0.3)
        self.line(x - 3, y - 7, x - 3, y + 7, 0.7)       # gate bar
        self.line(x - 8, y, x - 3, y, 0.35)              # gate lead
        self.line(x - 1, y - 7, x - 1, y + 7, 0.5)       # channel
        self.line(x - 1, y + 5, x + 8, y + 5, 0.35)      # drain
        self.line(x + 8, y + 5, x + 8, y + 11, 0.35)
        self.line(x - 1, y - 5, x + 8, y - 5, 0.35)      # source
        self.line(x + 8, y - 5, x + 8, y - 11, 0.35)
        self.line(x - 1, y, x + 4, y, 0.35)              # body
        self.line(x + 4, y, x + 4, y - 5, 0.35)
        self.poly([(x + 5.5, y - 1.5), (x + 2.5, y - 1.5), (x + 4, y - 4)], width=0.25, fill="#000000", close=True)
        self.text(x, y - 14, ref, 2.4, "middle", True)
        self.text(x, y + 14, value, 2.2, "middle")

    def ic(self, x, y, w, h, ref, value, pins_left=None, pins_right=None, pin_len=5, title=None):
        self.rect(x, y, w, h, width=0.4)
        self.text(x + 1.5, y - 4, ref, 2.6, "start", True)
        self.text(x + 1.5, y + h + 4, value, 2.2, "start")
        if title:
            self.text(x + w / 2, y + h / 2, title, 2.4, "middle", True)
        for side, plist in (("L", pins_left or []), ("R", pins_right or [])):
            n = len(plist)
            for i, (num, name) in enumerate(plist):
                py = y + h - (i + 1) * h / (n + 1)
                if side == "L":
                    self.line(x - pin_len, py, x, py, 0.3)
                    self.text(x - pin_len - 0.8, py + 0.7, num, 1.9, "end")
                    self.text(x + 1.2, py + 0.7, name, 1.9, "start")
                else:
                    self.line(x + w, py, x + w + pin_len, py, 0.3)
                    self.text(x + w + pin_len + 0.8, py + 0.7, num, 1.9, "start")
                    self.text(x + w - 1.2, py + 0.7, name, 1.9, "end")

    def connector(self, x, y, w, h, ref, value, pins, side="L", pin_len=5):
        self.rect(x, y, w, h, width=0.4)
        self.text(x + w / 2, y - 4, ref, 2.5, "middle", True)
        self.text(x + w / 2, y + h + 4, value, 2.1, "middle")
        n = len(pins)
        for i, (num, name, net) in enumerate(pins):
            py = y + h - (i + 1) * h / (n + 1)
            if side == "L":
                self.line(x - pin_len, py, x, py, 0.3)
                self.text(x - pin_len - 0.8, py + 0.6, num, 1.8, "end")
                self.text(x + 1.0, py + 0.6, name, 1.8, "start")
                if net:
                    self.text(x - pin_len - 4, py + 0.6, net, 1.8, "end", color="#000080")
            else:
                self.line(x + w, py, x + w + pin_len, py, 0.3)
                self.text(x + w + pin_len + 0.8, py + 0.6, num, 1.8, "start")
                self.text(x + w - 1.0, py + 0.6, name, 1.8, "end")
                if net:
                    self.text(x + w + pin_len + 4, py + 0.6, net, 1.8, "start", color="#000080")

    def ground(self, x, y, net="GND"):
        self.line(x, y, x, y + 5, 0.35)
        self.line(x - 4, y + 5, x + 4, y + 5, 0.5)
        self.line(x - 2.7, y + 7, x + 2.7, y + 7, 0.5)
        self.line(x - 1.3, y + 9, x + 1.3, y + 9, 0.5)
        self.text(x, y + 12, net, 2.1, "middle")

    def power(self, x, y, net="+5V"):
        self.line(x, y, x, y - 5, 0.35)
        self.circle(x, y - 6, 1.2, width=0.3)
        self.line(x, y - 7.2, x, y - 10, 0.35)
        self.text(x, y - 12, net, 2.2, "middle", True)

    def netlabel(self, x, y, net, anchor="start"):
        self.text(x, y, net, 2.0, anchor, color="#000080")

    # frame and title
    def frame(self, title, drawing_no, rev="A", date="2026-12-06", status="PROVISIONAL / ENGINEERING HOLD",
              source="", notes="", sheet="1/1", page_size="A3"):
        # border
        self.rect(10, 10, self.w - 20, self.h - 20, width=0.6)
        self.rect(15, 15, self.w - 30, self.h - 30, width=0.25)
        # zone marks
        for i in range(1, 8):
            x = 15 + (self.w - 30) * i / 8
            self.line(x, 10, x, 15, 0.25)
            self.line(x, self.h - 15, x, self.h - 10, 0.25)
            self.text(x, 12.5, str(i), 2.0, "middle")
        for i in range(1, 4):
            y = 15 + (self.h - 30) * i / 4
            self.line(10, y, 15, y, 0.25)
            self.line(self.w - 15, y, self.w - 10, y, 0.25)
            self.text(12.5, y + 0.8, chr(64 + i), 2.0, "middle")
        # title block
        tw, th = 180, 38
        tx, ty = self.w - 15 - tw, self.h - 15 - th
        self.rect(tx, ty, tw, th, width=0.5)
        rows = [ty, ty + 8, ty + 16, ty + 24, ty + 30, ty + th]
        for y in rows:
            self.line(tx, y, tx + tw, y, 0.25)
        self.line(tx + 50, ty, tx + 50, ty + th, 0.25)
        self.line(tx + 130, ty, tx + 130, ty + th, 0.25)
        self.text(tx + 2, ty + 33, "PROJECT", 1.8, "start", True)
        self.text(tx + 52, ty + 33, "SMART-PLUG-V2", 2.0, "start", True)
        self.text(tx + 132, ty + 33, "DWG", 1.8, "start", True)
        self.text(tx + 132, ty + 28, drawing_no, 2.2, "start", True)
        self.text(tx + 2, ty + 25, "TITLE", 1.8, "start", True)
        self.text(tx + 52, ty + 25, title[:70], 2.0, "start", True)
        self.text(tx + 2, ty + 17, "REV", 1.8, "start", True)
        self.text(tx + 52, ty + 17, rev, 2.0, "start")
        self.text(tx + 132, ty + 17, f"SHEET {sheet}", 2.0, "start")
        self.text(tx + 2, ty + 9, "DATE", 1.8, "start", True)
        self.text(tx + 52, ty + 9, date, 2.0, "start")
        self.text(tx + 132, ty + 9, page_size, 2.0, "start")
        self.text(tx + 2, ty + 2, "STATUS", 1.8, "start", True)
        self.text(tx + 52, ty + 2, status, 1.8, "start", color="#800000")
        self.text(tx + 132, ty + 2, "PREPARED BY: automated", 1.5, "start", True)
        if notes:
            self.text(18, 22, notes, 1.8, "start", color="#333333")

    # exporters
    def save(self, base: Path):
        base = Path(base)
        base.parent.mkdir(parents=True, exist_ok=True)
        self._pdf(base.with_suffix(".pdf"))
        self._svg(base.with_suffix(".svg"))
        import pymupdf
        doc = pymupdf.open(base.with_suffix(".pdf"))
        page = doc[0]
        # A3/A2 at 300 DPI; cap to avoid enormous files
        dpi = 300
        pix = page.get_pixmap(dpi=dpi)
        pix.save(base.with_suffix(".png"))
        return base.with_suffix(".pdf")

    def _pdf(self, path):
        c = rl_canvas.Canvas(str(path), pagesize=(self.w * MM, self.h * MM))
        c.setLineJoin(1)
        c.setLineCap(1)
        for kind, args, style in self.ops:
            if kind == "line":
                x1, y1, x2, y2 = args
                c.setStrokeColor(HexColor(style["color"]))
                c.setLineWidth(style["width"] * MM)
                if style.get("dash"):
                    c.setDash(style["dash"])
                else:
                    c.setDash()
                c.line(x1 * MM, (self.h - y1) * MM, x2 * MM, (self.h - y2) * MM)
            elif kind == "rect":
                x, y, w, h = args
                c.setStrokeColor(HexColor(style["color"]))
                c.setLineWidth(style["width"] * MM)
                if style.get("dash"):
                    c.setDash(style["dash"])
                else:
                    c.setDash()
                if style.get("fill"):
                    c.setFillColor(HexColor(style["fill"]))
                    c.rect(x * MM, (self.h - y - h) * MM, w * MM, h * MM, stroke=1, fill=1)
                else:
                    c.rect(x * MM, (self.h - y - h) * MM, w * MM, h * MM, stroke=1, fill=0)
            elif kind == "circle":
                x, y, r = args
                c.setStrokeColor(HexColor(style["color"]))
                c.setLineWidth(style["width"] * MM)
                if style.get("fill"):
                    c.setFillColor(HexColor(style["fill"]))
                    c.circle(x * MM, (self.h - y) * MM, r * MM, stroke=1, fill=1)
                else:
                    c.circle(x * MM, (self.h - y) * MM, r * MM, stroke=1, fill=0)
            elif kind == "poly":
                pts, = args
                c.setStrokeColor(HexColor(style["color"]))
                c.setLineWidth(style["width"] * MM)
                path = c.beginPath()
                path.moveTo(pts[0][0] * MM, (self.h - pts[0][1]) * MM)
                for p in pts[1:]:
                    path.lineTo(p[0] * MM, (self.h - p[1]) * MM)
                if style.get("close"):
                    path.close()
                if style.get("fill"):
                    c.setFillColor(HexColor(style["fill"]))
                    c.drawPath(path, stroke=1, fill=1)
                else:
                    c.drawPath(path, stroke=1, fill=0)
            elif kind == "text":
                x, y, s = args
                size = style["size"] * MM
                font = "Helvetica"
                if style.get("bold") and style.get("italic"):
                    font = "Helvetica-BoldOblique"
                elif style.get("bold"):
                    font = "Helvetica-Bold"
                elif style.get("italic"):
                    font = "Helvetica-Oblique"
                c.setFont(font, size)
                c.setFillColor(HexColor(style["color"]))
                c.saveState()
                c.translate(x * MM, (self.h - y) * MM)
                if style.get("rotation"):
                    c.rotate(-style["rotation"])
                if style["anchor"] == "middle":
                    c.drawCentredString(0, 0, s)
                elif style["anchor"] == "end":
                    c.drawRightString(0, 0, s)
                else:
                    c.drawString(0, 0, s)
                c.restoreState()
        c.showPage()
        c.save()

    def _svg(self, path):
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" viewBox="0 0 {self.w} {self.h}">',
                 '<rect width="100%" height="100%" fill="#ffffff"/>']
        for kind, args, style in self.ops:
            if kind == "line":
                x1, y1, x2, y2 = args
                dash = f' stroke-dasharray="{style["dash"][0]} {style["dash"][1]}"' if style.get("dash") else ""
                parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{style["color"]}" stroke-width="{style["width"]}"{dash}/>')
            elif kind == "rect":
                x, y, w, h = args
                fill = style.get("fill") or "none"
                dash = f' stroke-dasharray="{style["dash"][0]} {style["dash"][1]}"' if style.get("dash") else ""
                parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{style["color"]}" stroke-width="{style["width"]}"{dash}/>')
            elif kind == "circle":
                x, y, r = args
                fill = style.get("fill") or "none"
                parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{style["color"]}" stroke-width="{style["width"]}"/>')
            elif kind == "poly":
                pts, = args
                fill = style.get("fill") or "none"
                p = " ".join(f"{x},{y}" for x, y in pts)
                tag = "polygon" if style.get("close") else "polyline"
                parts.append(f'<{tag} points="{p}" fill="{fill}" stroke="{style["color"]}" stroke-width="{style["width"]}"/>')
            elif kind == "text":
                x, y, s = args
                s = (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
                anchor = {"start": "start", "middle": "middle", "end": "end"}.get(style["anchor"], "start")
                weight = "bold" if style.get("bold") else "normal"
                rot = f' transform="rotate({-style["rotation"]} {x} {y})"' if style.get("rotation") else ""
                parts.append(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{style["size"]}" '
                             f'font-weight="{weight}" fill="{style["color"]}" text-anchor="{anchor}"{rot}>{s}</text>')
        parts.append("</svg>")
        Path(path).write_text("\n".join(parts), encoding="utf-8")


def iso_field(sheet, x, y, w, h, text, size=2.2, bold=False):
    sheet.rect(x, y, w, h, width=0.3)
    sheet.text(x + 2, y + h / 2 + 0.8, text, size, "start", bold)
