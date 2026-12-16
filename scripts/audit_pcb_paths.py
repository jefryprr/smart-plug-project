#!/usr/bin/env python3
"""Independent path/net audit for the PSU and SELV carrier boards.

This checks, pad by pad:
  1. the net name matches the documented design intent;
  2. every expected pad exists;
  3. no unexpected pad has a net;
  4. every pad on a net is copper-connected to every other pad on that net;
  5. every track/via has a net and reaches at least one pad;
  6. the board's unconnected count is zero;
  7. zones are filled and on an expected net.

It is a digital continuity audit, not a creepage, hipot, or safety proof.
"""
from __future__ import annotations

import json
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "pcb_path_audit_20261125.json"

PSU = ROOT / "hardware" / "kicad" / "psu_rev_d.kicad_pcb"
CARRIER = ROOT / "hardware" / "kicad" / "smartplug.kicad_pcb"

PSU_EXPECTED = {
    "TB1": {"1": "N_MAINS", "2": "L_IN"},
    "TB2": {"1": "N_MAINS", "2": "L_LOAD"},
    "F1": {"1": "L_IN", "2": "L_FUSED"},
    "MOV1": {"1": "L_FUSED", "2": "N_MAINS"},
    "TF1": {"1": "L_FUSED", "2": "L_LOAD"},
    "PS1": {"1": "L_LOAD", "2": "N_MAINS", "3": "GND", "4": "+5V_PRE"},
    "F2": {"1": "+5V", "2": "+5V_PRE"},
    "D1": {"1": "+5V", "2": "GND"},
    "C1": {"1": "+5V", "2": "GND"},
    "C2": {"1": "+5V", "2": "GND"},
    "J5": {"1": "+5V", "2": "GND"},
    "J6": {"1": "+5V", "2": "GND"},
    "J7": {"1": "+5V", "2": "GND"},
}

CARRIER_EXPECTED = {
    "J1A": {
        "1": "+3V3", "2": "+3V3", "4": "RELAY_CTRL", "5": "BUTTON",
        "10": "PZEM_TX_3V3", "11": "PZEM_RX_3V3", "21": "+5V", "22": "GND",
    },
    "J1B": {"1": "GND", "21": "GND", "22": "GND"},
    "J2": {"2": "PZEM_RX_5V", "3": "PZEM_TX_5V", "4": "GND"},
    "J3": {"2": "GND", "3": "RELAY_IN", "4": "RELAY_IN"},
    "J6": {"1": "BUTTON", "2": "GND"},
    "J8": {"1": "+5V_IN", "2": "GND"},
    "U9": {
        "1": "GND", "2": "PZEM_TX_3V3", "3": "PZEM_RX_5V", "4": "GND",
        "5": "GND", "7": "GND", "9": "GND", "10": "GND", "12": "GND",
        "13": "GND", "14": "+5V",
    },
    "Q1": {"1": "RELAY_GATE", "2": "GND", "3": "RELAY_IN"},
    "R1": {"1": "RELAY_CTRL", "2": "RELAY_GATE"},
    "R2": {"1": "RELAY_GATE", "2": "GND"},
    "R4": {"1": "PZEM_TX_5V", "2": "PZEM_RX_3V3"},
    "R5": {"1": "PZEM_RX_3V3", "2": "GND"},
    "R8": {"1": "+3V3", "2": "BUTTON"},
    "C1": {"1": "+5V", "2": "GND"},
    "C2": {"1": "+5V", "2": "GND"},
    "C3": {"1": "+5V", "2": "GND"},
    "C4": {"1": "RELAY_GATE", "2": "GND"},
    "JP1": {"1": "+5V_IN", "2": "+5V"},
    "TP1": {"1": "+5V"},
    "TP2": {"1": "GND"},
    "TP4": {"1": "RELAY_GATE"},
    "TP5": {"1": "BUTTON"},
}

ALLOWED_NO_NET_PREFIXES = ("H", "FID")


def pad_key(pad: pcbnew.PAD) -> tuple[str, str]:
    fp = pad.GetParentFootprint()
    return str(fp.GetReference()), str(pad.GetNumber())


def connected_pad_keys(connectivity: pcbnew.CONNECTIVITY_DATA, pad: pcbnew.PAD) -> set[tuple[str, str]]:
    out: set[tuple[str, str]] = set()
    for item in connectivity.GetConnectedItems(pad):
        if isinstance(item, pcbnew.PAD):
            out.add(pad_key(item))
    return out


def audit_board(name: str, path: Path, expected: dict[str, dict[str, str]]) -> dict:
    board = pcbnew.LoadBoard(str(path))
    board.BuildConnectivity()
    conn = board.GetConnectivity()

    expected_nets = {net for pads in expected.values() for net in pads.values()}
    actual_nets = {n.GetNetname() for n in board.GetNetsByName().values() if n.GetNetname()}
    issues: list[str] = []
    warnings: list[str] = []

    if actual_nets != expected_nets:
        issues.append(f"NET_SET actual={sorted(actual_nets)} expected={sorted(expected_nets)}")

    expected_pads: set[tuple[str, str]] = set()
    for ref, pads in expected.items():
        for num, net in pads.items():
            expected_pads.add((ref, num))
            fp = board.FindFootprintByReference(ref)
            if fp is None:
                issues.append(f"MISSING_FOOTPRINT {ref}")
                continue
            pad = fp.FindPadByNumber(num)
            if pad is None:
                issues.append(f"MISSING_PAD {ref}.{num}")
                continue
            if pad.GetNetname() != net:
                issues.append(f"WRONG_NET {ref}.{num} actual={pad.GetNetname()} expected={net}")

    # Any pad outside the expected map must not carry a net (mounting hole,
    # fiducial, unused header pin, NC pin).
    for fp in board.GetFootprints():
        ref = str(fp.GetReference())
        for pad in fp.Pads():
            key = pad_key(pad)
            if key in expected_pads:
                continue
            if pad.GetNetname():
                issues.append(f"UNEXPECTED_NET {ref}.{pad.GetNumber()} net={pad.GetNetname()}")
            if not ref.startswith(ALLOWED_NO_NET_PREFIXES):
                # No-net header/NC pins are legal; this is informational only.
                pass

    # Every track/via must have a net and reach at least one pad.
    for item in board.GetTracks():
        net = item.GetNetname()
        if not net:
            issues.append(f"TRACK_WITHOUT_NET {item.GetClass()} at {pcbnew.ToMM(item.GetPosition().x):.2f},{pcbnew.ToMM(item.GetPosition().y):.2f}")
            continue
        if net not in expected_nets:
            issues.append(f"TRACK_UNKNOWN_NET {item.GetClass()} net={net}")
        pads = [x for x in conn.GetConnectedItems(item) if isinstance(x, pcbnew.PAD)]
        if not pads:
            issues.append(f"DANGLING_COPPER {item.GetClass()} net={net}")

    # Every expected net must be one connected component: every pad sees all
    # other pads on the same net through copper.
    net_pads: dict[str, set[tuple[str, str]]] = {n: set() for n in expected_nets}
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            net = pad.GetNetname()
            if net in net_pads:
                net_pads[net].add(pad_key(pad))
    for net, pads in sorted(net_pads.items()):
        if len(pads) < 2:
            issues.append(f"NET_TOO_SMALL {net} pads={sorted(pads)}")
            continue
        for ref, num in sorted(pads):
            fp = board.FindFootprintByReference(ref)
            pad = fp.FindPadByNumber(num) if fp else None
            if pad is None:
                continue
            seen = connected_pad_keys(conn, pad)
            if seen != pads:
                missing = sorted(pads - seen)
                extra = sorted(seen - pads)
                issues.append(f"NET_FRAGMENT {net} {ref}.{num} missing={missing} extra={extra}")

    unconnected = conn.GetUnconnectedCount(False)
    if unconnected != 0:
        issues.append(f"UNCONNECTED_COUNT {unconnected}")

    zones = []
    for zone in board.Zones():
        zone_layer = "B.Cu" if zone.IsOnLayer(pcbnew.B_Cu) else "F.Cu"
        zones.append({
            "net": zone.GetNetname(),
            "layer": zone_layer,
            "filled": bool(zone.IsFilled()),
        })
        if zone.GetNetname() not in expected_nets:
            issues.append(f"ZONE_UNKNOWN_NET {zone.GetNetname()}")
        if not zone.IsFilled():
            issues.append(f"ZONE_NOT_FILLED {zone.GetNetname()}")

    # Track width summary and power-net minimum screen.
    widths: dict[str, list[float]] = {}
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            continue
        widths.setdefault(item.GetNetname(), []).append(pcbnew.ToMM(item.GetWidth()))
    power_min = {"+5V": 0.5, "+5V_IN": 0.5, "+3V3": 0.25, "GND": 0.25}
    for net, minimum in power_min.items():
        if net in widths and max(widths[net]) < minimum:
            issues.append(f"POWER_WIDTH {net} max={max(widths[net]):.2f} < {minimum}")

    return {
        "board": name,
        "file": str(path.relative_to(ROOT)),
        "status": "PASS" if not issues else "FAIL",
        "expected_nets": sorted(expected_nets),
        "actual_nets": sorted(actual_nets),
        "footprints": len(list(board.GetFootprints())),
        "pads": sum(len(list(fp.Pads())) for fp in board.GetFootprints()),
        "tracks": len([t for t in board.GetTracks() if not isinstance(t, pcbnew.PCB_VIA)]),
        "vias": len([t for t in board.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]),
        "zones": zones,
        "unconnected_count": unconnected,
        "net_pad_counts": {n: len(p) for n, p in sorted(net_pads.items())},
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    results = [
        audit_board("psu", PSU, PSU_EXPECTED),
        audit_board("carrier", CARRIER, CARRIER_EXPECTED),
    ]
    overall = "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL"
    payload = {
        "generated_at": "2026-11-25",
        "status": overall,
        "limitations": [
            "Digital continuity/net audit only; not a creepage, hipot, or safety proof.",
            "Expected nets are documented design intent, not an independent schematic netlist.",
            "Unused header pins and NC pins are allowed to be netless; they are not failures.",
        ],
        "boards": results,
    }
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0 if overall == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
