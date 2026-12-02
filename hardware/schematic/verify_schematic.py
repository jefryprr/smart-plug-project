#!/usr/bin/env python3
"""Cross-check the schematic pin data against the PCB netlists.

This verifies the *net membership* used on pages 1-3. It does not prove
creepage, clearance, isolation, or physical fit.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PSU = ROOT / "hardware" / "psu" / "netlist.csv"
CAR = ROOT / "hardware" / "carrier" / "netlist.csv"
OUT = ROOT / "hardware" / "schematic" / "system" / "SCHEMATIC_CROSSCHECK.md"


def load(path: Path) -> dict[str, set[str]]:
    nets: dict[str, set[str]] = defaultdict(set)
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            net = (row["net"] or "").strip()
            if not net:
                continue
            nets[net].add(f'{row["ref"]}.{row["pad"]}')
    return dict(nets)


def check(name: str, got: set[str], expected: set[str], lines: list[str]) -> bool:
    ok = got == expected
    lines.append(f"### {'PASS' if ok else 'FAIL'} — {name}")
    lines.append("")
    if ok:
        lines.append(f"`{', '.join(sorted(expected))}`")
    else:
        lines.append(f"- expected: `{', '.join(sorted(expected))}`")
        lines.append(f"- got:      `{', '.join(sorted(got))}`")
        lines.append(f"- missing:  `{', '.join(sorted(expected - got))}`")
        lines.append(f"- extra:    `{', '.join(sorted(got - expected))}`")
    lines.append("")
    return ok


def main() -> int:
    psu = load(PSU)
    car = load(CAR)
    lines: list[str] = [
        "# Schematic Cross-Check — REV_D_CORE_ONLY",
        "",
        "Source: `hardware/psu/netlist.csv` and `hardware/carrier/netlist.csv`.",
        "",
        "This checks net membership only. It does **not** prove creepage, clearance,",
        "isolation, hipot, thermal, or physical fit.",
        "",
        "## PSU board",
        "",
    ]
    psu_expected = {
        "L_IN": {"TB1.2", "F1.1"},
        "L_FUSED": {"F1.2", "MOV1.1", "TF1.1"},
        "L_LOAD": {"TF1.2", "PS1.1", "TB2.2"},
        "N_MAINS": {"TB1.1", "MOV1.2", "PS1.2", "TB2.1"},
        "+5V_PRE": {"PS1.4", "F2.2"},
        "+5V": {"F2.1", "D1.1", "C1.1", "C2.1", "J5.1", "J6.1", "J7.1"},
        "GND": {"PS1.3", "D1.2", "C1.2", "C2.2", "J5.2", "J6.2", "J7.2"},
    }
    all_ok = True
    for net, expected in psu_expected.items():
        all_ok &= check(f"PSU {net}", psu.get(net, set()), expected, lines)

    lines += ["## Carrier board", ""]
    car_expected = {
        "+3V3": {"J1A.1", "J1A.2", "R8.1"},
        "RELAY_CTRL": {"J1A.4", "R1.1"},
        "BUTTON": {"J1A.5", "J6.1", "R8.2", "TP5.1"},
        "PZEM_TX_3V3": {"J1A.10", "U9.2"},
        "PZEM_RX_3V3": {"J1A.11", "R4.2", "R5.1"},
        "PZEM_RX_5V": {"J2.2", "U9.3"},
        "PZEM_TX_5V": {"J2.3", "R4.1"},
        "RELAY_GATE": {"R1.2", "R2.1", "C4.1", "Q1.1", "TP4.1"},
        "RELAY_IN": {"J3.3", "J3.4", "Q1.3"},
        "+5V_IN": {"J8.1", "JP1.1"},
        "+5V": {"J1A.21", "C1.1", "C2.1", "C3.1", "JP1.2", "TP1.1", "U9.14"},
        "GND": {
            "J1A.22", "J1B.1", "J1B.21", "J1B.22",
            "C1.2", "C2.2", "C3.2", "C4.2",
            "J2.4", "J3.2", "J6.2", "J8.2",
            "Q1.2", "R2.2", "R5.2", "TP2.1",
            "U9.1", "U9.4", "U9.5", "U9.7", "U9.9", "U9.10", "U9.12", "U9.13",
        },
    }
    for net, expected in car_expected.items():
        all_ok &= check(f"Carrier {net}", car.get(net, set()), expected, lines)

    lines += [
        "## Harness checks (from wiring YAML / drawing)",
        "",
        "The following are **PASS by design review** if the drawing matches:",
        "",
        "- P1 L -> TB1.2; P1 N -> TB1.1; P1 PE -> PE1 -> X1 PE.",
        "- TB2 L -> K1 COM1; TB2 N -> K1 COM2; K1 NO1 -> X1 L; K1 NO2 -> X1 N.",
        "- PSU J5 +5V/GND -> CAR J8 +5V_IN/GND; JP1 between +5V_IN and +5V.",
        "- PSU J6 +5V/GND -> K1 VCC/GND; PSU J7 +5V/GND -> PZEM +5V/GND.",
        "- CAR J3.3/4 (RELAY_IN) -> K1 IN1/IN2 (both tied).",
        "- CAR J2.2 (PZEM_RX_5V) -> PZEM RX; CAR J2.3 (PZEM_TX_5V) -> PZEM TX.",
        "- CAR J2.4 and CAR J3.2 are GND on PCB but SPARE in the harness.",
        "- PZEM L/N sense from TB2 L/N; CT1 clamps ONLY L.",
        "- PE is direct: plug -> stud -> socket; never fused/switched.",
        "",
        "## Notes",
        "",
        "- The drawing uses the design terminal **KF129-2P 25 A**. The current cart",
        "  substitute **KF301-2P 15 A** is PROVISIONAL; it is adequate for the 6 A",
        "  provisional load but body/creepage/terminal retention need review.",
        "- 100 uF capacitor: 10 V or 25 V both acceptable on the 5 V rail; 25 V is",
        "  the current cart variant.",
        "- The PZEM V4 batch pinout must be checked against the module received.",
        "- TCO body/pitch and socket body/depth remain UNVERIFIED until measured.",
        "",
        "## Result",
        "",
        f"**{'ALL CHECKS PASS' if all_ok else 'FAIL — DO NOT RELEASE'}**",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT)
    print("ALL PASS" if all_ok else "FAIL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
