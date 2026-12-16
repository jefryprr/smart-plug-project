#!/usr/bin/env python3
"""Beginner-friendly schematics for the smart plug.

Page 1: Mains power path (230 VAC)
Page 2: SELV control path (5 V / 3.3 V)
Page 3: Connector pinout and safety checklist

Source of truth:
- hardware/psu/netlist.csv
- hardware/carrier/netlist.csv
- hardware/wiring/main_harness.yaml
- hardware/wiring/metering_harness.yaml
- hardware/psu/README.md
- hardware/carrier/README.md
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
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={radius}",
        facecolor=face, edgecolor=edge, linewidth=lw, zorder=z,
    ))


def card(ax, x, y, w, h, title, subtitle="", face="white", edge="#718096",
         title_size=10, sub_size=7, z=4):
    rounded(ax, x, y, w, h, face, edge, z=z)
    ax.text(x + w / 2, y + h - 0.12, title, ha="center", va="top",
            fontsize=title_size, fontweight="bold", color=INK, zorder=z + 1)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.33, subtitle, ha="center", va="center",
                fontsize=sub_size, color=MUTED, linespacing=1.25, zorder=z + 1)


def pin(ax, x, y, label, side="right", color=INK, size=6.6, bold=False):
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
    ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, solid_capstyle="round",
            zorder=z)
    if arrow:
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                    shrinkA=0, shrinkB=0), zorder=z)


def dot(ax, x, y, color=INK, size=4.5, z=9):
    ax.plot(x, y, marker="o", markersize=size, color=color, zorder=z)


def netlabel(ax, x, y, text, color=INK, size=6.2, ha="center"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
            bbox=dict(boxstyle="round,pad=0.20", facecolor="white",
                      edgecolor=color, linewidth=0.85), zorder=10)


def note(ax, x, y, text, size=7, color=MUTED, ha="left", va="center",
         weight="normal", box=False):
    kw = {}
    if box:
        kw["bbox"] = dict(boxstyle="round,pad=0.25", facecolor="white",
                          edgecolor="#CBD5E0", linewidth=0.7, alpha=0.97)
    ax.text(x, y, text, ha=ha, va=va, fontsize=size, color=color,
            fontweight=weight, linespacing=1.3, zorder=12, **kw)


def fuse_symbol(ax, x, y, w=0.9, h=0.34, label="F1", sub="6.3 A"):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="white",
                           edgecolor=INK, lw=1.4, zorder=6))
    ax.plot([x - w / 2, x + w / 2], [y, y], color=INK, lw=1.2, zorder=7)
    ax.text(x, y + h / 2 + 0.09, label, ha="center", va="bottom",
            fontsize=8, fontweight="bold", zorder=8)
    ax.text(x, y - h / 2 - 0.09, sub, ha="center", va="top", fontsize=6.5,
            color=MUTED, zorder=8)


def mov_symbol(ax, x, y, w=0.9, h=0.5, label="MOV1", sub="10D271K"):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="white",
                           edgecolor=INK, lw=1.4, zorder=6))
    ax.plot([x - w * 0.25, x + w * 0.25], [y - h * 0.28, y + h * 0.28],
            color=INK, lw=1.2, zorder=7)
    ax.annotate("", xy=(x + w * 0.28, y + h * 0.30),
                xytext=(x + w * 0.08, y + h * 0.10),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1), zorder=7)
    ax.text(x, y + h / 2 + 0.09, label, ha="center", va="bottom",
            fontsize=8, fontweight="bold", zorder=8)
    ax.text(x, y - h / 2 - 0.09, sub, ha="center", va="top", fontsize=6.5,
            color=MUTED, zorder=8)


def tco_symbol(ax, x, y, w=1.0, h=0.36, label="TF1", sub="TCO 96 °C"):
    fuse_symbol(ax, x, y, w=w, h=h, label=label, sub=sub)
    ax.plot([x - w * 0.30, x + w * 0.30], [y + h * 0.09, y + h * 0.09],
            color=INK, lw=0.9, linestyle=(0, (2, 2)), zorder=7)


def page_mains():
    fig, ax = plt.subplots(figsize=(20, 12))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Rectangle((0.35, 5.0), 19.3, 5.9, facecolor=MAINS_FILL,
                           edgecolor=MAINS_EDGE, lw=1.2, zorder=0))
    ax.text(0.55, 10.65, "PAGE 1/3 — MAINS POWER PATH (230 VAC)",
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

    # P1
    card(ax, 0.7, 7.1, 2.1, 2.3, "P1", "PLUG 2P+E 16 A\nke stopkontak",
         "#FFF5F5", MAINS_EDGE, 10.5, 7.0)
    pin(ax, 2.8, 8.55, "L", "right", L_COL, 8, True)
    pin(ax, 2.8, 7.85, "N", "right", N_COL, 8, True)
    pin(ax, 2.8, 7.25, "PE", "right", PE_COL, 8, True)

    # TB1
    card(ax, 3.4, 7.1, 1.8, 2.3, "TB1", "INPUT L/N\nKF129-2P",
         "#FFF5F5", MAINS_EDGE, 9, 6.4)
    pin(ax, 3.4, 8.55, "2 L", "left", L_COL, 6.8, True)
    pin(ax, 3.4, 7.85, "1 N", "left", N_COL, 6.8, True)

    # F1
    fuse_symbol(ax, 5.9, 8.55, 0.95, 0.38, "F1", "6.3 A / 250 V")
    # MOV1
    mov_symbol(ax, 7.7, 7.35, 0.95, 0.50, "MOV1", "10D271K")
    # TF1
    tco_symbol(ax, 9.5, 8.55, 1.05, 0.40, "TF1", "TCO 96 °C")
    # TB2
    card(ax, 11.2, 7.1, 1.8, 2.3, "TB2", "OUTPUT L/N\nKF129-2P",
         "#FFF5F5", MAINS_EDGE, 9, 6.4)
    pin(ax, 11.2, 8.55, "2 L", "left", L_COL, 6.8, True)
    pin(ax, 11.2, 7.85, "1 N", "left", N_COL, 6.8, True)

    # K1
    card(ax, 13.6, 6.7, 2.9, 3.1, "K1  RELAY",
         "2 independent SPDT\ncontacts: L + N\ncontrol: SELV",
         "#FFF7F0", "#C05621", 10, 6.4)
    ax.plot([13.85, 16.25], [7.95, 7.95], color=ISO, lw=1.2,
            linestyle=(0, (4, 3)), zorder=6)
    ax.text(15.05, 8.07, "module isolation", ha="center", va="bottom",
            fontsize=5.9, color=ISO, zorder=7)
    pin(ax, 13.6, 9.15, "COM1", "left", L_COL, 6.4, True)
    pin(ax, 13.6, 8.65, "COM2", "left", N_COL, 6.4, True)
    pin(ax, 16.5, 9.15, "NO1", "right", L_COL, 6.4, True)
    pin(ax, 16.5, 8.65, "NO2", "right", N_COL, 6.4, True)
    pin(ax, 13.6, 7.45, "VCC", "left", P5_COL, 6.0)
    pin(ax, 13.6, 7.15, "GND", "left", GND_COL, 6.0)
    pin(ax, 13.6, 6.85, "IN1/2", "left", SIG_COL, 6.0)
    ax.text(16.3, 7.25, "coil/control\n= SELV", ha="right", va="center",
            fontsize=5.9, color="#276749", zorder=7)
    ax.text(16.3, 9.45, "contacts\n= MAINS", ha="right", va="center",
            fontsize=5.9, color="#9B2C2C", zorder=7)

    # X1
    card(ax, 17.1, 7.1, 2.0, 2.3, "X1", "SOCKET 2P+E 16 A\nke beban",
         "#FFF5F5", MAINS_EDGE, 10.5, 7.0)
    pin(ax, 17.1, 8.55, "L", "left", L_COL, 8, True)
    pin(ax, 17.1, 7.85, "N", "left", N_COL, 8, True)
    pin(ax, 17.1, 7.25, "PE", "left", PE_COL, 8, True)
    wire(ax, [(19.1, 8.2), (19.8, 8.2)], INK, 2.0, arrow=True)
    ax.text(19.35, 8.45, "LOAD", fontsize=7, fontweight="bold", ha="center")

    # L path
    wire(ax, [(2.8, 8.55), (3.4, 8.55)], L_COL, 2.4)
    wire(ax, [(5.2, 8.55), (5.42, 8.55)], L_COL, 2.4)
    wire(ax, [(6.38, 8.55), (7.7, 8.55)], L_COL, 2.4)
    wire(ax, [(7.7, 8.55), (8.98, 8.55)], L_COL, 2.4)
    wire(ax, [(10.03, 8.55), (11.2, 8.55)], L_COL, 2.4)
    wire(ax, [(13.0, 8.55), (13.6, 8.55)], L_COL, 2.4)
    wire(ax, [(16.5, 8.55), (17.1, 8.55)], L_COL, 2.4)
    dot(ax, 7.7, 8.55, L_COL)
    wire(ax, [(7.7, 8.55), (7.7, 7.60)], L_COL, 2.2)
    netlabel(ax, 9.0, 8.9, "L_FUSED", L_COL, 5.8)
    netlabel(ax, 12.2, 8.9, "L_LOAD", L_COL, 5.8)

    # N path
    wire(ax, [(2.8, 7.85), (3.4, 7.85)], N_COL, 2.4)
    wire(ax, [(5.2, 7.85), (5.35, 7.85), (5.35, 7.1), (11.2, 7.1)], N_COL, 2.4)
    wire(ax, [(11.2, 7.85), (11.2, 7.1)], N_COL, 1.8)
    wire(ax, [(7.7, 7.10), (7.7, 7.1)], N_COL, 2.0)
    dot(ax, 7.7, 7.1, N_COL)
    wire(ax, [(11.2, 7.1), (13.6, 7.1)], N_COL, 2.4)
    wire(ax, [(13.6, 7.85), (13.6, 7.1)], N_COL, 2.2)
    wire(ax, [(16.5, 7.85), (17.1, 7.85)], N_COL, 2.4)
    netlabel(ax, 10.2, 7.1, "N_MAINS", N_COL, 5.8)

    # PE path
    wire(ax, [(2.8, 7.25), (2.8, 5.6), (7.2, 5.6)], PE_COL, 2.6)
    wire(ax, [(7.2, 5.6), (17.1, 5.6)], PE_COL, 2.6)
    wire(ax, [(17.1, 5.6), (17.1, 7.25)], PE_COL, 2.6)
    dot(ax, 7.2, 5.6, PE_COL, 6)
    ax.add_patch(Circle((7.2, 5.6), 0.15, facecolor="white", edgecolor=PE_COL,
                        lw=2, zorder=10))
    note(ax, 7.2, 5.33, "PE1 chassis stud\n(M4, tool access)", size=6.4,
         color=PE_COL, ha="center", va="top", weight="bold")
    note(ax, 12.2, 5.78, "PE direct: plug → stud → socket. Never fused / switched.",
         size=6.8, color=PE_COL, ha="center", va="bottom", weight="bold")

    # HLK branch
    card(ax, 0.8, 1.2, 2.8, 3.2, "PS1  HLK-5M05",
         "230 VAC → 5 V / 1 A\ninternal isolation\nPENDING APPROVAL",
         "#FFE8D6", "#C05621", 9.5, 6.4)
    pin(ax, 1.3, 4.4, "L_LOAD", "top", L_COL, 5.8, True)
    pin(ax, 2.6, 4.4, "N_MAINS", "top", N_COL, 5.8, True)
    pin(ax, 1.3, 1.2, "+5V_PRE", "bottom", P5_COL, 5.8, True)
    pin(ax, 2.6, 1.2, "GND", "bottom", GND_COL, 5.8, True)
    netlabel(ax, 1.3, 4.75, "L_LOAD", L_COL, 5.6)
    netlabel(ax, 2.6, 4.75, "N_MAINS", N_COL, 5.6)

    # PZEM branch
    card(ax, 12.4, 1.2, 3.4, 3.2, "U2  PZEM-004T V4",
         "100 A meter\ninternal optocouplers\nTTL side = SELV",
         "#FFE8D6", "#C05621", 9.5, 6.4)
    pin(ax, 12.9, 4.4, "L", "top", L_COL, 5.8, True)
    pin(ax, 14.2, 4.4, "N", "top", N_COL, 5.8, True)
    pin(ax, 15.5, 4.4, "CT", "top", SIG_COL, 5.8, True)
    pin(ax, 12.9, 1.2, "+5V", "bottom", P5_COL, 5.8, True)
    pin(ax, 14.2, 1.2, "GND", "bottom", GND_COL, 5.8, True)
    pin(ax, 15.5, 1.2, "TX/RX", "bottom", SIG_COL, 5.8, True)
    netlabel(ax, 12.9, 4.75, "L_LOAD", L_COL, 5.6)
    netlabel(ax, 14.2, 4.75, "N_MAINS", N_COL, 5.6)

    # CT clamp on a short L stub
    wire(ax, [(12.9, 4.4), (12.9, 3.5)], L_COL, 2.0)
    ax.add_patch(Circle((12.9, 3.9), 0.35, facecolor="none", edgecolor=SIG_COL,
                        lw=1.8, zorder=7))
    wire(ax, [(13.25, 4.05), (15.5, 4.05)], SIG_COL, 1.4)
    ax.text(13.0, 3.55, "CT1\nonly L", ha="center", va="top", fontsize=5.8,
            color=SIG_COL, fontweight="bold", zorder=8)

    # notes
    ax.text(4.5, 3.9,
            "PROTECTION ORDER (L path):\n"
            "TB1 L → F1 6.3 A → MOV1 → TF1 TCO 96 °C → TB2 L\n"
            "N: TB1 N → MOV1 → TB2 N\n"
            "The TCO removes both the load and the HLK input.",
            fontsize=6.8, color="#7B341E", va="top", ha="left", linespacing=1.3,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFAF0",
                      edgecolor="#C05621", linewidth=0.9), zorder=15)

    ax.text(4.5, 2.2,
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

    fig.savefig(OUT / "page1_mains.png", dpi=220, bbox_inches="tight",
                facecolor="white")
    fig.savefig(OUT / "page1_mains.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    page_mains()
    print("wrote page1_mains.png/svg")
