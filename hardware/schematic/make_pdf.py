#!/usr/bin/env python3
"""Build the multi-page schematic PDF from the rendered pages."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
SYSDIR = ROOT / "hardware" / "schematic" / "system"
OUT = ROOT / "hardware" / "schematic" / "SYSTEM_SCHEMATIC.pdf"

INK = "#1A202C"
MUTED = "#4A5568"
RED = "#C53030"


def cover():
    fig, ax = plt.subplots(figsize=(20, 12))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(0.8, 10.9, "SMART PLUG ESP32-S3", fontsize=30, fontweight="bold", color=INK)
    ax.text(0.8, 10.25, "SYSTEM SCHEMATIC SET — REV_D_CORE_ONLY",
            fontsize=20, fontweight="bold", color=INK)
    ax.text(0.8, 9.8, "230 VAC mains input  ·  5 V / 3.3 V SELV  ·  PZEM-004T  ·  ESP32-S3",
            fontsize=11, color=MUTED)

    # warning box
    ax.add_patch(FancyBboxPatch((11.2, 10.6), 8.0, 0.9,
        boxstyle="round,pad=0.03,rounding_size=0.08",
        facecolor="#FFF5F5", edgecolor="#E53E3E", lw=1.5))
    ax.text(15.2, 11.05, "NOT FOR FABRICATION / NOT FOR USE",
            ha="center", va="center", fontsize=11, color=RED, fontweight="bold")
    ax.text(15.2, 10.75, "Engineering review + lab validation required",
            ha="center", va="center", fontsize=7.5, color=RED)

    # page index
    ax.text(0.8, 9.0, "ISI DOKUMEN", fontsize=11, fontweight="bold", color=INK)
    pages = [
        ("1", "Mains power path", "P1, TB1, F1, MOV1, TF1, TB2, K1, X1, PE"),
        ("2", "SELV control path", "5 V protection, ESP32, PZEM UART, relay driver, button"),
        ("3", "Connector pinout", "Exact pins, wire colours, PSU protection pins"),
        ("4", "Safety & checklist", "Assembly order, pre-power checks, sign-off"),
    ]
    y = 8.45
    for no, title, sub in pages:
        ax.text(0.9, y, no, fontsize=13, fontweight="bold", color=RED)
        ax.text(1.5, y, title, fontsize=11, fontweight="bold", color=INK)
        ax.text(1.5, y - 0.28, sub, fontsize=8, color=MUTED)
        y -= 0.85

    # scope box
    ax.add_patch(FancyBboxPatch((0.8, 3.0), 8.4, 2.4,
        boxstyle="round,pad=0.03,rounding_size=0.08",
        facecolor="#FFFAF0", edgecolor="#C05621", lw=1.2))
    ax.text(1.0, 5.05, "RUANG LINGKUP", fontsize=10, fontweight="bold", color="#7B341E")
    scope = (
        "Functional wiring diagram untuk review engineer.\n"
        "Bukan wiring diagram certified, bukan prosedur energisasi,\n"
        "dan bukan bukti creepage/hipot/thermal/IP.\n\n"
        "Baca halaman 4 sebelum menyentuh sisi mains.\n"
        "230 VAC mematikan; hanya personel kompeten / lab."
    )
    ax.text(1.0, 4.60, scope, fontsize=7.8, color="#742A2A", va="top", ha="left", linespacing=1.45)

    # source / status
    ax.add_patch(FancyBboxPatch((9.6, 3.6), 9.6, 2.4,
        boxstyle="round,pad=0.03,rounding_size=0.08",
        facecolor="#F7FAFC", edgecolor="#A0AEC0", lw=1.0))
    ax.text(9.8, 5.65, "SUMBER DATA & STATUS", fontsize=10, fontweight="bold", color=INK)
    src = (
        "Netlist: hardware/psu/netlist.csv, hardware/carrier/netlist.csv\n"
        "Harness: hardware/wiring/main_harness.yaml, metering_harness.yaml\n"
        "Review: hardware/psu/README.md, hardware/carrier/README.md\n"
        "Status: ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED\n"
        "Bukan certified wiring diagram. HLK/PZEM isolation, TCO/socket\n"
        "dimensions, creepage, hipot, thermal, dan IP belum diverifikasi."
    )
    ax.text(9.8, 5.25, src, fontsize=7.2, color=MUTED, va="top", ha="left", linespacing=1.45)

    # legend
    ax.text(0.8, 2.75, "LEGENDA WARNA", fontsize=9, fontweight="bold", color=INK)
    items = [
        ("#8B4513", "L (fase)"), ("#1F4E9C", "N (netral)"), ("#2E7D32", "PE (arde)"),
        ("#C62828", "+5 V"), ("#111111", "GND"), ("#EF6C00", "+3.3 V"),
        ("#6A1B9A", "sinyal"), ("#C53030", "isolation barrier"),
    ]
    x = 0.9
    for col, label in items:
        ax.plot([x, x + 0.35], [2.45, 2.45], color=col, lw=3,
                linestyle="-" if label != "isolation barrier" else (0, (4, 3)))
        ax.text(x + 0.45, 2.45, label, fontsize=7, va="center", color=INK)
        x += 2.35

    ax.text(0.8, 1.7,
            "Cara membaca: garis = kabel fisik; label net yang sama = terhubung. "
            "Halaman 1 dan 2 adalah diagram fungsi/wiring; halaman 3 adalah pinout eksak; "
            "halaman 4 adalah checklist.",
            fontsize=8, color=MUTED, va="top", ha="left", linespacing=1.4)

    ax.text(0.8, 0.45,
            "Status: ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED / NOT_FOR_USE. "
            "Do not energize 230 VAC without engineer review and lab tests.",
            fontsize=8, color=RED, fontweight="bold", va="center", ha="left")

    fig.savefig(SYSDIR / "cover.png", dpi=200, bbox_inches="tight", facecolor="white")
    return fig


def add_image_page(pdf, png):
    img = plt.imread(png)
    fig = plt.figure(figsize=(20, 12))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(img)
    ax.axis("off")
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def main():
    cover_fig = cover()
    pages = [
        SYSDIR / "page1_mains.png",
        SYSDIR / "page2_selv.png",
        SYSDIR / "page3_pinout.png",
        SYSDIR / "page4_safety.png",
    ]
    with PdfPages(OUT) as pdf:
        pdf.savefig(cover_fig, bbox_inches="tight")
        plt.close(cover_fig)
        for png in pages:
            add_image_page(pdf, png)
        pdf.infodict()["Title"] = "Smart Plug ESP32-S3 — System Schematic"
        pdf.infodict()["Author"] = "OpenCode digital engineering"
        pdf.infodict()["Subject"] = "REV_D_CORE_ONLY system schematic; engineering review required"
    print("wrote", OUT)


if __name__ == "__main__":
    main()
