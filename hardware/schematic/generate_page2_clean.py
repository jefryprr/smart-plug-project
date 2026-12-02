#!/usr/bin/env python3
"""Clean page 2: SELV control path."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import generate_schematic as g


def page2():
    fig, ax = plt.subplots(figsize=(20, 12))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Rectangle((0.35, 0.9), 19.3, 10.1, facecolor=g.SELV_FILL,
                           edgecolor=g.SELV_EDGE, lw=1.2, zorder=0))
    ax.text(0.55, 10.65, "PAGE 2/4 — SELV CONTROL PATH (5 V / 3.3 V)",
            fontsize=10.5, fontweight="bold", color="#276749")
    ax.text(0.55, 11.55, "SMART PLUG ESP32-S3 — CONTROL SCHEMATIC",
            fontsize=20, fontweight="bold", color=g.INK)
    ax.text(0.55, 11.2,
            "REV_D_CORE_ONLY  ·  ESP32, PZEM UART, relay driver, button, 5 V outputs",
            fontsize=9.5, color=g.MUTED)
    g.rounded(ax, 15.8, 11.15, 3.7, 0.5, "#FFF5F5", "#E53E3E", lw=1.2, z=4)
    ax.text(17.65, 11.4, "NOT FOR USE / NOT FOR FABRICATION",
            ha="center", va="center", fontsize=7.2, color="#C53030",
            fontweight="bold", zorder=5)

    # ---------------- column 1: 5 V power ----------------
    g.card(ax, 0.7, 8.0, 3.9, 1.8, "PSU 5 V INPUT",
           "from HLK PS1\n+5V_PRE / GND\n(page 1)",
           "#FFE8D6", "#C05621", 9.5, 6.4)
    g.pin(ax, 4.45, 9.45, " +5V_PRE", "left", g.P5_COL, 6.0, True)
    g.pin(ax, 4.45, 8.85, " GND", "left", g.GND_COL, 6.0, True)

    g.card(ax, 0.7, 5.1, 3.9, 2.1, "PSU 5 V PROTECTION",
           "F2 1 A PTC\nD1 SMBJ5.0A\nC1 100 µF · C2 100 nF",
           "#E8F3FF", "#2B6CB0", 9.2, 6.2)
    # input to protection
    g.wire(ax, [(2.65, 8.0), (2.65, 7.2)], g.P5_COL, 2.0, arrow=True)
    g.wire(ax, [(3.35, 8.0), (3.35, 7.2)], g.GND_COL, 2.0, arrow=True)

    g.card(ax, 0.7, 1.8, 3.9, 2.7, "PSU 5 V OUTPUTS",
           "", "#EAF8EF", "#2F855A", 9.2)
    ax.text(0.9, 3.95, "PSU J5 carrier  ·  PSU J6 relay  ·  PSU J7 PZEM", fontsize=6.4,
            color=g.INK, zorder=8)
    ax.text(0.9, 3.55, "Each: 1 +5V   2 GND", fontsize=6.4, color=g.INK, zorder=8)
    ax.text(0.9, 3.05, "2-pin JST-XH", fontsize=6.0, color=g.MUTED, zorder=8)
    ax.text(0.9, 2.6, "Total 5 V budget ≤ 1 A", fontsize=6.0, color=g.MUTED, zorder=8)
    g.wire(ax, [(2.65, 5.1), (2.65, 4.5)], g.P5_COL, 2.0, arrow=True)
    g.wire(ax, [(3.35, 5.1), (3.35, 4.5)], g.GND_COL, 2.0, arrow=True)

    # ---------------- column 2: carrier ----------------
    g.card(ax, 5.2, 1.7, 6.2, 8.4, "CARRIER  (SELV ONLY)",
           "", "#E8F4FF", "#2B6CB0", 10.5)
    g.note(ax, 5.45, 9.55,
           "No mains on this board. CAR J8 +5V_IN from PSU J5; JP1 bridge for PSU, open for USB.",
           size=5.8, color="#2B6CB0", ha="left", va="center", weight="bold")

    g.card(ax, 5.45, 8.35, 2.8, 0.9, "CAR J8  +5V_IN / GND", "",
           "#FFFFFF", "#90C4E8", 7.0, 5.2)
    g.note(ax, 5.55, 8.55, "JP1: bridge = PSU | open = USB", size=5.2, color=g.MUTED)

    g.card(ax, 5.45, 4.7, 3.4, 3.2, "U1  ESP32-S3", "",
           "#FFFFFF", "#90C4E8", 9.0)
    ax.text(5.7, 7.35,
            "3V3\nGPIO4  RELAY_CTRL\nGPIO5  BUTTON\nGPIO11 DS18B20\nGPIO17 PZEM_TX_3V3\nGPIO18 PZEM_RX_3V3\n5V\nGND",
            fontsize=6.0, color=g.INK, va="top", ha="left", linespacing=1.35, zorder=8)
    ax.text(5.7, 5.05, "DevKitC-1, two 1x22\n22.86 mm rows", fontsize=5.6,
            color=g.MUTED, va="top", ha="left", zorder=8)

    g.card(ax, 5.45, 2.5, 2.3, 1.3, "SW1  BUTTON", "GPIO5 → GND\nR8 10k to 3V3",
           "#FFFFFF", "#9AE6B4", 7.0, 5.2)
    g.card(ax, 8.0, 2.5, 1.8, 1.3, "CAR J6", "1 BUTTON\n2 GND\npanel button",
           "#F3E5F5", "#6A1B9A", 7.0, 5.0)

    # carrier right-edge ports
    ports = [("GPIO17", 7.55), ("GPIO18", 7.05), ("GPIO4", 5.9)]
    for label, y in ports:
        g.netlabel(ax, 11.35, y, label, g.SIG_COL, 5.4)
        g.wire(ax, [(8.85, y), (11.1, y)], g.SIG_COL, 1.4, arrow=True)

    # GPIO5 goes to the panel button, not to the right edge
    g.wire(ax, [(6.2, 4.7), (6.2, 3.8)], g.SIG_COL, 1.4, arrow=True)
    g.netlabel(ax, 6.55, 4.25, "GPIO5", g.SIG_COL, 5.2)
    g.wire(ax, [(7.75, 3.15), (8.0, 3.15)], g.SIG_COL, 1.2, arrow=True)

    ax.text(5.45, 1.95,
            "Carrier decoupling: C1 100 uF, C2/C3 100 nF, C4 100 nF  ·  "
            "TP1 +5V, TP2 GND, TP4 RELAY_GATE, TP5 BUTTON",
            fontsize=5.4, color=g.MUTED, va="center", ha="left", zorder=8)

    ax.text(5.45, 1.76,
            "U10 DS18B20: DQ=J1A.17/GPIO11, 3.3V=J1A.1/2, GND=J1A.22, 4.7k pull-up; SELV only.",
            fontsize=5.0, color="#276749", va="center", ha="left", zorder=8)

    # 5V into carrier
    g.wire(ax, [(4.6, 9.25), (5.45, 9.25)], g.P5_COL, 2.0, arrow=True)
    g.wire(ax, [(4.6, 8.65), (5.45, 8.65)], g.GND_COL, 2.0, arrow=True)

    # ---------------- column 3: UART + relay ----------------
    # PZEM UART
    g.card(ax, 12.4, 6.9, 6.5, 3.4, "PZEM UART  (U2 TTL side)",
           "", "#F3E5F5", "#6A1B9A", 9.0)
    ax.text(12.6, 9.85,
            "CAR J2: 1 NC · 2 PZEM_RX_5V · 3 PZEM_TX_5V · 4 GND*\n"
            "5 V / GND from PSU J7 (not CAR J2)\n"
            "PZEM internal optocouplers = isolation",
            fontsize=5.8, color=g.INK, va="top", ha="left", linespacing=1.3, zorder=8)

    g.card(ax, 12.8, 7.7, 2.5, 1.5, "U9  74HCT125", "gate 1 only\nunused → GND",
           "#FFFFFF", "#D6BCFA", 7.4, 5.2)
    ax.text(12.95, 8.95, "2 A\n3 Y\n14 VCC\n7 GND", fontsize=5.4, color=g.INK,
            va="top", ha="left", linespacing=1.25, zorder=8)
    g.card(ax, 12.8, 6.9, 2.5, 0.7, "R4 / R5  DIVIDER", "10k series · 20k to GND",
           "#FFFFFF", "#F6AD55", 7.0, 5.0)
    g.card(ax, 16.0, 7.4, 2.6, 1.8, "CAR J2  PZEM", "1 NC\n2 RX\n3 TX\n4 GND*",
           "#FFFFFF", "#6A1B9A", 7.4, 5.0)
    g.note(ax, 12.6, 6.75, "*CAR J2 pin 4 is spare; do not double-connect GND.",
           size=5.2, color=g.MUTED)

    # UART arrows
    g.wire(ax, [(11.35, 7.55), (12.8, 8.35)], g.SIG_COL, 1.4, arrow=True)
    g.note(ax, 11.95, 7.7, "GPIO17→U9", size=5.0, color=g.SIG_COL)
    g.wire(ax, [(15.3, 8.35), (16.0, 8.35)], g.SIG_COL, 1.4, arrow=True)
    g.note(ax, 15.55, 8.5, "3Y→RX", size=5.0, color=g.SIG_COL)
    g.wire(ax, [(16.0, 7.75), (15.3, 7.75)], g.SIG_COL, 1.4, arrow=True)
    g.note(ax, 15.55, 7.55, "TX→R4", size=5.0, color=g.SIG_COL)
    g.wire(ax, [(15.3, 7.3), (13.0, 6.9), (11.35, 7.05)], g.SIG_COL, 1.2, arrow=True)
    g.note(ax, 12.0, 6.95, "→GPIO18", size=5.0, color=g.SIG_COL)

    # relay control
    g.card(ax, 12.4, 3.0, 6.5, 3.2, "RELAY CONTROL  (K1)",
           "", "#FFF7F0", "#C05621", 9.0)
    ax.text(12.6, 5.9,
            "CAR J3: 1 NC · 2 GND* · 3/4 RELAY_IN\n"
            "PSU J6: +5V/GND to K1 VCC/GND · Q1 pulls both IN low\n"
            "active-LOW · not mechanically linked\n"
            "contacts L/N → page 1",
            fontsize=5.8, color=g.INK, va="top", ha="left", linespacing=1.3, zorder=8)

    g.card(ax, 12.8, 3.6, 2.5, 1.5, "Q1  AO3400", "R1 1k gate\nR2 100k pulldown\nC4 100nF",
           "#FFFFFF", "#F6AD55", 7.4, 5.2)
    g.card(ax, 16.0, 3.6, 2.6, 1.5, "CAR J3  RELAY", "1 NC\n2 GND*\n3/4 IN tied",
           "#FFFFFF", "#6A1B9A", 7.4, 5.0)
    g.card(ax, 16.0, 2.2, 2.6, 1.0, "K1  COIL", "VCC/GND from PSU J6\nIN1/IN2 ← CAR J3",
           "#FFFFFF", "#C05621", 7.0, 5.0)
    g.note(ax, 12.6, 2.85, "*CAR J3 pin 2 is spare; relay GND from PSU J6.",
           size=5.2, color=g.MUTED)

    # relay arrows
    g.wire(ax, [(11.35, 5.9), (12.8, 4.7)], g.SIG_COL, 1.4, arrow=True)
    g.note(ax, 11.95, 5.35, "GPIO4→R1", size=5.0, color=g.SIG_COL)
    g.wire(ax, [(15.3, 4.35), (16.0, 4.35)], g.SIG_COL, 1.4, arrow=True)
    g.note(ax, 15.55, 4.5, "drain", size=5.0, color=g.SIG_COL)
    g.wire(ax, [(17.3, 3.6), (17.3, 3.2)], g.SIG_COL, 1.2, arrow=True)

    # J6 / J5 5V notes to relay/PZEM
    g.note(ax, 12.6, 1.75,
           "PSU J6 +5V/GND → K1 VCC/GND;  PSU J7 +5V/GND → PZEM.  CAR J2/J3 GND pins are SPARE.",
           size=5.6, color="#742A2A",
           box=True, ha="left", va="center")

    # bottom notes
    ax.text(0.5, 1.35,
            "JP1: bridge for PSU operation; open before connecting USB service power.\n"
            "Do not connect USB while mains is energized.",
            fontsize=6.4, color="#742A2A", va="top", ha="left", linespacing=1.3,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF5F5",
                      edgecolor="#E53E3E", linewidth=0.9), zorder=15)
    ax.text(0.5, 0.35,
            "Status: ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED. "
            "SELV only; no mains on this page.",
            fontsize=6.6, color="#C53030", va="center", ha="left", fontweight="bold")

    fig.savefig(g.OUT / "page2_selv.png", dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(g.OUT / "page2_selv.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    page2()
    print("wrote page2_selv.png/svg")
