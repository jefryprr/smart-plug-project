# DS18B20 Addendum — REV_D_CORE_ONLY + Temperature Sensor

**Status:** `PROVISIONAL` / **MONITORING ONLY** / not safety-rated  
**Date:** 2026-12-02  
**Scope:** add a second sensor without changing the ordered PCB or 3D enclosure.

## Buy list

| ID | Item | Qty | Estimate (IDR) | Notes |
|---|---|---:|---:|---|
| E-060 | DS18B20 digital temperature sensor, TO-92 or 3-wire probe, 3.3 V | 1 | 8,000–25,000 | Prefer a known-brand 3-wire probe; not parasite power |
| E-061 | Resistor 4.7 kΩ, 1%, 1/4 W | 1 | 500 | 1-Wire pull-up DQ → 3.3 V |
| E-062 | JST-XH 3-pin connector + cable | 1 set | 3,000 | Optional; direct solder allowed |
| E-063 | Silicone cable 3-wire, 28–30 AWG, 0.3 m | 1 | 5,000 | Strain relief; keep away from mains |
| E-064 | Heat-shrink / cable tie | 1 | 1,000 | Mechanical retention |

**Estimated total:** Rp17,500–34,500 before shipping.

## Wiring

| DS18B20 | Carrier J1A | Pin |
|---|---|---:|
| VDD | +3V3 | 1 or 2 |
| DQ | GPIO11 | 17 |
| GND | GND | 22 |

Add **4.7 kΩ** from DQ to 3.3 V. Solder to the **bottom of the existing J1A pads**; do not cut traces, drill, or change the PCB.

## Safety

- SELV only; do not place the sensor or cable in the mains zone.
- Monitoring only; the 96 °C TCO and fuse remain the hardware protection.
- A missing/invalid sensor blocks ON in firmware (`temperature_required=true`); OFF remains allowed.
- This is not a certified thermal protection function.

## Firmware/docs

- `firmware/main/ds18b20.c/.h`
- `firmware/main/board_config.h` (`PIN_TEMP_DS18B20 11`)
- `docs/hardware/DS18B20_INTEGRATION.md`
- `docs/decisions/ADR-018-DS18B20-TEMPERATURE.md`
- GPIO map, telemetry/API/dashboard updated.
