#!/usr/bin/env python3
"""Page 4: safety, assembly order, and verification checklist."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import generate_schematic as g


def section(ax, x, y, w, h, title, body, color="#1A202C", edge="#CBD5E0", size=6.2):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=edge,
                           lw=0.8, zorder=3))
    ax.text(x + 0.12, y + h - 0.10, title, fontsize=8.2, fontweight="bold",
            color=color, va="top", ha="left", zorder=5)
    ax.text(x + 0.12, y + h - 0.42, body, fontsize=size, color=g.INK,
            va="top", ha="left", linespacing=1.32, family="DejaVu Sans Mono",
            zorder=5)


def page4():
    fig, ax = plt.subplots(figsize=(20, 12))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(0.5, 11.55, "PAGE 4/4 — SAFETY, ASSEMBLY & VERIFICATION",
            fontsize=20, fontweight="bold", color=g.INK)
    ax.text(0.5, 11.2,
            "Read this page before touching the mains side. This is not an energization procedure.",
            fontsize=9.2, color=g.MUTED)
    g.rounded(ax, 15.8, 11.15, 3.7, 0.5, "#FFF5F5", "#E53E3E", lw=1.2, z=4)
    ax.text(17.65, 11.4, "NOT FOR USE / NOT FOR FABRICATION",
            ha="center", va="center", fontsize=7.2, color="#C53030",
            fontweight="bold", zorder=5)

    # left: read first
    section(ax, 0.5, 7.75, 6.0, 3.15, "READ FIRST — 6 RULES",
            "1. 230 VAC is lethal. Qualified personnel / lab only.\n"
            "2. PE is direct: plug -> stud -> socket. Never fuse,\n"
            "   switch, or relay PE. PE continuity test required.\n"
            "3. Fuse F1 = 6.3 A time-lag only. Never fit 10 A.\n"
            "   Holder BLX-A. Fuse and TCO must be in L.\n"
            "4. PZEM CT1 clamps ONLY the L conductor. Never N,\n"
            "   never L+N. Arrow toward the load.\n"
            "5. USB must not be connected while mains is ON.\n"
            "   JP1: bridge for PSU; open before USB service.\n"
            "6. Do not energize until engineer review + hipot/\n"
            "   leakage + PE fault-current + thermal/load tests.",
            color="#742A2A", edge="#E53E3E", size=5.9)

    section(ax, 0.5, 5.55, 6.0, 1.95, "REQUIRED TOOLS / CONSUMABLES",
            "Crimp tool for 1.5 mm2 and 0.25 mm2 ferrules\n"
            "True-RMS multimeter CAT III, continuity tester\n"
            "Torque screwdriver for mains terminals\n"
            "Heat gun, soldering iron, wire stripper, flush cutters\n"
            "Solder, flux, IPA, heat-shrink, cable ties\n"
            "Lab: hipot/insulation tester, thermal logger, load bank",
            size=5.8)

    section(ax, 0.5, 3.25, 6.0, 2.05, "WHAT IS NOT PROVEN BY THIS DRAWING",
            "HLK-5M05 batch isolation / certificate / ripple / thermal\n"
            "PZEM V4 internal isolation / creepage / hipot\n"
            "Fuse/MOV/TCO/terminal/JST ratings and breaking capacity\n"
            "BLX-A holder 6.3 A is the limiting part\n"
            "PCB 2 oz / creepage / clearance / solder mask barrier\n"
            "Enclosure flame rating, gasket leak, IP rating, impact\n"
            "Relay contact weld / lifecycle / 6 A thermal rise",
            color="#742A2A", edge="#E53E3E", size=5.8)

    # middle: assembly order
    section(ax, 6.8, 2.05, 6.2, 8.85, "ASSEMBLY ORDER — LOW VOLTAGE FIRST",
            "1. Inspect PCBs, enclosure, gasket, gland, socket.\n"
            "   No loose strands, no solder bridges, no cracks.\n"
            "\n"
            "2. Install PE stud (M4) with ring terminals and nut.\n"
            "   Crimp, do not solder-only. Measure PE continuity.\n"
            "\n"
            "3. Wire P1: L -> TB1 pin 2, N -> TB1 pin 1,\n"
            "   PE -> PE1 stud. Use brown/blue/green-yellow.\n"
            "\n"
            "4. Wire TB2 L/N -> K1 COM1/COM2.\n"
            "   K1 NO1/NO2 -> X1 L/N. PE1 -> X1 PE.\n"
            "\n"
            "5. Wire PS1 HLK: L_LOAD/N_MAINS, +5V_PRE/GND.\n"
            "   Fit F1, MOV1, TF1, F2, D1, C1/C2.\n"
            "\n"
            "6. Wire PSU J5/J6/J7: +5V/GND. Check polarity.\n"
            "\n"
            "7. Wire CAR J8 +5V_IN/GND; JP1 bridge for PSU.\n"
            "   Wire CAR J6 button, CAR J2 PZEM, CAR J3 relay.\n"
            "   Solder DS18B20 3-wire to J1A 1/2/17/22 + 4.7k pull-up.\n"
            "\n"
            "8. Wire PZEM: L/N sense from TB2; CT only L;\n"
            "   5V/GND from PSU J7; TX/RX to CAR J2.\n"
            "\n"
            "9. Verify no mains wire enters the SELV carrier.\n"
            "   Keep mains/SELV clearance; add strain relief.\n"
            "\n"
            "10. Fit gasket, gland, socket, lid. Torque terminals.\n"
            "    Do not over-torque plastic bosses.\n"
            "\n"
            "BUILD NOTES:\n"
            "- Terminal: design KF129 25 A. Cart KF301 15 A is PROVISIONAL.\n"
            "- ESP32: if unsoldered, solder 2x22 headers; verify 22.86 mm.\n"
            "- TCO/socket: measure body/pitch/depth before assembly.\n",
            size=5.8)

    # right: checklist
    section(ax, 13.2, 5.35, 6.3, 5.55, "PRE-POWER CHECKLIST",
            "[ ] PE continuity: plug PE -> stud -> socket PE\n"
            "    (record value; lab limit)\n"
            "[ ] L/N not swapped; fuse/TCO in L path\n"
            "[ ] F1 6.3 A time-lag; BLX-A; no 10 A fuse\n"
            "[ ] MOV1 10D271K; TF1 TCO 96 degC; terminal rated\n"
            "[ ] PZEM CT only L; arrow toward load\n"
            "[ ] PZEM 5V/GND from PSU J7; CAR J2 pin 1 NC\n"
            "[ ] CAR J2/J3 GND pins not double-connected\n"
            "[ ] JP1 bridge for PSU; USB disconnected\n"
            "[ ] Relay IN1/IN2 tied; active-LOW; contacts L/N\n"
            "[ ] DS18B20 DQ/3V3/GND; 1-Wire CRC; SELV side only\n"
            "[ ] No solder bridges; mains/SELV clearance\n"
            "[ ] Gland/gasket/strain relief; lid screws\n"
            "[ ] Insulation/hipot/leakage per lab procedure\n"
            "[ ] No-load 5 V and 3.3 V; ripple/current limit\n"
            "[ ] Relay click + contact continuity; button\n"
            "[ ] PZEM voltage/current/power reading\n"
            "[ ] Thermal/load test at 6 A, closed enclosure\n"
            "[ ] Engineer sign-off before any mains energization",
            color="#276749", edge="#38A169", size=5.8)

    # sign-off table
    ax.add_patch(Rectangle((13.2, 2.0), 6.3, 3.05, facecolor="white",
                           edgecolor="#CBD5E0", lw=0.8, zorder=3))
    ax.text(13.32, 4.95, "SIGN-OFF", fontsize=8.2, fontweight="bold",
            color=g.INK, va="top", ha="left", zorder=5)
    rows = [
        ("Tanggal", ""),
        ("Engineer", ""),
        ("PE continuity", "____ ohm"),
        ("Hipot/leakage", "PASS / FAIL"),
        ("No-load 5 V", "____ V"),
        ("Relay/button", "PASS / FAIL"),
        ("PZEM reading", "PASS / FAIL"),
        ("Thermal/load 6 A", "PASS / FAIL"),
        ("Hasil akhir", "PASS / FAIL / BLOCKED"),
        ("Catatan", ""),
    ]
    y = 4.65
    for label, value in rows:
        ax.text(13.32, y, label, fontsize=6.0, color=g.INK, va="top", ha="left", zorder=5)
        ax.text(15.35, y, value, fontsize=6.0, color=g.MUTED, va="top", ha="left", zorder=5)
        ax.plot([13.3, 19.35], [y - 0.20, y - 0.20], color="#E2E8F0", lw=0.5, zorder=4)
        y -= 0.27

    # bottom warning
    ax.add_patch(Rectangle((0.5, 0.25), 19.0, 1.35, facecolor="#FFF5F5",
                           edgecolor="#E53E3E", lw=1.0, zorder=3))
    ax.text(0.7, 1.35,
            "DO NOT ENERGIZE FROM MAINS until an engineer has reviewed this schematic, the PCB, "
            "the enclosure, and the harness, and until PE continuity, hipot/leakage, and thermal/load tests pass.",
            fontsize=7.2, color="#742A2A", va="top", ha="left", fontweight="bold")
    ax.text(0.7, 0.85,
            "This drawing is a functional schematic, not a certified wiring diagram. "
            "HLK/PZEM isolation, TCO/terminal/socket dimensions, and enclosure IP/flame rating are NOT verified.",
            fontsize=6.4, color="#742A2A", va="top", ha="left")
    ax.text(0.7, 0.42,
            "Status: ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED / NOT_FOR_USE.",
            fontsize=6.6, color="#C53030", va="center", ha="left", fontweight="bold")

    fig.savefig(g.OUT / "page4_safety.png", dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(g.OUT / "page4_safety.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    page4()
    print("wrote page4_safety.png/svg")
