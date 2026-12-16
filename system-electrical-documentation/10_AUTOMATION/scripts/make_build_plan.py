"""Build the canonical component/page plan and the EasyEDA API build script."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "generated"
OUT.mkdir(parents=True, exist_ok=True)

SYS = "0819f05c4eef4c71ace90d822a990e87"
PROJECT = "884d46cc1a7548b8a23f14f08021b7c9984f6ff493ae8c4821f3334e88a1d8a3"
SCH = "Schematic1"

DEV = {
    "esp32": "ESP32-S3-DEVKITC-1-N8",
    "hct125": "74HCT125DB,118",
    "ao3400": "AO3400",
    "kf129": "KF129-5.08-2P",
    "blxa": "BLX-A保险座",
    "mov": "10D271K",
    "tvs": "SMBJ5.0A",
    "cap100u": "100uF 10V",
    "cap100n": "电容35P-C0805",
    "res": "R0805测试",
    "xh2": "XH2.54-2P",
    "xh3": "XH2.54-3P",
    "xh4": "XH2.54-4P",
    "xh8": "XH2.54-8PIN",
    "tp": "TP-橘色测试点",
    "fuseholder": "4A5x20保险管底座",
    "ptc": "WH30-300",
    "jumper2": "Jumper2",
    "hdr22": "YXY-PZ2.54-1X22PIN-DIP",
    "ds18b20": "DS18B20",
    "switch": "SWITCH",
    "hlk": "HLK-5M05",
}


def comp(ref, orig, board, device, value, desc, page, x, y, pins, nc=None, rot=0, status="VERIFIED", note=""):
    return {
        "ref": ref, "orig": orig, "board": board, "device": DEV[device],
        "value": value, "desc": desc, "page": page, "x": x, "y": y, "rot": rot,
        "pins": {str(k): v for k, v in pins.items()},
        "nc": [str(v) for v in (nc or [])],
        "status": status, "note": note,
    }


pages = []


def page(name, title, size, texts, comps, rects=None):
    pages.append({"name": name, "title": title, "size": size, "texts": texts, "rects": rects or [], "components": comps})


# S00 — overview only (no electrical devices)
page("S00_MASTER", "MASTER SYSTEM ELECTRICAL SCHEMATIC", "A3", [
    (60, 60, "SMART-PLUG-V2 — COMPLETE SYSTEM ELECTRICAL SCHEMATIC"),
    (60, 90, "REV_D_CORE_ONLY / DOC-A — RECONSTRUCTED FROM PCB NETLIST, FIRMWARE, BOM AND HARNESS EVIDENCE"),
    (60, 120, "Block overview only. Electrical source of truth is S01–S16. No component is duplicated on this page."),
    (60, 160, "MAINS DOMAIN: 230 VAC — NOT A SAFETY APPROVAL — QUALIFIED ENGINEERING REVIEW REQUIRED"),
    (60, 200, "P1 Type F plug  ->  TB1  ->  F1  ->  MOV1 / TF1  ->  TB2  ->  K1 contacts  ->  X1 socket"),
    (60, 235, "PSU: HLK-5M05 -> F2 PTC -> +5V -> J5 (carrier), J6 (relay), J7 (PZEM)"),
    (60, 270, "Carrier: J8 +5V_IN -> JP1 -> +5V rail -> ESP32 / relay driver / PZEM interface"),
    (60, 305, "PZEM: L/N sense at TB2 (before relay); CT on L; TTL UART via 74HCT125 + 10k/20k divider"),
    (60, 340, "Relay: ESP32 GPIO4 -> 1k -> AO3400 gate -> J3 -> K1 IN1/IN2 (active LOW, both channels tied)"),
    (60, 380, "SELV: ESP32-S3-DevKitC-1, 3.3 V logic; button on GPIO5; DS18B20 on GPIO11 (monitoring only)"),
    (60, 420, "PE: P1 PE -> chassis stud PE1 -> X1 PE. PE is never switched, fused or relayed."),
    (60, 470, "UNRESOLVED: PZEM pin order, relay module pinout, Type F socket/plug, PE stud, CT orientation, DS18B20 wiring."),
    (60, 510, "STATUS: DOCUMENTATION GENERATED — ENGINEERING HOLD. Do not energize from mains."),
    (60, 560, "SHEET INDEX: S01 AC input/protection; S02 PSU; S03 DC distribution; S04 carrier power; S05 ESP32;"),
    (60, 590, "S06 PZEM; S07 UART level; S08 relay driver; S09 output switching; S10 button; S11 external modules;"),
    (60, 620, "S12 inter-board; S13 connector pinout; S14 cable/harness; S15 test points; S16 unresolved; S17 proposed."),
], [], [
    (60, 650, 260, 120), (340, 650, 260, 120), (620, 650, 260, 120), (900, 650, 260, 120),
])

# S01 — AC input and protection
page("S01_AC_INPUT_PROTECTION", "AC INPUT AND PROTECTION", "A3", [
    (60, 60, "AC INPUT AND PROTECTION — 230 VAC MAINS DOMAIN"),
    (60, 90, "P1 plug -> TB1 -> F1 -> MOV1/TF1 -> TB2 -> (K1 contacts on S09) -> X1 socket. PE is separate."),
    (60, 120, "STATUS: DOCUMENTED FROM PCB + HARNESS; COMPONENT RATINGS AND CREEPAGE ARE NOT APPROVED."),
], [
    comp("P1", "OFFBOARD:P1", "OFFBOARD", "xh3", "Type F plug", "Mains input plug, 16 A class, L/N/PE", "S01_AC_INPUT_PROTECTION", 180, 200,
         {1: "L_IN", 2: "N_MAINS", 3: "PE"}, [4, 5], status="DOCUMENTED-EXTERNAL", note="Physical plug model not measured."),
    comp("PE1", "OFFBOARD:PE1", "OFFBOARD", "tp", "PE stud", "Chassis PE stud M4, tool access", "S01_AC_INPUT_PROTECTION", 560, 200,
         {1: "PE"}, status="DOCUMENTED-EXTERNAL", note="PE path not continuity-tested."),
    comp("TB1", "PSU:TB1", "PSU", "kf129", "KF129-2P 25A IN", "Mains input terminal block", "S01_AC_INPUT_PROTECTION", 940, 200,
         {1: "N_MAINS", 2: "L_IN"}, status="PROVISIONAL", note="KF129 fit/rating unverified."),
    comp("F1_PSU", "PSU:F1", "PSU", "fuseholder", "BLX-A + 6.3A fuse", "5x20 mm fuse holder and 6.3 A time-lag fuse", "S01_AC_INPUT_PROTECTION", 1320, 200,
         {1: "L_IN", 2: "L_FUSED"}, status="PROVISIONAL", note="Holder 6.3 A limits continuous load to 6 A."),
    comp("MOV1_PSU", "PSU:MOV1", "PSU", "mov", "10D271K", "MOV 275 VAC class, 10 mm", "S01_AC_INPUT_PROTECTION", 180, 650,
         {1: "L_FUSED", 2: "N_MAINS"}, status="PROVISIONAL", note="Surge coordination/end-of-life unverified."),
    comp("TF1_PSU", "PSU:TF1", "PSU", "fuseholder", "TCO 96C 10A", "One-shot thermal cutoff, 96 C", "S01_AC_INPUT_PROTECTION", 560, 650,
         {1: "L_FUSED", 2: "L_LOAD"}, status="PROVISIONAL", note="Generic TCO, not SEFUSE SF96E."),
    comp("TB2", "PSU:TB2", "PSU", "kf129", "KF129-2P 25A OUT", "Mains output terminal block", "S01_AC_INPUT_PROTECTION", 940, 650,
         {1: "N_MAINS", 2: "L_LOAD"}, status="PROVISIONAL", note="KF129 fit/rating unverified."),
    comp("X1", "OFFBOARD:X1", "OFFBOARD", "xh3", "Type F socket", "Output socket, 16 A class, L/N/PE", "S01_AC_INPUT_PROTECTION", 1320, 650,
         {1: "LOAD_L", 2: "LOAD_N", 3: "PE"}, [4, 5], status="DOCUMENTED-EXTERNAL", note="Physical socket model not measured."),
])

# S02 — PSU board
page("S02_PSU_BOARD", "PSU BOARD COMPLETE SCHEMATIC", "A3", [
    (60, 60, "PSU BOARD REV_D_CORE_ONLY — COMPLETE INTERNAL SCHEMATIC"),
    (60, 90, "TB1/TB2/F1/MOV1/TF1 are on S01. J5/J6/J7 are on S03. This page shows PS1, F2, D1, C1, C2."),
    (60, 120, "HLK-5M05: 5 V 1 A, 5 W; datasheet isolation claim 2500 VAC is not batch-verified."),
], [
    comp("PS1", "PSU:PS1", "PSU", "hlk", "HLK-5M05", "AC/DC 5 V 1 A isolated module", "S02_PSU_BOARD", 250, 250,
         {1: "L_LOAD", 2: "N_MAINS", 3: "GND", 4: "+5V_PRE"}, status="PENDING_APPROVAL", note="HLK-5M05 pin names/order from PCB netlist."),
    comp("F2_PSU", "PSU:F2", "PSU", "ptc", "1.0A PTC", "Resettable PTC on total 5 V output", "S02_PSU_BOARD", 650, 250,
         {1: "+5V", 2: "+5V_PRE"}, status="PROVISIONAL"),
    comp("D1_PSU", "PSU:D1", "PSU", "tvs", "SMBJ5.0A", "5 V TVS clamp, cathode to +5V", "S02_PSU_BOARD", 1000, 250,
         {1: "+5V", 2: "GND"}, status="PROVISIONAL"),
    comp("C1_PSU", "PSU:C1", "PSU", "cap100u", "100uF 10V", "Bulk capacitor on +5V", "S02_PSU_BOARD", 250, 650,
         {1: "+5V", 2: "GND"}, status="PROVISIONAL"),
    comp("C2_PSU", "PSU:C2", "PSU", "cap100n", "100nF 50V", "Decoupling on +5V", "S02_PSU_BOARD", 650, 650,
         {1: "+5V", 2: "GND"}, status="PROVISIONAL"),
])

# S03 — DC distribution
page("S03_DC_DISTRIBUTION", "DC POWER DISTRIBUTION", "A4", [
    (60, 60, "DC POWER DISTRIBUTION — 5 V RAILS AND RETURN"),
    (60, 90, "PSU +5V is distributed by J5 (carrier), J6 (relay), J7 (PZEM). J5/J6/J7 are on this page."),
    (60, 120, "+5V_PRE is the HLK output before F2. +5V is the protected rail. +5V_IN is the carrier input before JP1."),
    (60, 150, "JP1 is on S04. It must be bridged for PSU operation and opened before USB service power."),
], [
    comp("J5_PSU", "PSU:J5", "PSU", "xh2", "OUT1 CARRIER", "JST-XH 2-pin 5 V output to carrier J8", "S03_DC_DISTRIBUTION", 220, 250,
         {1: "+5V", 2: "GND"}, [3, 4], status="PROVISIONAL"),
    comp("J6_PSU", "PSU:J6", "PSU", "xh2", "OUT2 RELAY", "JST-XH 2-pin 5 V output to relay module", "S03_DC_DISTRIBUTION", 560, 250,
         {1: "+5V", 2: "GND"}, [3, 4], status="PROVISIONAL"),
    comp("J7_PSU", "PSU:J7", "PSU", "xh2", "OUT3 PZEM", "JST-XH 2-pin 5 V output to PZEM, conditional", "S03_DC_DISTRIBUTION", 900, 250,
         {1: "+5V", 2: "GND"}, [3, 4], status="PROVISIONAL", note="OUT3 conditional on PZEM batch/hipot."),
])

# S04 — carrier power input
page("S04_CARRIER_POWER", "CARRIER POWER INPUT AND DECOUPLING", "A4", [
    (60, 60, "CARRIER POWER INPUT — SELV ONLY"),
    (60, 90, "J8 receives +5V_IN from PSU J5. JP1 connects +5V_IN to the carrier +5V rail."),
    (60, 120, "JP1 MUST be open before USB service power. Do not connect USB while mains is energized."),
    (60, 150, "C1/C2 decouple the 5 V rail. C3 is at U9 (S07); C4 is at Q1 (S08)."),
], [
    comp("C1", "CARRIER:C1", "CARRIER", "cap100u", "100uF 10V", "Bulk capacitor at carrier 5 V input", "S04_CARRIER_POWER", 220, 250,
         {1: "+5V", 2: "GND"}, status="PROVISIONAL"),
    comp("C2", "CARRIER:C2", "CARRIER", "cap100n", "100nF 50V", "Decoupling at carrier 5 V input", "S04_CARRIER_POWER", 560, 250,
         {1: "+5V", 2: "GND"}, status="PROVISIONAL"),
    comp("J8", "CARRIER:J8", "CARRIER", "xh2", "5V_IN", "JST-XH 2-pin 5 V input from PSU J5", "S04_CARRIER_POWER", 900, 250,
         {1: "+5V_IN", 2: "GND"}, [3, 4], status="PROVISIONAL"),
    comp("JP1", "CARRIER:JP1", "CARRIER", "jumper2", "5V PSU/USB", "Solder jumper: +5V_IN to +5V", "S04_CARRIER_POWER", 220, 550,
         {1: "+5V_IN", 2: "+5V"}, status="PROVISIONAL", note="Default open; bridge for PSU, open for USB."),
])

# S05 — ESP32
esp_pins = {1: "+3V3", 2: "+3V3", 4: "RELAY_CTRL", 5: "BUTTON", 10: "PZEM_TX_3V3", 11: "PZEM_RX_3V3",
            17: "DS18B20_DQ", 21: "+5V", 22: "GND", 23: "GND", 24: "GND", 44: "GND"}
esp_nc = [3, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35,
          36, 37, 38, 39, 40, 41, 42, 43]
j1a_pins = {1: "+3V3", 2: "+3V3", 4: "RELAY_CTRL", 5: "BUTTON", 10: "PZEM_TX_3V3", 11: "PZEM_RX_3V3",
            17: "DS18B20_DQ", 21: "+5V", 22: "GND"}
j1a_nc = [3, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20]
j1b_pins = {1: "GND", 21: "GND", 22: "GND"}
j1b_nc = list(range(2, 21))
page("S05_ESP32_MAPPING", "ESP32-S3 AND SOCKET MAPPING", "A3", [
    (60, 60, "ESP32-S3-DEVKITC-1 v1.0 — 44-PIN HEADER MAPPING (J1A = DevKit J1, J1B = DevKit J3)"),
    (60, 90, "U1 is the off-board module; J1A/J1B are the carrier 1x22 sockets, 22.86 mm row spacing."),
    (60, 120, "GPIO4 = relay control; GPIO5 = button; GPIO10 = PZEM TX; GPIO11 = DS18B20 DQ; GPIO17/18 = PZEM UART."),
    (60, 150, "GPIO48 onboard RGB is NOT a carrier net. GPIO19/20 native USB reserved. N16R8 flash/PSRAM uses GPIO26-37."),
    (60, 180, "UNVERIFIED: actual module may be a compatible N16R8 board; marking/photo and header fit still required."),
], [
    comp("J1A", "CARRIER:J1A", "CARRIER", "hdr22", "1x22 socket J1", "Carrier socket for DevKit J1 header", "S05_ESP32_MAPPING", 160, 350,
         j1a_pins, j1a_nc, status="PROVISIONAL", note="Socket fit/reverse insertion key unverified."),
    comp("U1", "OFFBOARD:U1", "OFFBOARD", "esp32", "ESP32-S3-DevKitC-1-N16R8", "ESP32-S3 DevKitC-1 v1.0, N16R8 (compatible board possible)", "S05_ESP32_MAPPING", 825, 450,
         esp_pins, esp_nc, status="USER_CONFIRMED", note="Library symbol is N8; pin mapping is v1.0-identical. N16R8 marking unverified."),
    comp("J1B", "CARRIER:J1B", "CARRIER", "hdr22", "1x22 socket J3", "Carrier socket for DevKit J3 header", "S05_ESP32_MAPPING", 1490, 350,
         j1b_pins, j1b_nc, rot=180, status="PROVISIONAL", note="Socket fit/reverse insertion key unverified."),
])

# S06 — PZEM
page("S06_PZEM_MEASUREMENT", "PZEM MEASUREMENT SYSTEM", "A3", [
    (60, 60, "PZEM-004T V4 + 100 A CT — MEASUREMENT AND COMMUNICATION"),
    (60, 90, "L/N voltage sense is taken at PSU TB2 (after fuse/MOV/TCO, before relay). CT clamps L only."),
    (60, 120, "PZEM TTL: TX -> 10k/20k divider -> GPIO18; GPIO17 -> 74HCT125 -> PZEM RX. 5 V TTL, not 3.3 V."),
    (60, 150, "HOLD: PZEM module pin order, CT ratio/orientation, internal isolation, creepage and hipot are UNVERIFIED."),
], [
    comp("U2", "OFFBOARD:U2", "OFFBOARD", "xh8", "PZEM-004T V4", "AC energy meter, 100 A CT, TTL/Modbus", "S06_PZEM_MEASUREMENT", 200, 350,
         {1: "L_LOAD", 2: "N_MAINS", 3: "CT_P", 4: "CT_N", 5: "+5V", 6: "GND", 7: "PZEM_TX_5V", 8: "PZEM_RX_5V"},
         status="DOCUMENTATION_DEFICIENT", note="Pin order [L,N,CT,CT,5V,GND,TX,RX] is a project assumption; verify module marking."),
    comp("CT1", "OFFBOARD:CT1", "OFFBOARD", "xh2", "100A CT", "Split/closed CT, 100 A, clamps L only", "S06_PZEM_MEASUREMENT", 600, 250,
         {1: "CT_P", 2: "CT_N"}, [3, 4], status="DOCUMENTED-EXTERNAL", note="Orientation/ratio unverified."),
    comp("J2", "CARRIER:J2", "CARRIER", "xh4", "PZEM_TTL", "JST-XH 4-pin PZEM TTL connector", "S06_PZEM_MEASUREMENT", 950, 250,
         {2: "PZEM_RX_5V", 3: "PZEM_TX_5V", 4: "GND"}, [1, 5, 6], status="PROVISIONAL", note="Pin 1 intentionally NC."),
    comp("R4", "CARRIER:R4", "CARRIER", "res", "10k", "PZEM TX divider top", "S06_PZEM_MEASUREMENT", 600, 650,
         {1: "PZEM_TX_5V", 2: "PZEM_RX_3V3"}, status="PROVISIONAL"),
    comp("R5", "CARRIER:R5", "CARRIER", "res", "20k", "PZEM TX divider bottom", "S06_PZEM_MEASUREMENT", 950, 650,
         {1: "PZEM_RX_3V3", 2: "GND"}, status="PROVISIONAL"),
])

# S07 — UART level interface
page("S07_UART_LEVEL_INTERFACE", "UART LOGIC-LEVEL INTERFACE", "A4", [
    (60, 60, "UART LOGIC-LEVEL INTERFACE — 74HCT125 + 10k/20k DIVIDER"),
    (60, 90, "Gate 1 only: 1OE# = GND, 1A = PZEM_TX_3V3, 1Y = PZEM_RX_5V. Unused inputs tied GND; unused outputs NC."),
    (60, 120, "PZEM TX 5 V -> R4 10k -> PZEM_RX_3V3 -> R5 20k -> GND -> ESP32 GPIO18. Nominal 3.33 V unloaded."),
    (60, 150, "C3 100 nF at U9 VCC. This is a level shifter, NOT a galvanic isolation barrier."),
], [
    comp("U9", "CARRIER:U9", "CARRIER", "hct125", "74HCT125D", "Quad buffer / level shifter, SOP-14 on DIP adapter", "S07_UART_LEVEL_INTERFACE", 350, 300,
         {1: "GND", 2: "PZEM_TX_3V3", 3: "PZEM_RX_5V", 4: "GND", 5: "GND", 7: "GND", 9: "GND", 10: "GND", 12: "GND", 13: "GND", 14: "+5V"}, [6, 8, 11], status="PROVISIONAL",
         note="Adapter pinout/height unverified."),
    comp("C3", "CARRIER:C3", "CARRIER", "cap100n", "100nF 50V", "Decoupling at U9 VCC", "S07_UART_LEVEL_INTERFACE", 750, 300,
         {1: "+5V", 2: "GND"}, status="PROVISIONAL"),
])

# S08 — relay driver
page("S08_RELAY_DRIVER", "RELAY DRIVER", "A3", [
    (60, 60, "RELAY DRIVER — GPIO4 -> 1k -> AO3400 GATE -> J3 -> K1 INPUT"),
    (60, 90, "R2 100k pulldown and C4 100 nF keep the gate OFF at reset/boot. R1 1k series limits gate current."),
    (60, 120, "Q1 source = GND. Q1 drain = RELAY_IN. J3 pins 3/4 are tied together on the carrier."),
    (60, 150, "K1 is an off-board 2-channel active-LOW module; both inputs are driven together, NOT a linked DPST."),
], [
    comp("R1", "CARRIER:R1", "CARRIER", "res", "1k", "Gate series resistor", "S08_RELAY_DRIVER", 200, 250,
         {1: "RELAY_CTRL", 2: "RELAY_GATE"}, status="PROVISIONAL"),
    comp("R2", "CARRIER:R2", "CARRIER", "res", "100k", "Gate pulldown to GND", "S08_RELAY_DRIVER", 550, 250,
         {1: "RELAY_GATE", 2: "GND"}, status="PROVISIONAL"),
    comp("C4", "CARRIER:C4", "CARRIER", "cap100n", "100nF 50V", "Gate-source capacitor", "S08_RELAY_DRIVER", 900, 250,
         {1: "RELAY_GATE", 2: "GND"}, status="PROVISIONAL"),
    comp("Q1", "CARRIER:Q1", "CARRIER", "ao3400", "AO3400A", "N-channel MOSFET relay driver, SOT-23", "S08_RELAY_DRIVER", 1250, 250,
         {1: "RELAY_GATE", 2: "GND", 3: "RELAY_IN"}, status="PENDING_APPROVAL", note="Verify gate threshold and module input current."),
    comp("J3", "CARRIER:J3", "CARRIER", "xh4", "RELAY", "JST-XH 4-pin relay connector", "S08_RELAY_DRIVER", 200, 650,
         {2: "GND", 3: "RELAY_IN", 4: "RELAY_IN"}, [1, 5, 6], status="PROVISIONAL", note="Pin 1 intentionally NC."),
])

# S09 — output switching
page("S09_OUTPUT_SWITCHING", "OUTPUT SWITCHING AND LOAD INTERFACE", "A4", [
    (60, 60, "OUTPUT SWITCHING — K1 RELAY MODULE CONTACTS"),
    (60, 90, "K1 is a 2-channel module. COM1/NO1 switch L; COM2/NO2 switch N. The two channels are NOT mechanically linked."),
    (60, 120, "L_LOAD/N_MAINS are the PSU TB2 outputs before the relay. LOAD_L/LOAD_N go to X1 socket."),
    (60, 150, "HOLD: relay module pinout, contact rating, weld/lifecycle and 6 A thermal rise are UNVERIFIED."),
], [
    comp("K1", "OFFBOARD:K1", "OFFBOARD", "xh8", "2CH-5V-OPTO-10A", "2-channel 5 V optocoupler relay module, active LOW", "S09_OUTPUT_SWITCHING", 500, 300,
         {1: "+5V", 2: "GND", 3: "RELAY_IN", 4: "RELAY_IN", 5: "L_LOAD", 6: "LOAD_L", 7: "N_MAINS", 8: "LOAD_N"},
         status="DOCUMENTATION_DEFICIENT", note="Pin order [VCC,GND,IN1,IN2,COM1,NO1,COM2,NO2] is a project assumption; verify module."),
])

# S10 — button
page("S10_BUTTON_UI", "PUSH BUTTON AND USER INTERFACE", "A4", [
    (60, 60, "PUSH BUTTON — GPIO5, ACTIVE LOW, 10k PULL-UP"),
    (60, 90, "R8 10k pulls BUTTON to +3V3. SW1 connects BUTTON to GND through J6. Firmware debounce 30-50 ms."),
    (60, 120, "Long press reset requires confirmation. Button must remain safe if the wire opens (pull-up = inactive)."),
], [
    comp("R8", "CARRIER:R8", "CARRIER", "res", "10k", "Button pull-up to +3V3", "S10_BUTTON_UI", 250, 250,
         {1: "+3V3", 2: "BUTTON"}, status="PROVISIONAL"),
    comp("J6", "CARRIER:J6", "CARRIER", "xh2", "BUTTON", "JST-XH 2-pin button connector", "S10_BUTTON_UI", 600, 250,
         {1: "BUTTON", 2: "GND"}, [3, 4], status="PROVISIONAL"),
    comp("SW1", "OFFBOARD:SW1", "OFFBOARD", "switch", "Panel button", "Enclosure push button, momentary, to GND", "S10_BUTTON_UI", 900, 250,
         {1: "BUTTON", 2: "GND"}, status="DOCUMENTED-EXTERNAL", note="Physical button type/rating unverified."),
])

# S11 — external modules
page("S11_EXTERNAL_MODULES", "EXTERNAL MODULES — DS18B20 TEMPERATURE", "A4", [
    (60, 60, "DS18B20 TEMPERATURE MONITOR — GPIO11 / J1A PIN 17"),
    (60, 90, "3.3 V on J1A pins 1/2, DQ on J1A pin 17, GND on J1A pin 22. R9 4.7k pull-up from DQ to +3V3."),
    (60, 120, "Monitoring only. The hardware TCO/fuse remain the safety protection. Missing/invalid sensor blocks ON."),
    (60, 150, "Soldered to existing header pads; no PCB change. 1-Wire wiring and pull-up location must be verified."),
], [
    comp("U10", "OFFBOARD:U10", "OFFBOARD", "ds18b20", "DS18B20", "1-Wire temperature sensor, TO-92 or probe", "S11_EXTERNAL_MODULES", 300, 300,
         {1: "GND", 2: "DS18B20_DQ", 3: "+3V3"}, status="PROVISIONAL", note="Pull-up and cable not on PCB."),
    comp("R9", "OFFBOARD:R9", "OFFBOARD", "res", "4.7k", "DS18B20 1-Wire pull-up to +3V3", "S11_EXTERNAL_MODULES", 700, 300,
         {1: "+3V3", 2: "DS18B20_DQ"}, status="PROVISIONAL"),
])

# S12 — inter-board
page("S12_INTERBOARD_CONNECTIVITY", "INTER-BOARD CONNECTIVITY", "A3", [
    (60, 60, "INTER-BOARD CONNECTIVITY — PSU TO CARRIER, RELAY AND PZEM"),
    (60, 90, "W5V_CARRIER: PSU J5 +5V/GND -> carrier J8 +5V_IN/GND. The cable is represented by a 2-pin net-tie here."),
    (60, 120, "PSU J6 +5V/GND -> K1 VCC/GND. PSU J7 +5V/GND -> U2 +5V/GND. Carrier J3 RELAY_IN -> K1 IN1/IN2."),
    (60, 150, "Carrier J2 PZEM_RX_5V/PZEM_TX_5V/GND -> U2 RX/TX/GND. PZEM L/N sense at PSU TB2. CT -> U2 CT_P/CT_N."),
    (60, 180, "All cables are keyed JST-XH except the DevKit sockets. Pin 1 and latch orientation must be verified."),
], [
    comp("W5V_CARRIER", "OFFBOARD:W5V_CARRIER", "OFFBOARD", "xh2", "W5V_CARRIER cable", "PSU J5 to carrier J8 5 V cable, 0.2 m", "S12_INTERBOARD_CONNECTIVITY", 400, 300,
         {1: "+5V", 2: "+5V_IN"}, [3, 4], status="DOCUMENTED-EXTERNAL", note="Cable links PSU +5V to carrier +5V_IN; GND is the common return. Physical cable not tested."),
])

# S13 — connector pinout (text only)
pin_lines = [
    "J1A / DevKit J1 (1x22 socket, pin 1 left, USB right):",
    "1 +3V3   2 +3V3   3 RST/NC   4 GPIO4/RELAY_CTRL   5 GPIO5/BUTTON",
    "6-9 NC   10 GPIO17/PZEM_TX_3V3   11 GPIO18/PZEM_RX_3V3   12-16 NC",
    "17 GPIO11/DS18B20_DQ (external wire)   18-20 NC   21 +5V   22 GND",
    "",
    "J1B / DevKit J3 (1x22 socket):",
    "1 GND   2-20 NC   21 GND   22 GND",
    "",
    "J2 PZEM_TTL (JST-XH 4): 1 NC   2 PZEM_RX_5V   3 PZEM_TX_5V   4 GND",
    "J3 RELAY (JST-XH 4): 1 NC   2 GND   3 RELAY_IN   4 RELAY_IN",
    "J6 BUTTON (JST-XH 2): 1 BUTTON   2 GND",
    "J8 5V_IN (JST-XH 2): 1 +5V_IN   2 GND",
    "J5/J6/J7 PSU (JST-XH 2): 1 +5V   2 GND",
    "JP1: 1 +5V_IN   2 +5V (bridge for PSU; open for USB)",
    "TB1: 1 N_MAINS   2 L_IN",
    "TB2: 1 N_MAINS   2 L_LOAD",
    "K1 relay module: VCC/GND/IN1/IN2/COM1/NO1/COM2/NO2 (pin order UNVERIFIED)",
    "U2 PZEM: L/N/CT_P/CT_N/+5V/GND/TX/RX (pin order UNVERIFIED)",
    "P1 plug: L/N/PE.  X1 socket: L/N/PE.  PE1: PE stud.",
]
page("S13_CONNECTOR_PINOUT", "COMPLETE CONNECTOR PINOUT", "A3", [
    (60, 60, "COMPLETE CONNECTOR PINOUT — PIN NUMBER, NET AND VERIFICATION"),
    (60, 90, "Pin numbers are PCB pad numbers. For keyed JST-XH, pin 1 is marked on the PCB silkscreen."),
    (60, 120, "Pin order for K1 and U2 is a project assumption and must be confirmed on the received modules."),
    (60, 150, "Connector views: looking into the PCB mating face unless noted. Do not reverse pin numbering."),
] + [(60, 200 + i * 26, line) for i, line in enumerate(pin_lines)], [])

# S14 — cable schedule (text only)
cable_lines = [
    "CABLE / WIRE SCHEDULE (design intent; physical lengths/colors are NOT verified)",
    "WL: P1:L -> TB1:L, 1.5 mm2, 0.20 m, brown, MAINS, HOLD",
    "WN: P1:N -> TB1:N, 1.5 mm2, 0.20 m, blue, MAINS, HOLD",
    "WPE_IN: P1:PE -> PE1:PE, 1.5 mm2, 0.20 m, green/yellow, PE, HOLD",
    "WPE_OUT: PE1:PE -> X1:PE, 1.5 mm2, 0.15 m, green/yellow, PE, HOLD",
    "WL_OUT: TB2:L -> K1:COM1, 1.5 mm2, 0.15 m, brown, MAINS, HOLD",
    "WN_OUT: TB2:N -> K1:COM2, 1.5 mm2, 0.15 m, blue, MAINS, HOLD",
    "WOUT_L: K1:NO1 -> X1:L, 1.5 mm2, 0.10 m, brown, MAINS, HOLD",
    "WOUT_N: K1:NO2 -> X1:N, 1.5 mm2, 0.10 m, blue, MAINS, HOLD",
    "W5V_CARRIER: PSU J5 -> carrier J8, 0.5 mm2, 0.20 m, 2 conductors, SELV, PROVISIONAL",
    "W5V_RELAY: PSU J6 -> K1 VCC/GND, 0.5 mm2, 0.20 m, 2 conductors, SELV, PROVISIONAL",
    "WRELAY: J3 pins 3/4 -> K1 IN1/IN2, 0.25 mm2, 0.15 m, 2 conductors, SELV, PROVISIONAL",
    "W_PZEM_5V: PSU J7 -> U2 +5V/GND, 0.25 mm2, 0.20 m, 2 conductors, SELV, PROVISIONAL",
    "W_TTL: J2 -> U2 TX/RX, 0.25 mm2, 0.20 m, 2 conductors, SELV, PROVISIONAL",
    "W_CT: CT1 -> U2 CT_P/CT_N, 0.25 mm2, 0.20 m, 2 conductors, SELV/mains barrier, HOLD",
    "W_PZEM_L: TB2:L -> U2:L, 0.5 mm2, 0.20 m, brown, MAINS, HOLD",
    "W_PZEM_N: TB2:N -> U2:N, 0.5 mm2, 0.20 m, blue, MAINS, HOLD",
    "",
    "Wire colors are PROPOSED unless the physical harness is measured. PE green/yellow is reserved for PE only.",
    "Mains wire gauge/insulation/termination require a qualified review; 1.5 mm2 is design intent, not a rating.",
]
page("S14_CABLE_HARNESS", "CABLE AND HARNESS REFERENCE", "A3", [
    (60, 60, "CABLE AND HARNESS REFERENCE — DESIGN INTENT, PHYSICAL HARNESS NOT BUILT"),
    (60, 90, "Wire IDs match the static wiring drawing and the wire schedule. Lengths are TO BE CONFIRMED FROM MECHANICAL DESIGN."),
    (60, 120, "Do not cut or terminate mains wires without a qualified person and the approved enclosure/connector set."),
] + [(60, 170 + i * 26, line) for i, line in enumerate(cable_lines)], [])

# S15 — test points
page("S15_TEST_POINTS", "TEST POINTS AND DIAGNOSTIC INTERFACES", "A4", [
    (60, 60, "TEST POINTS — LOW-VOLTAGE DIAGNOSTIC ONLY"),
    (60, 90, "TP1 +5V, TP2 GND, TP4 RELAY_GATE, TP5 BUTTON. Reference ground is TP2/GND."),
    (60, 120, "Do NOT probe mains. Mains measurements require a qualified person, isolated probe and lab procedure."),
    (60, 150, "Test points are not a safety approval and do not prove signal integrity."),
], [
    comp("TP1", "CARRIER:TP1", "CARRIER", "tp", "+5V", "5 V rail test point", "S15_TEST_POINTS", 200, 200,
         {1: "+5V"}, status="PROVISIONAL"),
    comp("TP2", "CARRIER:TP2", "CARRIER", "tp", "GND", "Ground reference test point", "S15_TEST_POINTS", 450, 200,
         {1: "GND"}, status="PROVISIONAL"),
    comp("TP4", "CARRIER:TP4", "CARRIER", "tp", "RELAY_GATE", "MOSFET gate test point", "S15_TEST_POINTS", 700, 200,
         {1: "RELAY_GATE"}, status="PROVISIONAL"),
    comp("TP5", "CARRIER:TP5", "CARRIER", "tp", "BUTTON", "Button signal test point", "S15_TEST_POINTS", 950, 200,
         {1: "BUTTON"}, status="PROVISIONAL"),
])

# S16 — unresolved
unresolved = [
    "U-01 PZEM-004T V4 exact batch, terminal order, CT ratio and internal isolation: HOLD.",
    "U-02 Relay module exact model, VCC/IN1/IN2/GND order, active level and contact rating: HOLD.",
    "U-03 Type F plug/socket and PE stud physical models, creepage and strain relief: UNVERIFIED.",
    "U-04 DS18B20 cable/pull-up location and J1A pin 17 solder joint: NOT BUILT.",
    "U-05 CT orientation and clamp position on L: DOCUMENTED INTENT, not measured.",
    "U-06 JP1 default state and USB/PSU backfeed behavior: DESIGN INTENT, not tested.",
    "U-07 8 A product rating vs 6.3 A fuse holder / 6 A provisional rating: CONFLICT.",
    "U-08 PSU schematic parity/ERC: native PSU schematic not available.",
    "U-09 Mains creepage/clearance, hipot, leakage, PE continuity: NOT TESTED.",
    "U-10 Enclosure material/flame rating, gasket, IP and thermal rise: NOT TESTED.",
]
page("S16_UNRESOLVED_INTERFACES", "UNRESOLVED INTERFACES AND ENGINEERING NOTES", "A4", [
    (60, 60, "UNRESOLVED INTERFACES — DO NOT CONVERT TO VERIFIED CONNECTIONS"),
    (60, 90, "These items are intentionally left as HOLD/UNVERIFIED. They are not hidden in the netlist."),
    (60, 120, "A connection drawn here is DOCUMENTED INTENT, not proof of the physical assembly."),
] + [(60, 170 + i * 30, line) for i, line in enumerate(unresolved)], [])

# S17 — proposed
proposed = [
    "P-01 Add a second, independently switched relay channel for N (currently two channels driven together).",
    "P-02 Replace the PZEM internal isolation with a documented external barrier (B0505S + digital isolator).",
    "P-03 Add a proper PE stud terminal and strain relief to the enclosure drawing.",
    "P-04 Add a 6 A resettable mains breaker or higher-rated fuse holder if the 8 A rating is retained.",
    "P-05 Add an isolated USB/service interlock that physically opens JP1 when the cover is removed.",
    "P-06 Add a hardware watchdog/relay feedback input for observed output state.",
]
page("S17_PROPOSED_EXTENSIONS", "PROPOSED EXTENSIONS — NOT AS-BUILT", "A4", [
    (60, 60, "PROPOSED EXTENSIONS — NOT PART OF THE AS-BUILT DESIGN"),
    (60, 90, "These are engineering recommendations only. They are NOT approved, NOT wired, NOT in the PCB."),
    (60, 120, "Do not merge these nets into the production schematic or BOM without a new design revision."),
] + [(60, 170 + i * 30, line) for i, line in enumerate(proposed)], [])

plan = {"projectId": PROJECT, "schematicName": SCH, "pages": pages}
(OUT / "build_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
print("wrote", OUT / "build_plan.json", "pages", len(pages), "components", sum(len(p["components"]) for p in pages))
