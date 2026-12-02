#!/usr/bin/env python3
"""Page 3: connector pinout and wire schedule."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import generate_schematic as g


def section(ax, x, y, w, h, title, body, color="#1A202C", edge="#CBD5E0"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=edge,
                           lw=0.8, zorder=3))
    ax.text(x + 0.12, y + h - 0.10, title, fontsize=8.2, fontweight="bold",
            color=color, va="top", ha="left", zorder=5)
    ax.text(x + 0.12, y + h - 0.42, body, fontsize=6.0, color=g.INK,
            va="top", ha="left", linespacing=1.30, family="DejaVu Sans Mono",
            zorder=5)


def page3():
    fig, ax = plt.subplots(figsize=(20, 12))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(0.5, 11.55, "PAGE 3/4 — CONNECTOR PINOUT & WIRE SCHEDULE",
            fontsize=20, fontweight="bold", color=g.INK)
    ax.text(0.5, 11.2,
            "REV_D_CORE_ONLY  ·  exact pins from hardware/psu/netlist.csv and hardware/carrier/netlist.csv",
            fontsize=9.2, color=g.MUTED)
    g.rounded(ax, 15.8, 11.15, 3.7, 0.5, "#FFF5F5", "#E53E3E", lw=1.2, z=4)
    ax.text(17.65, 11.4, "NOT FOR USE / NOT FOR FABRICATION",
            ha="center", va="center", fontsize=7.2, color="#C53030",
            fontweight="bold", zorder=5)

    # left column
    section(ax, 0.5, 8.65, 6.0, 2.2, "P1 — MAINS PLUG (2P+E, 16 A)",
            "L   brown  1.5 mm2  -> TB1 pin 2\n"
            "N   blue   1.5 mm2  -> TB1 pin 1\n"
            "PE  g/y    1.5 mm2  -> PE1 stud\n"
            "Type F / Schuko, 16 A, 250 V, IP44")

    section(ax, 0.5, 6.55, 6.0, 1.85, "TB1 / TB2 — KF129-2P, 5.08 mm",
            "TB1 pin 1 = N_MAINS     TB2 pin 1 = N_MAINS\n"
            "TB1 pin 2 = L_IN        TB2 pin 2 = L_LOAD\n"
            "L must be on pin 2. Do not swap L/N.\n"
            "Fuse and TCO are in the L path.")

    section(ax, 0.5, 4.45, 6.0, 1.85, "PS1 — HLK-5M05",
            "1  L_LOAD      (230 VAC, after TCO)\n"
            "2  N_MAINS     (230 VAC neutral)\n"
            "3  GND         (5 V return)\n"
            "4  +5V_PRE     (5 V before PTC F2)")

    section(ax, 0.5, 2.45, 6.0, 1.75, "K1 — RELAY MODULE (HW-383)",
            "IN1  <- CAR J3 pin 3    IN2 <- CAR J3 pin 4\n"
            "VCC  <- PSU J6 pin 1    GND <- PSU J6 pin 2\n"
            "COM1 <- TB2 L           NO1 -> X1 L\n"
            "COM2 <- TB2 N           NO2 -> X1 N\n"
            "2x SPDT, driven together; NOT mechanically linked.")

    section(ax, 0.5, 1.05, 6.0, 1.15, "X1 / PE1 — OUTPUT SOCKET & PE STUD",
            "X1 L <- K1 NO1    X1 N <- K1 NO2    X1 PE <- PE1\n"
            "PE1: P1 PE -> M4 stud -> X1 PE. Never fused/switched.\n"
            "Ring terminals + M4 nut/washer; continuity test required.")

    # middle column
    section(ax, 6.8, 8.65, 6.0, 2.2, "PSU J5 / J6 / J7 — 5 V OUTPUTS",
            "J5 pin 1 +5V -> CAR J8 pin 1 (carrier)\n"
            "J5 pin 2 GND -> CAR J8 pin 2\n"
            "J6 pin 1 +5V -> K1 VCC (relay)\n"
            "J6 pin 2 GND -> K1 GND\n"
            "J7 pin 1 +5V -> PZEM +5V\n"
            "J7 pin 2 GND -> PZEM GND")

    section(ax, 6.8, 6.55, 6.0, 1.85, "CAR J8 + JP1 — 5 V INPUT",
            "CAR J8 pin 1 +5V_IN (from PSU J5 pin 1)\n"
            "CAR J8 pin 2 GND    (from PSU J5 pin 2)\n"
            "JP1 pin 1 +5V_IN    JP1 pin 2 +5V\n"
            "Bridge JP1 for PSU. Open JP1 before USB service.")

    section(ax, 6.8, 4.85, 6.0, 1.45, "CAR J6 — PANEL BUTTON",
            "CAR J6 pin 1 BUTTON -> GPIO5 (R8 10k to 3V3)\n"
            "CAR J6 pin 2 GND\n"
            "SW1 tactile 6x6x5 + cap; active LOW.")

    section(ax, 6.8, 3.15, 6.0, 1.45, "CAR J2 — PZEM TTL (5 V side)",
            "pin 1 NC\n"
            "pin 2 PZEM_RX_5V -> PZEM RX (U9 3Y)\n"
            "pin 3 PZEM_TX_5V -> R4 10k -> GPIO18\n"
            "pin 4 GND = SPARE; PZEM GND comes from PSU J7.")

    section(ax, 6.8, 1.45, 6.0, 1.45, "CAR J3 — RELAY CONTROL",
            "pin 1 NC\n"
            "pin 2 GND = SPARE; relay GND comes from PSU J6.\n"
            "pin 3 RELAY_IN -> K1 IN1\n"
            "pin 4 RELAY_IN -> K1 IN2 (tied on carrier)")

    # right column
    section(ax, 13.1, 8.65, 6.4, 2.2, "U9 — 74HCT125D (SOP-14 + adapter)",
            "1  1OE  GND        8  3Y  NC\n"
            "2  1A   PZEM_TX_3V3 9  3A  GND\n"
            "3  1Y   PZEM_RX_5V  10 3OE GND\n"
            "4  2OE  GND        11 4Y  NC\n"
            "5  2A   GND        12 4A  GND\n"
            "6  2Y   NC         13 4OE GND\n"
            "7  GND             14 VCC +5V\n"
            "Only gate 1 is used. Unused inputs are tied to GND.")

    section(ax, 13.1, 6.75, 6.4, 1.65, "Q1 — AO3400A (SOT-23)",
            "1  gate  <- R1 1k <- GPIO4 (RELAY_CTRL)\n"
            "2  source -> GND\n"
            "3  drain -> RELAY_IN -> CAR J3 pins 3/4\n"
            "R2 100k gate-source; C4 100nF gate-source.")

    section(ax, 13.1, 4.55, 6.4, 1.95, "ESP32-S3 DevKitC-1 — used pins",
            "J1A pin 1/2   +3V3\n"
            "J1A pin 4     GPIO4  RELAY_CTRL\n"
            "J1A pin 5     GPIO5  BUTTON\n"
            "J1A pin 10    GPIO17 PZEM_TX_3V3\n"
            "J1A pin 11    GPIO18 PZEM_RX_3V3\n"
            "J1A pin 21    +5V\n"
            "J1A pin 22    GND\n"
            "J1B pin 1/21/22 GND")

    section(ax, 13.1, 2.35, 6.4, 1.95, "U2 — PZEM-004T V4 (TTL side)",
            "L / N          mains voltage sense (TB2 L/N)\n"
            "CT_P / CT_N    CT1 clamp ONLY on L; arrow toward load\n"
            "+5V / GND      from PSU J7 (not CAR J2)\n"
            "TX             -> CAR J2 pin 3 (PZEM_TX_5V)\n"
            "RX             <- CAR J2 pin 2 (PZEM_RX_5V)\n"
            "Internal optocouplers = isolation barrier.")

    section(ax, 13.1, 0.95, 6.4, 1.25, "PSU PROTECTION — PIN CONNECTIONS",
            "F1: 1 L_IN      2 L_FUSED  (6.3 A time-lag, BLX-A)\n"
            "MOV1: 1 L_FUSED  2 N_MAINS  (10D271K, across L-N)\n"
            "TF1: 1 L_FUSED   2 L_LOAD   (TCO 96 degC, 10 A)\n"
            "F2: 1 +5V        2 +5V_PRE  (PTC 1 A)\n"
            "D1: 1 +5V        2 GND      (SMBJ5.0A)\n"
            "C1/C2: +5V / GND  (100 uF / 100 nF)")

    # bottom band
    ax.add_patch(Rectangle((0.5, 0.25), 19.0, 0.65, facecolor="#FFF5F5",
                           edgecolor="#E53E3E", lw=0.9, zorder=3))
    ax.text(0.65, 0.78,
            "WIRE COLOURS: L=brown 1.5 mm2 | N=blue 1.5 mm2 | PE=green/yellow 1.5 mm2 | "
            "+5V=red 0.5 mm2 | GND=black 0.5 mm2 | signals 0.25 mm2",
            fontsize=6.4, color="#742A2A", va="center", ha="left", fontweight="bold")
    ax.text(0.65, 0.50,
            "PROTECTION ORDER: TB1 L -> F1 6.3 A -> node -> TF1 TCO 96 degC -> TB2 L. "
            "MOV1 is across L-N after F1, not in series. N is direct. PE is never switched or fused.",
            fontsize=6.0, color="#742A2A", va="center", ha="left")
    ax.text(0.65, 0.25,
            "DS18B20: J1A pin 17 = GPIO11/DQ; 3.3 V at J1A pin 1/2; GND at J1A pin 22; 4.7k pull-up. SELV only; no PCB/enclosure change.",
            fontsize=5.8, color="#276749", va="center", ha="left", fontweight="bold")

    ax.text(0.5, 0.05,
            "Status: ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED. "
            "Do not energize from mains without engineer review and lab tests.",
            fontsize=6.4, color="#C53030", va="bottom", ha="left", fontweight="bold")

    fig.savefig(g.OUT / "page3_pinout.png", dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(g.OUT / "page3_pinout.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    page3()
    print("wrote page3_pinout.png/svg")
