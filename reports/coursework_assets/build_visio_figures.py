#!/usr/bin/env python3
"""Build the final Visio figures for the coursework documents.

Uses the Microsoft Visio Desktop MCP server (dnx Microsoft.Visio.Mcp --prerelease).
Each figure is an editable .vsdx plus a 300 dpi PNG export.
"""
from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).absolute().parents[2]
VISIO = ROOT / "LAPORAN MATA KULIAH" / "VISIO"
VISIO.mkdir(parents=True, exist_ok=True)

DARK = "#1F2D2B"
TEAL = "#2F6F6B"
AMBER = "#A56A1F"
GREY = "#F3F4F3"
SELV = "#EEF5F3"
MAINS = "#FBF7F1"
WHITE = "#FFFFFF"


def payload(result) -> str:
    for item in result.content:
        if hasattr(item, "text"):
            return item.text
    return str(result)


def fmt(fill=WHITE, line=DARK, lw=1.0, char=DARK, size=9, bold=False,
        linepat=1, fillpat=1, arrow=0):
    data = {
        "FillForegnd": fill,
        "FillPattern": fillpat,
        "LineColor": line,
        "LineWeight": lw,
        "CharColor": char,
        "CharSize": size,
    }
    if bold:
        data["CharStyle"] = 1
    if linepat != 1:
        data["LinePattern"] = linepat
    data["EndArrow"] = arrow
    return data


def box(sid, text, x, y, w, h, fill=WHITE, line=DARK, size=8.5, linepat=1,
        fillpat=1, bold=False):
    return {
        "ID": sid, "NameU": "BLOCK_M.VSSX!Box", "Text": text,
        "PinX": x, "PinY": y, "Width": w, "Height": h,
        "Formatting": fmt(fill=fill, line=line, size=size, linepat=linepat,
                          fillpat=fillpat, bold=bold),
    }


def txt(sid, text, x, y, w, h, color=DARK, size=7, bold=False):
    return {
        "ID": sid, "NameU": "BASIC_M.VSSX!Rectangle", "Text": text,
        "PinX": x, "PinY": y, "Width": w, "Height": h,
        "Formatting": fmt(fillpat=0, linepat=0, char=color, size=size, bold=bold),
    }


def circle(sid, x, y, d=0.12):
    return {
        "ID": sid, "NameU": "BASIC_M.VSSX!Circle", "Text": "",
        "PinX": x, "PinY": y, "Width": d, "Height": d,
        "Formatting": {"FillForegnd": DARK, "FillPattern": 1, "LinePattern": 0},
    }


def line(sid, x1, y1, x2, y2, color=DARK, lw=1.0, dash=False, arrow=0):
    formatting = fmt(fillpat=0, line=color, lw=lw, linepat=2 if dash else 1,
                     arrow=arrow)
    formatting["BeginArrow"] = 0
    return {
        "ID": sid, "NameU": "DWGCNV_M.VSTX!Line", "Text": "",
        "BeginX": x1, "BeginY": y1, "EndX": x2, "EndY": y2,
        "Formatting": formatting,
    }


def seg(sid_prefix, points, color=DARK, lw=1.0, dash=False):
    shapes = []
    last = len(points) - 2
    for index, (start, end) in enumerate(zip(points, points[1:])):
        shapes.append(line(f"{sid_prefix}{index}", start[0], start[1], end[0],
                           end[1], color, lw, dash,
                           13 if index == last else 0))
    return shapes


def connect(source, target, color=DARK, lw=1.0, dash=False):
    data = {"LineColor": color, "LineWeight": lw, "EndArrow": 13}
    if dash:
        data["LinePattern"] = 2
    return {"source": source, "target": target, "Formatting": data}


async def new_page(session, width, height):
    result = await session.call_tool("manage_document", {"action": "create"})
    diagram_id = json.loads(payload(result))["diagramId"]
    result = await session.call_tool(
        "manage_document", {"action": "getActivePage", "diagramId": diagram_id})
    page = json.loads(payload(result))["pageName"]
    await session.call_tool("manage_document", {
        "action": "updatePage", "diagramId": diagram_id, "pages": [page],
        "options": {"widthIn": width, "heightIn": height, "orientation": "Landscape"},
    })
    await session.call_tool("manage_document", {
        "action": "clearPage", "diagramId": diagram_id, "pages": [page]})
    return diagram_id, page


async def draw(session, diagram_id, page, shapes, connects):
    model = {
        "SchemaVersion": "1.0",
        "Shapes": shapes,
        "Relationships": {"Connects": connects} if connects else {},
    }
    result = await session.call_tool("create_diagram", {
        "visualModelJson": json.dumps(model),
        "diagramId": diagram_id,
        "page": page,
        "options": {"autoLayout": "off", "validate": False},
    })
    data = json.loads(payload(result))
    if not data.get("ok"):
        raise RuntimeError(data)


async def save_png(session, diagram_id, page, stem):
    vsdx = VISIO / f"{stem}.vsdx"
    png = VISIO / f"{stem}.png"
    result = await session.call_tool("manage_document", {
        "action": "save", "diagramId": diagram_id, "outputPath": str(vsdx),
        "options": {"overwrite": True},
    })
    data = json.loads(payload(result))
    if "error" in data:
        raise RuntimeError(data)
    result = await session.call_tool("manage_document", {
        "action": "export", "diagramId": diagram_id, "pages": [page],
        "outputPath": str(png), "options": {"dpi": 300, "overwrite": True},
    })
    data = json.loads(payload(result))
    if "error" in data:
        raise RuntimeError(data)
    print(f"saved {vsdx.name} ({vsdx.stat().st_size} bytes) and {png.name}")


def block_model():
    shapes = []
    connects = []

    shapes.append(txt("title", "Diagram Blok Sistem Smart Plug", 4.0, 5.3, 7.2, 0.35,
                      size=14, bold=True))

    # Domain panels: no fill so connectors are never hidden behind them.
    shapes.append(box("pm", "", 4.0, 4.25, 7.5, 1.4, fillpat=0, line=AMBER,
                      linepat=2))
    shapes.append(box("ps", "", 4.0, 1.75, 7.5, 2.9, fillpat=0, line=TEAL,
                      linepat=2))
    shapes.append(txt("lm", "Domain mains 230 VAC", 1.55, 4.72, 2.4, 0.22,
                      color=AMBER, size=8.5, bold=True))
    shapes.append(txt("ls", "Domain SELV 5 V / 3.3 V", 1.55, 3.02, 2.6, 0.22,
                      color=TEAL, size=8.5, bold=True))

    mains = [
        ("m1", "Input AC", 0.8), ("m2", "Proteksi", 2.08), ("m3", "PSU board", 3.36),
        ("m4", "Relay", 4.64), ("m5", "Socket", 5.92), ("m6", "Beban", 7.2),
    ]
    for sid, text, x in mains:
        shapes.append(box(sid, text, x, 4.1, 1.0, 0.6, size=8.5))
    for (a, _, _), (b, _, _) in zip(mains, mains[1:]):
        connects.append(connect(a, b, DARK, 1.1))

    selv = [
        ("s1", "HLK-5M05", 0.85), ("s2", "5 V output", 2.35),
        ("s3", "PZEM-004T", 3.85), ("s4", "ESP32-S3", 5.35),
        ("s5", "Tombol & RGB", 6.85),
    ]
    for sid, text, x in selv:
        shapes.append(box(sid, text, x, 2.2, 1.25, 0.6, size=8.5))
    for a, b in [("s1", "s2"), ("s2", "s3"), ("s4", "s5")]:
        connects.append(connect(a, b, DARK, 1.1))

    shapes.append(box("b1", "Level shifter\n74HCT125", 3.85, 0.95, 1.35, 0.55,
                      size=7.8))
    shapes.append(box("b2", "Driver relay\nAO3400", 5.35, 0.95, 1.35, 0.55,
                      size=7.8))
    connects.append(connect("s3", "b1", TEAL, 1.0))
    connects.append(connect("b1", "s4", TEAL, 1.0))
    connects.append(connect("s4", "b2", TEAL, 1.0))

    return shapes, connects


def wiring_model():
    shapes = []
    connects = []

    shapes.append(txt("title", "Diagram Wiring Smart Plug", 4.5, 4.95, 6.0, 0.35,
                      size=14, bold=True))

    # Mains row.
    shapes.append(box("plug", "Plug\nL / N / PE", 0.95, 4.2, 1.1, 0.9, size=8.5))
    shapes.append(box("psu", "PSU board\nF1 / MOV / TCO", 2.85, 4.2, 1.6, 0.65,
                      size=8))
    shapes.append(box("relay", "Relay 2 kanal", 5.1, 4.2, 1.35, 0.65, size=8.5))
    shapes.append(box("socket", "Socket\nL / N / PE", 7.35, 4.2, 1.1, 0.9,
                      size=8.5))
    connects += [connect("plug", "psu", DARK, 1.1), connect("psu", "relay", DARK, 1.1),
                 connect("relay", "socket", DARK, 1.1)]
    shapes.append(txt("l1", "L / N", 1.78, 4.45, 0.55, 0.16, size=6.5))
    shapes.append(txt("l2", "L_LOAD", 4.04, 4.45, 0.75, 0.16, size=6))
    shapes.append(txt("l3", "L", 6.29, 4.45, 0.4, 0.16, size=6.5))

    # SELV row.
    shapes.append(box("hlk", "HLK-5M05", 0.95, 2.45, 1.1, 0.55, size=8))
    shapes.append(box("v5", "5 V output", 2.25, 2.45, 1.0, 0.55, size=8))
    shapes.append(box("pzem", "PZEM-004T", 3.75, 2.45, 1.25, 0.55, size=8))
    shapes.append(box("ls", "Level shifter", 5.1, 2.45, 1.05, 0.55, size=7.5))
    shapes.append(box("esp", "ESP32-S3", 6.55, 2.45, 1.05, 0.55, size=8))
    shapes.append(box("btn", "Tombol &\nRGB", 8.15, 2.45, 1.0, 0.55, size=7.5))
    connects += [connect("hlk", "v5", DARK, 1.0), connect("v5", "pzem", DARK, 1.0),
                 connect("pzem", "ls", TEAL, 1.0), connect("ls", "esp", TEAL, 1.0),
                 connect("btn", "esp", TEAL, 1.0)]

    # 230 V feed to the HLK and the CT tap on L_LOAD.
    connects.append(connect("psu", "hlk", DARK, 1.0))
    shapes.append(txt("lfeed", "230 V", 1.6, 3.3, 0.7, 0.16, size=6.5))

    shapes.append(box("ct", "CT 100 A", 3.75, 1.05, 1.25, 0.55, size=8))
    connects.append(connect("ct", "pzem", AMBER, 1.0, dash=True))
    shapes.append(txt("lct", "CT di L_LOAD", 4.55, 1.7, 1.35, 0.16, color=AMBER,
                      size=6))

    # ESP to driver; the driver feeds the relay coil.
    shapes.append(box("drv", "Driver relay\nke coil", 6.55, 1.05, 1.2, 0.6, size=7.5))
    connects.append(connect("esp", "drv", TEAL, 1.0))
    shapes.append(txt("lgpio", "GPIO", 6.75, 1.75, 0.55, 0.16, color=TEAL, size=6.5))

    shapes.append(txt("legend",
                      "Garis penuh: daya. Putus-putus: sensing/kontrol. "
                      "PE langsung plug-stud-socket, tanpa fuse atau relay.",
                      4.5, 0.35, 8.2, 0.2, color=DARK, size=7.5))
    return shapes, connects


def enclosure_model():
    shapes = []

    shapes.append(txt("title", "Tata Letak Skematik Enclosure 220 x 120 x 70 mm",
                      4.2, 4.85, 7.6, 0.35, size=13, bold=True))
    shapes.append(box("body", "", 4.0, 2.525, 6.8, 3.65, line=DARK, size=8))

    shapes.append(box("carrier", "Carrier SELV\n100 x 70 mm", 2.05, 2.45, 2.6, 2.0,
                      fill=SELV, line=TEAL, size=8))
    shapes.append(box("barrier", "", 3.55, 2.45, 0.08, 2.8, fill=TEAL, line=TEAL,
                      size=6))
    shapes.append(txt("lbarrier", "Barrier", 3.55, 0.9, 0.8, 0.18, color=TEAL, size=6.5))

    shapes.append(box("pzem", "PZEM\n37 x 80 mm", 4.25, 2.45, 1.0, 2.2,
                      fill=GREY, size=7.8))
    shapes.append(box("psu", "PSU board\n50 x 65 mm", 5.85, 1.95, 1.4, 1.9,
                      fill=MAINS, line=AMBER, size=7.8))
    shapes.append(box("shelf", "Relay shelf\n55 x 28 mm", 5.85, 3.35, 1.4, 0.7,
                      line=AMBER, linepat=2, size=7))
    shapes.append(box("socket", "Socket", 7.6, 2.45, 0.75, 1.5, size=6))
    shapes.append(box("pe", "PE", 4.55, 3.95, 0.55, 0.3, line=TEAL, size=6.5))
    shapes.append(box("gland", "Gland M16", 2.2, 4.15, 1.0, 0.3, line=TEAL, size=6.5))
    shapes.append(box("usb", "USB", 2.2, 0.9, 0.75, 0.3, line=AMBER, size=6.5))

    for index, (x, y) in enumerate([(0.85, 4.1), (7.15, 4.1), (0.85, 0.95),
                                    (7.15, 0.95)]):
        shapes.append(circle(f"sc{index}", x, y))

    shapes.append(txt("lselv", "Zona SELV", 2.05, 1.22, 0.9, 0.18, color=TEAL, size=6.5))
    shapes.append(txt("lback", "Belakang", 1.25, 4.5, 0.9, 0.2, size=7))
    shapes.append(txt("lfront", "Depan", 7.0, 0.5, 0.7, 0.2, size=7))
    shapes.append(txt("lnote", "Tampak atas, skematik, tidak berskala.", 4.2, 0.25,
                      3.4, 0.2, size=6.5))
    return shapes


async def main():
    env = dict(os.environ)
    env.update({
        "VISIO_MCP_ROOT": str(VISIO),
        "VISIO_APP_VISIBLE": "true",
        "VISIO_MCP_LOCAL_LOG_ENABLED": "true",
    })
    params = StdioServerParameters(
        command="dnx", args=["Microsoft.Visio.Mcp", "--prerelease"], env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            only = os.environ.get("VISIO_ONLY", "")
            for stem, size, builder in [
                ("02_Diagram_Blok_v10", (8.0, 5.6), block_model),
                ("03_Wiring_v7", (9.0, 5.9), wiring_model),
                ("04_Tata_Letak_Enclosure_Final3", (8.4, 5.2), enclosure_model),
            ]:
                if only and only not in stem:
                    continue
                diagram_id, page = await new_page(session, *size)
                built = builder()
                shapes, connects = built if isinstance(built, tuple) else (built, [])
                await draw(session, diagram_id, page, shapes, connects)
                await save_png(session, diagram_id, page, stem)


if __name__ == "__main__":
    asyncio.run(main())
