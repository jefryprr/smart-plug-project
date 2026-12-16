#!/usr/bin/env python3
"""Build the final monochrome Visio figures for the coursework documents.

Style: black line art on white, no fills, no in-figure title (the DOCX caption
carries the title), uniform strokes, dashed lines only for secondary paths.
"""
from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path.cwd()
VISIO = ROOT / "LAPORAN MATA KULIAH" / "VISIO"
VISIO.mkdir(parents=True, exist_ok=True)

BLACK = "#000000"
WHITE = "#FFFFFF"


def payload(result) -> str:
    for item in result.content:
        if hasattr(item, "text"):
            return item.text
    return str(result)


def fmt(lw=1.0, size=9, bold=False, linepat=1, fillpat=1, arrow=0, fill=WHITE):
    data = {
        "FillForegnd": fill,
        "FillPattern": fillpat,
        "LineColor": BLACK,
        "LineWeight": lw,
        "CharColor": BLACK,
        "CharSize": size,
        "EndArrow": arrow,
        "BeginArrow": 0,
    }
    if bold:
        data["CharStyle"] = 1
    if linepat != 1:
        data["LinePattern"] = linepat
    return data


def box(sid, text, x, y, w, h, master="BLOCK_M.VSSX!Box", lw=1.0, size=9,
        linepat=1, fillpat=1, bold=False, fill=WHITE):
    return {
        "ID": sid, "NameU": master, "Text": text,
        "PinX": x, "PinY": y, "Width": w, "Height": h,
        "Formatting": fmt(lw=lw, size=size, linepat=linepat, fillpat=fillpat,
                          bold=bold, fill=fill),
    }


def txt(sid, text, x, y, w, h, size=8, bold=False):
    return {
        "ID": sid, "NameU": "BASIC_M.VSSX!Rectangle", "Text": text,
        "PinX": x, "PinY": y, "Width": w, "Height": h,
        "Formatting": fmt(fillpat=0, linepat=0, size=size, bold=bold),
    }


def circle(sid, x, y, d=0.12):
    return {
        "ID": sid, "NameU": "BASIC_M.VSSX!Circle", "Text": "",
        "PinX": x, "PinY": y, "Width": d, "Height": d,
        "Formatting": {"FillForegnd": BLACK, "FillPattern": 1, "LinePattern": 0},
    }


def connect(source, target, lw=0.75, dash=False, arrow=13):
    data = {"LineColor": BLACK, "LineWeight": lw, "EndArrow": arrow,
            "BeginArrow": 0}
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
        "options": {"widthIn": width, "heightIn": height,
                    "orientation": "Landscape"},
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
    print(f"saved {vsdx.name} and {png.name}")


def flow_model():
    shapes = []
    connects = []
    steps = [
        ("s1", "Studi kebutuhan dan batasan", "BASFLO_M.VSSX!Start/End"),
        ("s2", "Perancangan arsitektur", "BASFLO_M.VSSX!Process"),
        ("s3", "Desain schematic dan PCB", "BASFLO_M.VSSX!Process"),
        ("s4", "Desain enclosure 3D", "BASFLO_M.VSSX!Process"),
        ("s5", "Implementasi firmware", "BASFLO_M.VSSX!Process"),
        ("s6", "Perakitan prototipe", "BASFLO_M.VSSX!Process"),
        ("s7", "Pengujian alat", "BASFLO_M.VSSX!Process"),
        ("s8", "Evaluasi dan laporan", "BASFLO_M.VSSX!Start/End"),
    ]
    top = [0.95, 2.7, 4.45, 6.2]
    bottom = [6.2, 4.45, 2.7, 0.95]
    for index, (sid, text, master) in enumerate(steps):
        x = top[index] if index < 4 else bottom[index - 4]
        y = 2.05 if index < 4 else 0.85
        shapes.append(box(sid, text, x, y, 1.55, 0.65, master=master, size=8.5))
    for a, b in [("s1", "s2"), ("s2", "s3"), ("s3", "s4"), ("s5", "s6"),
                 ("s6", "s7"), ("s7", "s8"), ("s4", "s5")]:
        connects.append(connect(a, b))
    return shapes, connects


def block_model():
    shapes = []
    connects = []

    shapes.append(box("pm", "", 4.0, 4.25, 7.5, 1.4, lw=0.75, linepat=2,
                      fillpat=0))
    shapes.append(box("ps", "", 4.0, 1.75, 7.5, 2.9, lw=0.75, linepat=2,
                      fillpat=0))
    shapes.append(txt("lm", "Domain mains 230 VAC", 1.6, 4.72, 2.5, 0.22,
                      size=8.5, bold=True))
    shapes.append(txt("ls", "Domain SELV 5 V / 3.3 V", 1.7, 3.02, 2.7, 0.22,
                      size=8.5, bold=True))

    mains = [
        ("m1", "Input AC", 0.8), ("m2", "Proteksi", 2.08), ("m3", "PSU board", 3.36),
        ("m4", "Relay", 4.64), ("m5", "Socket", 5.92), ("m6", "Beban", 7.2),
    ]
    for sid, text, x in mains:
        shapes.append(box(sid, text, x, 4.1, 1.0, 0.6, size=9.5))
    for (a, _, _), (b, _, _) in zip(mains, mains[1:]):
        connects.append(connect(a, b))

    selv = [
        ("s1", "HLK-5M05", 0.85), ("s2", "5 V output", 2.35),
        ("s3", "PZEM-004T", 3.85), ("s4", "ESP32-S3", 5.35),
        ("s5", "Tombol & RGB", 6.85),
    ]
    for sid, text, x in selv:
        shapes.append(box(sid, text, x, 2.2, 1.25, 0.6, size=9.5))
    for a, b in [("s1", "s2"), ("s2", "s3"), ("s5", "s4")]:
        connects.append(connect(a, b))

    shapes.append(box("b1", "Level shifter\n74HCT125", 3.85, 0.95, 1.35, 0.55,
                      size=8.5))
    shapes.append(box("b2", "Driver relay\nAO3400", 5.35, 0.95, 1.35, 0.55,
                      size=8.5))
    connects.append(connect("s3", "b1"))
    connects.append(connect("b1", "s4"))
    connects.append(connect("s4", "b2"))
    return shapes, connects


def wiring_model():
    shapes = []
    connects = []

    shapes.append(box("plug", "Plug\nL / N / PE", 0.95, 4.2, 1.1, 0.9, size=9.5))
    shapes.append(box("psu", "PSU board\nF1 / MOV / TCO", 2.85, 4.2, 1.6, 0.65,
                      size=9))
    shapes.append(box("relay", "Relay 2 kanal", 5.1, 4.2, 1.35, 0.65, size=9.5))
    shapes.append(box("socket", "Socket\nL / N / PE", 7.35, 4.2, 1.1, 0.9,
                      size=9.5))
    connects += [connect("plug", "psu"), connect("psu", "relay"),
                 connect("relay", "socket")]
    shapes.append(txt("l1", "L / N", 1.78, 4.45, 0.55, 0.16, size=7.5))
    shapes.append(txt("l2", "L_LOAD", 4.04, 4.45, 0.75, 0.16, size=7.5))
    shapes.append(txt("l3", "L", 6.29, 4.45, 0.4, 0.16, size=7.5))

    shapes.append(box("hlk", "HLK-5M05", 0.95, 2.45, 1.1, 0.55, size=9.5))
    shapes.append(box("v5", "5 V output", 2.25, 2.45, 1.0, 0.55, size=9.5))
    shapes.append(box("pzem", "PZEM-004T", 3.75, 2.45, 1.25, 0.55, size=9.5))
    shapes.append(box("ls", "Level shifter", 5.1, 2.45, 1.05, 0.55, size=9))
    shapes.append(box("esp", "ESP32-S3", 6.55, 2.45, 1.05, 0.55, size=9.5))
    shapes.append(box("btn", "Tombol &\nRGB", 8.15, 2.45, 1.0, 0.55, size=9))
    connects += [connect("hlk", "v5"), connect("v5", "pzem"),
                 connect("pzem", "ls"), connect("ls", "esp"),
                 connect("btn", "esp")]

    connects.append(connect("psu", "hlk"))
    shapes.append(txt("lfeed", "230 V", 1.6, 3.3, 0.7, 0.16, size=7.5))

    shapes.append(box("ct", "CT 100 A", 3.75, 1.05, 1.25, 0.55, size=9.5))
    connects.append(connect("ct", "pzem", dash=True))
    shapes.append(txt("lct", "CT di L_LOAD", 4.55, 1.7, 1.35, 0.16, size=7.5))

    shapes.append(box("drv", "Driver relay\nke coil", 6.55, 1.05, 1.2, 0.6,
                      size=9))
    connects.append(connect("esp", "drv"))
    shapes.append(txt("lgpio", "GPIO", 6.75, 1.75, 0.55, 0.16, size=7.5))

    shapes.append(txt("legend",
                      "Garis penuh: daya. Putus-putus: sensing/kontrol. "
                      "PE langsung plug-stud-socket, tanpa fuse atau relay.",
                      4.5, 0.35, 8.2, 0.2, size=8.5))
    return shapes, connects


def enclosure_model():
    shapes = []

    shapes.append(box("body", "", 4.0, 2.5, 6.8, 3.65, lw=1.25, size=8))
    shapes.append(box("carrier", "Carrier SELV\n100 x 70 mm", 2.05, 2.45, 2.6,
                      2.0, size=9))
    shapes.append(box("barrier", "", 3.55, 2.45, 0.08, 2.8, fillpat=1,
                      lw=0.75, fill=BLACK))
    shapes.append(txt("lbarrier", "Barrier", 3.55, 0.9, 0.8, 0.18, size=7.5))
    shapes.append(box("pzem", "PZEM\n37 x 80 mm", 4.25, 2.45, 1.0, 2.2, size=8.5))
    shapes.append(box("psu", "PSU board\n50 x 65 mm", 5.85, 1.95, 1.4, 1.9,
                      size=8.5))
    shapes.append(box("shelf", "Relay shelf\n55 x 28 mm", 5.85, 3.35, 1.4, 0.7,
                      size=7.5, linepat=2))
    shapes.append(box("socket", "Socket", 7.6, 2.45, 0.75, 1.5, size=7.5))
    shapes.append(box("pe", "PE", 4.55, 3.95, 0.55, 0.3, size=7.5))
    shapes.append(box("gland", "Gland M16", 2.2, 4.15, 1.0, 0.3, size=7.5))
    shapes.append(box("usb", "USB", 2.2, 0.9, 0.75, 0.3, size=7.5))

    for index, (x, y) in enumerate([(0.85, 4.1), (7.15, 4.1), (0.85, 0.95),
                                    (7.15, 0.95)]):
        shapes.append(circle(f"sc{index}", x, y))

    shapes.append(txt("lselv", "Zona SELV", 2.05, 1.22, 1.0, 0.18, size=7.5))
    shapes.append(txt("lmains", "Zona mains", 5.85, 0.85, 1.1, 0.18, size=7.5))
    shapes.append(txt("lback", "Belakang", 1.25, 4.55, 0.9, 0.2, size=8))
    shapes.append(txt("lfront", "Depan", 7.0, 0.5, 0.7, 0.2, size=8))
    shapes.append(txt("lnote", "Tampak atas, skematik, tidak berskala.", 4.2,
                      0.25, 3.4, 0.2, size=7.5))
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
                ("01_Flowchart_Mono3", (7.2, 3.0), flow_model),
                ("02_Diagram_Blok_Mono2", (8.0, 5.1), block_model),
                ("03_Wiring_Mono2", (9.0, 5.0), wiring_model),
                ("04_Enclosure_Mono3", (8.4, 4.8), enclosure_model),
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
