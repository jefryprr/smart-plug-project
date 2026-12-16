#!/usr/bin/env python3
"""Beginner-friendly schematic set for the smart plug.

Page 1: Mains power path (230 VAC)
Page 2: SELV control path (5 V / 3.3 V)
Page 3: Pinout and safety checklist

Source of truth: hardware/psu/netlist.csv, hardware/carrier/netlist.csv,
hardware/wiring/*.yaml, hardware/psu/README.md, hardware/carrier/README.md.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "hardware" / "schematic" / "system"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#1A202C"
MUTED = "#4A5568"
L_COL = "#8B4513"
N_COL = "#1F4E9C"
PE_COL = "#2E7D32"
P5_COL = "#C62828"
GND_COL = "#111111"
P33_COL = "#EF6C00"
SIG_COL = "#6A1B9A"
MAINS_FILL = "#FFF1F0"
MAINS_EDGE = "#D96C5F"
SELV_FILL = "#F0FBF4"
SELV_EDGE = "#4FA579"
ISO = "#C53030"


def rounded(ax, x, y, w, h, face, edge, lw=1.5, z=3, radius=0.07):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={radius}",
        facecolor=face, edgecolor=edge, linewidth=lw, zorder=z))


def card(ax, x, y, w, h, title, subtitle="", face="white", edge="#718096",
         title_size=10, sub_size=7, z=4):
    rounded(ax, x, y, w, h, face, edge, z=z)
    ax.text(x + w / 2, y + h - 0.12, title, ha="center", va="top",
            fontsize=title_size, fontweight="bold", color=INK, zorder=z + 1)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.33, subtitle, ha="center", va="center",
                fontsize=sub_size, color=MUTED, linespacing=1.25, zorder=z + 1)


def pin(ax, x, y, label, side="right", color=INK, size=6.8, bold=False):
    if side == "right":
        ax.text(x + 0.07, y, label, ha="left", va="center", fontsize=size,
                color=color, zorder=8, fontweight="bold" if bold else "normal")
    elif side == "left":
        ax.text(x - 0.07, y, label, ha="right", va="center", fontsize=size,
                color=color, zorder=8, fontweight="bold" if bold else "normal")
    elif side == "top":
        ax.text(x, y + 0.07, label, ha="center", va="bottom", fontsize=size,
                color=color, zorder=8, fontweight="bold" if bold else "normal")
    else:
        ax.text(x, y - 0.07, label, ha="center", va="top", fontsize=size,
                color=color, zorder=8, fontweight="bold" if bold else "normal")


def wire(ax, pts, color=INK, lw=1.8, ls="-", z=5, arrow=False):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, solid_capstyle="round", zorder=z)
    if arrow:
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                    shrinkA=0, shrinkB=0), zorder=z)


def dot(ax, x, y, color=INK, size=4.5, z=9):
    ax.plot(x, y, marker="o", markersize=size, color=color, zorder=z)


def netlabel(ax, x, y, text, color=INK, size=6.2):
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=color,
            bbox=dict(boxstyle="round,pad=0.20", facecolor="white",
                      edgecolor=color, linewidth=0.85), zorder=10)


def note(ax, x, y, text, size=7, color=MUTED, ha="left", va="center", box=False, weight="normal"):
    kw = {}
    if box:
        kw["bbox"] = dict(boxstyle="round,pad=0.25", facecolor="white",
                          edgecolor="#CBD5E0", linewidth=0.7, alpha=0.97)
    ax.text(x, y, text, ha=ha, va=va, fontsize=size, color=color,
            linespacing=1.3, zorder=12, fontweight=weight, **kw)


def fuse_symbol(ax, x, y, w=0.9, h=0.34, label="F1", sub="6.3 A"):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="white",
                           edgecolor=INK, lw=1.4, zorder=6))
    ax.plot([x - w / 2, x + w / 2], [y, y], color=INK, lw=1.2, zorder=7)
    ax.text(x, y + h / 2 + 0.08, label, ha="center", va="bottom",
            fontsize=8, fontweight="bold", zorder=8)
    ax.text(x, y - h / 2 - 0.08, sub, ha="center", va="top", fontsize=6.4,
            color=MUTED, zorder=8)


def mov_symbol(ax, x, y, w=0.9, h=0.5, label="MOV1", sub="10D271K"):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="white",
                           edgecolor=INK, lw=1.4, zorder=6))
    ax.plot([x - w * 0.25, x + w * 0.25], [y - h * 0.28, y + h * 0.28],
            color=INK, lw=1.2, zorder=7)
    ax.annotate("", xy=(x + w * 0.28, y + h * 0.30),
                xytext=(x + w * 0.08, y + h * 0.10),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1), zorder=7)
    ax.text(x, y + h / 2 + 0.08, label, ha="center", va="bottom",
            fontsize=8, fontweight="bold", zorder=8)
    ax.text(x, y - h / 2 - 0.08, sub, ha="center", va="top", fontsize=6.4,
            color=MUTED, zorder=8)


def tco_symbol(ax, x, y, w=1.0, h=0.36, label="TF1", sub="TCO 96 °C"):
    fuse_symbol(ax, x, y, w=w, h=h, label=label, sub=sub)
    ax.plot([x - w * 0.30, x + w * 0.30], [y + h * 0.09, y + h * 0.09],
            color=INK, lw=0.9, linestyle=(0, (2, 2)), zorder=7)


def page1():
    fig, ax = plt.subplots(figsize=(20, 12))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Rectangle((0.35, 5.0), 19.3, 5.9, facecolor=MAINS_FILL,
                           edgecolor=MAINS_EDGE, lw=1.2, zorder=0))
    ax.text(0.55, 10.65, "PAGE 1/4 — MAINS POWER PATH (230 VAC)",
            fontsize=10.5, fontweight="bold", color="#9B2C2C")
    ax.text(0.55, 11.55, "SMART PLUG ESP32-S3 — MAINS SCHEMATIC",
            fontsize=20, fontweight="bold", color=INK)
    ax.text(0.55, 11.2,
            "REV_D_CORE_ONLY  ·  L / N / PE  ·  fuse, MOV, TCO, relay, socket",
            fontsize=9.5, color=MUTED)
    rounded(ax, 15.8, 11.15, 3.7, 0.5, "#FFF5F5", "#E53E3E", lw=1.2, z=4)
    ax.text(17.65, 11.4, "NOT FOR USE / NOT FOR FABRICATION",
            ha="center", va="center", fontsize=7.2, color="#C53030",
            fontweight="bold", zorder=5)

    # ---- P1 ----
    card(ax, 0.7, 7.1, 2.0, 2.3, "P1", "PLUG 2P+E 16 A\nke stopkontak",
         "#FFF5F5", MAINS_EDGE, 10.5, 7.0)
    pin(ax, 2.55, 8.8, "L", "left", L_COL, 7.5, True)
    pin(ax, 2.55, 7.8, "N", "left", N_COL, 7.5, True)
    pin(ax, 2.55, 7.35, "PE", "left", PE_COL, 7.5, True)

    # ---- TB1 ----
    card(ax, 3.3, 7.1, 1.7, 2.3, "TB1", "INPUT L/N\nKF129-2P",
         "#FFF5F5", MAINS_EDGE, 9, 6.4)
    pin(ax, 3.45, 8.8, "2 L", "right", L_COL, 6.6, True)
    pin(ax, 3.45, 7.8, "1 N", "right", N_COL, 6.6, True)

    # ---- F1 / MOV1 / TF1 ----
    fuse_symbol(ax, 6.0, 8.8, 0.95, 0.38, "F1", "6.3 A / 250 V")
    mov_symbol(ax, 7.7, 7.35, 0.95, 0.50, "MOV1", "10D271K")
    tco_symbol(ax, 9.5, 8.8, 1.05, 0.40, "TF1", "TCO 96 °C")

    # ---- TB2 ----
    card(ax, 10.8, 7.1, 1.7, 2.3, "TB2", "OUTPUT L/N\nKF129-2P",
         "#FFF5F5", MAINS_EDGE, 9, 6.4)
    pin(ax, 10.95, 8.8, "2 L", "right", L_COL, 6.6, True)
    pin(ax, 10.95, 7.8, "1 N", "right", N_COL, 6.6, True)

    # ---- K1 ----
    card(ax, 13.3, 6.7, 3.2, 3.1, "K1  RELAY", "",
         "#FFF7F0", "#C05621", 10)
    ax.plot([13.55, 16.25], [8.15, 8.15], color=ISO, lw=1.1,
            linestyle=(0, (4, 3)), zorder=6)
    ax.text(14.9, 8.26, "module isolation", ha="center", va="bottom",
            fontsize=5.8, color=ISO, zorder=7)
    pin(ax, 13.45, 8.90, "COM1", "right", L_COL, 6.0, True)
    pin(ax, 13.45, 8.40, "COM2", "right", N_COL, 6.0, True)
    pin(ax, 16.35, 8.90, "NO1", "left", L_COL, 6.0, True)
    pin(ax, 16.35, 8.40, "NO2", "left", N_COL, 6.0, True)
    pin(ax, 13.45, 7.55, "VCC", "right", P5_COL, 5.8)
    pin(ax, 13.45, 7.25, "GND", "right", GND_COL, 5.8)
    pin(ax, 13.45, 6.95, "IN1/2", "right", SIG_COL, 5.8)
    ax.text(14.9, 6.35, "2× SPDT, driven together\n(not mechanically linked)",
            ha="center", va="top", fontsize=5.8, color="#7B341E", zorder=7)

    # ---- X1 ----
    card(ax, 17.1, 7.1, 2.0, 2.3, "X1", "SOCKET 2P+E 16 A\nke beban",
         "#FFF5F5", MAINS_EDGE, 10.5, 7.0)
    pin(ax, 17.25, 8.90, "L", "right", L_COL, 7.5, True)
    pin(ax, 17.25, 8.40, "N", "right", N_COL, 7.5, True)
    pin(ax, 17.25, 7.35, "PE", "right", PE_COL, 7.5, True)
    wire(ax, [(19.1, 8.3), (19.8, 8.3)], INK, 2.0, arrow=True)
    ax.text(19.35, 8.55, "LOAD", fontsize=7, fontweight="bold", ha="center")

    # L path
    wire(ax, [(2.7, 8.8), (3.3, 8.8)], L_COL, 2.4)
    wire(ax, [(5.0, 8.8), (5.52, 8.8)], L_COL, 2.4)
    wire(ax, [(6.48, 8.8), (7.7, 8.8)], L_COL, 2.4)
    wire(ax, [(7.7, 8.8), (8.97, 8.8)], L_COL, 2.4)
    wire(ax, [(10.03, 8.8), (10.8, 8.8)], L_COL, 2.4)
    wire(ax, [(12.5, 8.8), (13.0, 8.8), (13.0, 8.90), (13.3, 8.90)], L_COL, 2.4)
    wire(ax, [(16.5, 8.90), (17.1, 8.90)], L_COL, 2.4)
    wire(ax, [(16.5, 8.40), (17.1, 8.40)], N_COL, 2.4)
    dot(ax, 7.7, 8.8, L_COL)
    wire(ax, [(7.7, 8.8), (7.7, 7.60)], L_COL, 2.2)
    netlabel(ax, 9.0, 9.15, "L_FUSED", L_COL, 5.8)
    netlabel(ax, 11.65, 9.62, "L_LOAD", L_COL, 5.8)

    # N path
    wire(ax, [(2.7, 7.8), (3.3, 7.8)], N_COL, 2.4)
    wire(ax, [(5.0, 7.8), (5.2, 7.8), (5.2, 7.1), (11.2, 7.1)], N_COL, 2.4)
    wire(ax, [(11.2, 7.1), (11.2, 7.8)], N_COL, 1.8)
    wire(ax, [(7.7, 7.1), (7.7, 7.10)], N_COL, 2.0)
    dot(ax, 7.7, 7.1, N_COL)
    netlabel(ax, 9.6, 7.1, "N_MAINS", N_COL, 5.8)

    # TB2 N to K1 COM2 (separate from N bus)
    wire(ax, [(12.5, 7.8), (12.85, 7.8), (12.85, 8.40), (13.3, 8.40)], N_COL, 2.2)
    # TB2 L to K1 COM1 already done above

    # PE path
    wire(ax, [(2.7, 7.35), (2.7, 5.6), (7.2, 5.6)], PE_COL, 2.6)
    wire(ax, [(7.2, 5.6), (17.1, 5.6)], PE_COL, 2.6)
    wire(ax, [(17.1, 5.6), (17.1, 7.35)], PE_COL, 2.6)
    dot(ax, 7.2, 5.6, PE_COL, 6)
    ax.add_patch(Circle((7.2, 5.6), 0.15, facecolor="white", edgecolor=PE_COL,
                        lw=2, zorder=10))
    note(ax, 7.2, 5.33, "PE1 chassis stud\n(M4, tool access)", size=6.4,
         color=PE_COL, ha="center", va="top", weight="bold")
    note(ax, 12.2, 5.78, "PE direct: plug → stud → socket. Never fused / switched.",
         size=6.8, color=PE_COL, ha="center", va="bottom", weight="bold")

    # ---- HLK branch ----
    card(ax, 0.8, 1.2, 2.8, 3.2, "PS1  HLK-5M05",
         "230 VAC → 5 V / 1 A\ninternal isolation\nPENDING APPROVAL",
         "#FFE8D6", "#C05621", 9.5, 6.4)
    netlabel(ax, 1.3, 4.7, "L_LOAD", L_COL, 5.6)
    netlabel(ax, 2.6, 4.7, "N_MAINS", N_COL, 5.6)
    netlabel(ax, 1.5, 0.95, "+5V_PRE", P5_COL, 5.6)
    netlabel(ax, 2.8, 0.95, "GND", GND_COL, 5.6)
    ax.text(1.0, 4.05, "L_LOAD", fontsize=5.4, color=L_COL, ha="left", va="center", zorder=8)
    ax.text(2.7, 4.05, "N_MAINS", fontsize=5.4, color=N_COL, ha="right", va="center", zorder=8)
    ax.text(1.0, 1.45, "+5V_PRE", fontsize=5.4, color=P5_COL, ha="left", va="center", zorder=8)
    ax.text(2.7, 1.45, "GND", fontsize=5.4, color=GND_COL, ha="right", va="center", zorder=8)

    # ---- PZEM branch ----
    card(ax, 12.4, 1.2, 3.4, 3.2, "U2  PZEM-004T V4",
         "100 A meter\ninternal optocouplers\nTTL side = SELV",
         "#FFE8D6", "#C05621", 9.5, 6.4)
    netlabel(ax, 12.9, 4.7, "L_LOAD", L_COL, 5.6)
    netlabel(ax, 14.2, 4.7, "N_MAINS", N_COL, 5.6)
    netlabel(ax, 13.1, 0.95, "+5V", P5_COL, 5.6)
    netlabel(ax, 14.4, 0.95, "GND", GND_COL, 5.6)
    netlabel(ax, 15.6, 0.95, "TX/RX", SIG_COL, 5.6)
    ax.text(12.6, 4.05, "L", fontsize=5.4, color=L_COL, ha="left", va="center", zorder=8)
    ax.text(14.0, 4.05, "N", fontsize=5.4, color=N_COL, ha="center", va="center", zorder=8)
    ax.text(15.5, 4.05, "CT", fontsize=5.4, color=SIG_COL, ha="right", va="center", zorder=8)
    ax.text(12.6, 1.45, "+5V", fontsize=5.4, color=P5_COL, ha="left", va="center", zorder=8)
    ax.text(14.0, 1.45, "GND", fontsize=5.4, color=GND_COL, ha="center", va="center", zorder=8)
    ax.text(15.5, 1.45, "TX/RX", fontsize=5.4, color=SIG_COL, ha="right", va="center", zorder=8)
    note(ax, 13.0, 4.1, "CT1 clamps L only\n(see page 3)", size=5.6,
         color=SIG_COL, ha="left", va="top", weight="bold")

    # Visual boundary inside the two boundary devices.
    for x, y, w, h, name in [
        (0.8, 1.2, 2.8, 3.2, "HLK"),
        (12.4, 1.2, 3.4, 3.2, "PZEM"),
    ]:
        mid = y + h / 2
        ax.add_patch(Rectangle((x, mid), w, h / 2, facecolor="#FFE0E0",
                               edgecolor="none", alpha=0.28, zorder=4.6))
        ax.add_patch(Rectangle((x, y), w, h / 2, facecolor="#DFF5E5",
                               edgecolor="none", alpha=0.28, zorder=4.6))
        ax.plot([x + 0.10, x + w - 0.10], [mid, mid], color=ISO, lw=1.0,
                linestyle=(0, (3, 3)), zorder=6)
        ax.text(x + w + 0.06, y + h - 0.28, "MAINS", ha="left", va="top",
                fontsize=5.2, color="#9B2C2C", fontweight="bold", zorder=8)
        ax.text(x + w + 0.06, y + 0.12, "SELV", ha="left", va="bottom",
                fontsize=5.2, color="#276749", fontweight="bold", zorder=8)

    # notes
    ax.text(4.6, 4.0,
            "PROTECTION ORDER (L path):\n"
            "TB1 L -> F1 6.3 A -> node -> TF1 TCO 96 degC -> TB2 L\n"
            "MOV1 is across L-N (not in series). N: TB1 N -> TB2 N\n"
            "The TCO removes both the load and the HLK input.\n"
            "HLK/PZEM mains inputs use L_LOAD/N_MAINS from TB2.",
            fontsize=6.8, color="#7B341E", va="top", ha="left", linespacing=1.3,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFAF0",
                      edgecolor="#C05621", linewidth=0.9), zorder=15)

    ax.text(4.6, 2.3,
            "SAFETY NOTES\n"
            "• 230 VAC is lethal. Qualified personnel / lab only.\n"
            "• PE is not on the PSU board; it is a dedicated chassis stud.\n"
            "• Do not fit a 10 A fuse in the BLX-A holder.\n"
            "• MOV/TCO/terminal ratings are not certified by this drawing.\n"
            "• HLK internal isolation is a datasheet claim, not assembly certification.",
            fontsize=6.4, color="#742A2A", va="top", ha="left", linespacing=1.3,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF5F5",
                      edgecolor="#E53E3E", linewidth=0.9), zorder=15)

    # legend
    legend_y = 0.45
    items = [(L_COL, "L (fase)"), (N_COL, "N (netral)"), (PE_COL, "PE (arde)"),
             (P5_COL, "+5 V"), (GND_COL, "GND"), (SIG_COL, "sinyal"),
             (ISO, "isolation barrier")]
    x = 0.5
    for col, label in items:
        ax.plot([x, x + 0.3], [legend_y, legend_y], color=col,
                lw=3 if col != ISO else 1.5,
                linestyle="-" if col != ISO else (0, (4, 3)))
        ax.text(x + 0.4, legend_y, label, fontsize=6.2, va="center", color=INK)
        x += 1.85
    ax.text(13.8, legend_y, "Same net label = connected", fontsize=6.2,
            color=MUTED, va="center", style="italic")
    ax.text(0.5, 0.15,
            "Status: ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED. "
            "Do not energize from mains without engineer review and lab tests.",
            fontsize=6.6, color="#C53030", va="center", ha="left", fontweight="bold")

    fig.savefig(OUT / "page1_mains.png", dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT / "page1_mains.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def page2():
    fig, ax = plt.subplots(figsize=(20, 12))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Rectangle((0.35, 0.9), 19.3, 10.1, facecolor=SELV_FILL,
                           edgecolor=SELV_EDGE, lw=1.2, zorder=0))
    ax.text(0.55, 10.65, "PAGE 2/3 — SELV CONTROL PATH (5 V / 3.3 V)",
            fontsize=10.5, fontweight="bold", color="#276749")
    ax.text(0.55, 11.55, "SMART PLUG ESP32-S3 — CONTROL SCHEMATIC",
            fontsize=20, fontweight="bold", color=INK)
    ax.text(0.55, 11.2,
            "REV_D_CORE_ONLY  ·  ESP32, PZEM UART, relay driver, button, 5 V outputs",
            fontsize=9.5, color=MUTED)
    rounded(ax, 15.8, 11.15, 3.7, 0.5, "#FFF5F5", "#E53E3E", lw=1.2, z=4)
    ax.text(17.65, 11.4, "NOT FOR USE / NOT FOR FABRICATION",
            ha="center", va="center", fontsize=7.2, color="#C53030",
            fontweight="bold", zorder=5)

    # top row
    card(ax, 0.8, 8.4, 3.6, 2.1, "5 V INPUT",
         "from HLK PS1\n+5V_PRE / GND\n(page 1)",
         "#FFE8D6", "#C05621", 9.5, 6.6)
    pin(ax, 4.4, 9.45, " +5V_PRE", "right", P5_COL, 6.0, True)
    pin(ax, 4.4, 8.85, " GND", "right", GND_COL, 6.0, True)

    card(ax, 4.9, 8.4, 3.5, 2.1, "5 V PROTECTION",
         "F2 1 A PTC\nD1 SMBJ5.0A\nC1 100 µF · C2 100 nF",
         "#E8F3FF", "#2B6CB0", 9.0, 6.2)
    pin(ax, 8.4, 9.45, " +5V", "right", P5_COL, 6.0, True)
    pin(ax, 8.4, 8.85, " GND", "right", GND_COL, 6.0, True)

    card(ax, 9.0, 8.4, 3.2, 2.1, "5 V OUTPUTS",
         "J5 carrier · J6 relay\nJ7 PZEM\n2-pin JST-XH",
         "#EAF8EF", "#2F855A", 9.0, 6.2)
    pin(ax, 9.0, 9.45, " +5V", "left", P5_COL, 6.0, True)
    pin(ax, 9.0, 8.85, " GND", "left", GND_COL, 6.0, True)

    wire(ax, [(4.4, 9.45), (4.9, 9.45)], P5_COL, 2.2, arrow=True)
    wire(ax, [(4.4, 8.85), (4.9, 8.85)], GND_COL, 2.2, arrow=True)
    wire(ax, [(8.4, 9.45), (9.0, 9.45)], P5_COL, 2.2, arrow=True)
    wire(ax, [(8.4, 8.85), (9.0, 8.85)], GND_COL, 2.2, arrow=True)

    # carrier
    card(ax, 0.8, 1.7, 11.2, 6.2, "CARRIER  (SELV ONLY)",
         "", "#E8F4FF", "#2B6CB0", 10.5, 6.4)
    note(ax, 1.05, 7.55,
         "Never connect mains to this board. 5 V input from J5; JP1 must be bridged for PSU operation.",
         size=6.2, color="#2B6CB0", ha="left", va="center", weight="bold")

    card(ax, 1.1, 6.2, 3.4, 0.9, "J8  +5V_IN / GND", "", "#FFFFFF", "#90C4E8", 7.2, 5.4)
    note(ax, 1.2, 6.45, "JP1: bridge = PSU  |  open = USB service", size=5.8, color=MUTED)

    card(ax, 1.1, 3.9, 3.3, 2.0, "U1  ESP32-S3", "", "#FFFFFF", "#90C4E8", 9.0, 6.0)
    ax.text(1.3, 5.55, "3V3   GPIO4   GPIO5\nGPIO17  GPIO18\n5V     GND", fontsize=6.2,
            color=INK, va="top", ha="left", linespacing=1.4, zorder=8)
    ax.text(1.3, 4.35, "DevKitC-1, two 1x22\n22.86 mm rows", fontsize=5.8,
            color=MUTED, va="top", ha="left", zorder=8)

    card(ax, 1.1, 2.2, 2.1, 1.2, "SW1  BUTTON", "GPIO5 → GND\nR8 10k pull-up",
         "#FFFFFF", "#9AE6B4", 7.2, 5.4)
    note(ax, 3.35, 2.6, "J6 → panel button\n(2-pin)", size=5.8, color=MUTED)

    card(ax, 5.0, 4.9, 2.8, 1.6, "U9  74HCT125", "gate 1 only\nunused inputs → GND",
         "#FFFFFF", "#D6BCFA", 8.8, 5.8)
    pin(ax, 5.0, 5.95, "2 A", "right", SIG_COL, 5.8)
    pin(ax, 7.8, 5.95, "3 Y", "left", SIG_COL, 5.8)
    pin(ax, 5.0, 5.35, "14 VCC", "right", P5_COL, 5.6)
    pin(ax, 5.0, 5.05, "7 GND", "right", GND_COL, 5.6)

    card(ax, 5.0, 3.2, 2.8, 1.4, "R4 / R5 DIVIDER", "10k series\n20k to GND\n5 V → 3.3 V",
         "#FFFFFF", "#F6AD55", 8.2, 5.6)

    card(ax, 8.3, 3.2, 2.6, 1.4, "Q1  AO3400", "R1 1k gate\nR2 100k pulldown\nC4 100nF",
         "#FFFFFF", "#F6AD55", 8.2, 5.6)

    card(ax, 8.3, 5.5, 2.6, 1.3, "J2  PZEM TTL", "1 NC · 2 RX\n3 TX · 4 GND*",
         "#F3E5F5", "#6A1B9A", 7.4, 5.2)
    card(ax, 8.3, 2.0, 2.6, 1.0, "J3  RELAY", "1 NC · 2 GND*\n3/4 IN tied",
         "#F3E5F5", "#6A1B9A", 7.2, 5.0)

    wire(ax, [(4.4, 5.75), (5.0, 5.95)], SIG_COL, 1.6, arrow=True)
    note(ax, 4.45, 6.05, "GPIO17", size=5.4, color=SIG_COL)
    wire(ax, [(7.8, 5.95), (8.3, 5.95)], SIG_COL, 1.6, arrow=True)
    note(ax, 8.05, 6.1, "PZEM_RX_5V", size=5.2, color=SIG_COL)
    wire(ax, [(8.3, 5.65), (7.8, 5.65)], SIG_COL, 1.6, arrow=True)
    note(ax, 8.0, 5.45, "PZEM_TX_5V", size=5.2, color=SIG_COL)
    wire(ax, [(7.8, 5.65), (7.0, 4.6), (5.0, 3.8)], SIG_COL, 1.4, arrow=True)
    note(ax, 6.1, 4.25, "R4/R5 → GPIO18", size=5.2, color=SIG_COL)

    wire(ax, [(4.4, 4.9), (8.3, 3.9)], SIG_COL, 1.6, arrow=True)
    note(ax, 6.2, 4.55, "GPIO4 → R1", size=5.4, color=SIG_COL)

    wire(ax, [(3.2, 4.4), (3.2, 3.4)], P33_COL, 1.4, arrow=True)
    note(ax, 3.3, 4.05, "3V3", size=5.2, color=P33_COL)
    wire(ax, [(4.4, 4.4), (4.4, 3.4)], SIG_COL, 1.4, arrow=True)
    note(ax, 4.5, 4.05, "GPIO5", size=5.2, color=SIG_COL)

    wire(ax, [(6.9, 8.4), (6.9, 7.1)], P5_COL, 2.0, arrow=True)
    wire(ax, [(7.2, 8.4), (7.2, 7.1)], GND_COL, 2.0, arrow=True)
    note(ax, 7.35, 7.6, "+5V / GND\nfrom J5", size=5.4, color=P5_COL)

    # right blocks
    card(ax, 12.5, 7.6, 4.0, 3.0, "PZEM UART  (U2 TTL side)",
         "J2: 1 NC · 2 RX · 3 TX · 4 GND*\n5 V / GND from J7 (not J2)\n"
         "TX 5 V → R4/R5 → GPIO18\nGPIO17 → U9 → RX 5 V\n"
         "Internal optocouplers = isolation",
         "#F3E5F5", "#6A1B9A", 9.0, 5.8)
    note(ax, 12.7, 7.85, "*GND pin is spare; do not double-connect.", size=5.2, color=MUTED)

    card(ax, 12.5, 3.3, 4.0, 2.8, "RELAY CONTROL  (K1)",
         "J3: 1 NC · 2 GND* · 3/4 IN\nJ6: VCC/GND to K1\n"
         "Q1 pulls both IN low\nactive-LOW; not mechanically linked\n"
         "contacts L/N → page 1",
         "#FFF7F0", "#C05621", 9.0, 5.6)
    note(ax, 12.7, 3.55, "*GND pin is spare; relay GND from J6.", size=5.2, color=MUTED)

    wire(ax, [(10.9, 6.15), (12.5, 8.3)], SIG_COL, 1.4, arrow=True)
    note(ax, 11.35, 7.35, "TX/RX", size=5.4, color=SIG_COL)
    wire(ax, [(10.9, 2.6), (12.5, 4.3)], SIG_COL, 1.4, arrow=True)
    note(ax, 11.35, 3.45, "RELAY_IN", size=5.4, color=SIG_COL)
    wire(ax, [(3.2, 2.2), (12.5, 2.2)], SIG_COL, 1.4, arrow=True)
    note(ax, 7.4, 2.3, "BUTTON → J6", size=5.4, color=SIG_COL)

    ax.text(0.5, 1.35,
            "JP1: bridge for PSU operation; open before connecting USB service power.\n"
            "Do not connect USB while mains is energized. PZEM 5 V comes from PSU J7; "
            "relay 5 V comes from PSU J6.",
            fontsize=6.4, color="#742A2A", va="top", ha="left", linespacing=1.3,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF5F5",
                      edgecolor="#E53E3E", linewidth=0.9), zorder=15)

    ax.text(0.5, 0.35,
            "Status: ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED. "
            "SELV only; no mains on this page.",
            fontsize=6.6, color="#C53030", va="center", ha="left", fontweight="bold")

    fig.savefig(OUT / "page2_selv.png", dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT / "page2_selv.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    page1()
    page2()
    print("wrote page1_mains.png/svg and page2_selv.png/svg")