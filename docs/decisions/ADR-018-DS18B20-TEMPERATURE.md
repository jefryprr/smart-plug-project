# ADR-018: DS18B20 Temperature Sensor on GPIO11

**Status:** Accepted as prototype rework; physical validation `BLOCKED`  
**Date:** 2026-12-02  
**Context:** The course requires a second sensor. The PCB and 3D enclosure are already ordered/printed and must not be changed. The CORE-only build already has `temperature_valid` / `temperature_required` hooks in the portable safety core but no temperature driver.

## Decision

Add a **DS18B20** 1-Wire temperature sensor on **GPIO11 / J1A pin 17**, powered from **3.3 V** (J1A pin 1/2) with **GND** on J1A pin 22 and an external **4.7 kΩ** pull-up from DQ to 3.3 V.

The sensor is **monitoring only**:

- it provides `temperature_c` telemetry and a 70 °C warning log;
- `temperature_required` is true for this build, so a missing/invalid sensor rejects ON;
- the hardware **TCO 96 °C** and fuse remain the safety protection;
- no safety-rated thermal claim is made.

No PCB copper, solder mask, pad, via, or enclosure geometry is changed. The sensor is soldered to the existing J1A through-hole pads from the bottom.

## Why DS18B20

- One GPIO, digital, CRC-protected, low power.
- Common, cheap, available as TO-92 or waterproof probe.
- Fits the existing safety-core temperature hooks.
- Avoids MQ gas-sensor problems: heater power, burn-in, false alarms from flux/IPA/3D-print VOCs, poor behavior in a sealed enclosure.

## Consequences

- Optional relay-feedback function on GPIO11 is dropped.
- Firmware adds `ds18b20.c/.h`, a temperature task, and telemetry field.
- MQTT/API/dashboard carry an optional `temperature_c`.
- Docs, GPIO map, BOM addendum, and assembly notes must be updated.
- Physical rework, sensor read, and 24 h soak remain required.
- A failed sensor blocks ON; this is intentional but must be documented to the user.
- TCO/fuse remain the only safety-rated thermal protection.

## Not changed

- `hardware/kicad/smartplug.kicad_pcb`
- PSU PCB/Gerbers
- enclosure STL/STEP/CadQuery
- mains-side wiring
