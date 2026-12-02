# DS18B20 Temperature Sensor Integration

**Status:** `PROVISIONAL` / **MONITORING ONLY** / not safety-rated  
**Design revision:** `REV_D_CORE_ONLY` + sensor rework  
**Scope:** add a second sensor to the existing, already-ordered PCB and enclosure **without changing PCB copper, solder mask, or 3D-printed parts**.

## 1. Why this sensor

The PZEM-004T is sensor #1 (voltage, current, power, energy). The DS18B20 is sensor #2 (temperature). It is used for enclosure/thermal monitoring and telemetry. It is **not** a replacement for the TCO or fuse.

The firmware already has `temperature_valid` / `temperature_required` state hooks but no driver in the CORE-only build. This integration adds the driver on GPIO11.

## 2. Connection

The carrier already exposes the required pins on **J1A** (1x22 DevKit socket). No new connector footprint is needed.

| DS18B20 | Carrier | J1A pin | Notes |
|---|---|---:|---|
| VDD | +3V3 | 1 or 2 | 3.3 V only; do not use 5 V |
| DQ | GPIO11 | 17 | 1-Wire data; external 4.7 kΩ pull-up to 3.3 V |
| GND | GND | 22 | Common SELV ground |

**Pull-up:** 4.7 kΩ, 1%, 1/4 W between DQ and 3.3 V. Put it in the cable/connector so the PCB does not change.

**Important:** GPIO11 was previously documented as optional relay feedback and is unused in this build. The optional relay-feedback function is dropped.

## 3. Rework, without changing the PCB

The PCB is already ordered/printed. Do **not** cut traces, drill holes, or remove solder mask.

1. Remove the DevKit from the carrier sockets.
2. On the **bottom** of the carrier, solder a 3-wire cable to the pads of J1A:
   - pin 1 or 2 = 3.3 V,
   - pin 17 = GPIO11 / DQ,
   - pin 22 = GND.
3. Use 28–30 AWG silicone wire, fine tip, flux, magnification. Keep heat short; do not lift pads.
4. Add the 4.7 kΩ pull-up between DQ and 3.3 V in the cable or a small 3-pin JST-XH housing.
5. Strain-relieve the cable with a cable tie/heat-shrink; route it away from mains wiring.
6. Inspect for solder bridges; measure continuity and isolation before power.
7. Reinsert the DevKit only with the USB end aligned to the silkscreen.

**Do not** solder to the PSU/mains board. **Do not** put the sensor or cable in the mains zone.

## 4. Mounting

- Use a DS18B20 **TO-92** or a **3-wire waterproof probe**.
- Mount on the **SELV side**: near the relay/PSU, on the carrier, or on the inner enclosure wall.
- Do not place the probe on the TCO, terminal block, or relay contacts.
- Keep the cable away from the 230 VAC wiring and PE stud.
- The enclosure is already printed; no new hole is required. Use a cable tie/heat-shrink or a small printed clip if desired.

If hotspot monitoring is required, that is a **mains-adjacent measurement** and needs a separate isolation/creepage review. For this course build, measure enclosure/SELV ambient only.

## 5. Firmware

- `firmware/main/board_config.h`: `PIN_TEMP_DS18B20 11`.
- `firmware/main/ds18b20.c/.h`: minimal 1-Wire/CRC driver.
- `firmware/main/app_main.c`: dedicated temperature task, 2 s interval; updates `temperature_valid` and `temperature_c`.
- `temperature_required = true`: if the sensor is missing/invalid, ON is rejected by the safety core. OFF remains allowed.
- Warning threshold: 70 °C (log only). TCO/fuse remain the hardware protection.
- Telemetry JSON state includes `temperature_c` (`null` when invalid).
- MQTT/API `DeviceState` carries optional `temperature_c`; dashboard shows the reading.

This is a **monitoring interlock**, not a certified thermal protection function.

## 6. Verification

1. Continuity: 3.3 V, GND, DQ; no short between pins.
2. DQ idle high (~3.3 V) with pull-up.
3. 1-Wire reset/presence and scratchpad CRC pass.
4. Read temperature; compare with a reference thermometer (±0.5 °C typical).
5. 24 h soak: no resets, no relay/PZEM regression.
6. Remove the sensor: ON must be rejected, OFF accepted; reconnect and confirm recovery.
7. Update docs/BOM; do not claim safety certification.

## 7. Safety

- DS18B20 is SELV; keep it off the mains side.
- It does **not** replace the 96 °C TCO or fuse.
- Do not energize mains to test the sensor; use USB/bench 3.3 V first.
- A failed sensor must not be bypassed by shorting DQ to 3.3 V.
- The rework is a prototype modification; inspect and record it.

## 8. Bill of materials addendum

| Item | Qty | Notes |
|---|---:|---|
| DS18B20 TO-92 or 3-wire probe | 1 | 3.3 V, 1-Wire, ±0.5 °C typical |
| 4.7 kΩ 1% 1/4 W resistor | 1 | DQ pull-up to 3.3 V |
| 3-pin JST-XH connector/cable | 1 set | Optional; direct solder allowed |
| 3-wire silicone cable, 0.3 m | 1 | 28–30 AWG |
| Heat-shrink / cable tie | 1 | Strain relief |
