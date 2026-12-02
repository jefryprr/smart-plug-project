# DS18B20 Integration Verification — 2026-12-02

**Design revision:** `REV_D_CORE_ONLY` + DS18B20 rework  
**Status:** `DIGITAL_COMPLETE` / `PROVISIONAL` / `HARDWARE_VALIDATION_REQUIRED`  
**Scope:** second sensor on the already-ordered PCB and printed enclosure, without PCB copper or enclosure changes.

## 1. What changed

| Area | Change |
|---|---|
| Firmware | `firmware/main/ds18b20.c/.h` 1-Wire/CRC driver on GPIO11; 2 s temperature task in `app_main.c`; `temperature_c` in the core state and telemetry JSON; `temperature_required=true` |
| Contracts | Optional `temperature_c` and `temperature_required` in API/MQTT state schemas and OpenAPI; MQTT fixture updated |
| API | `temperature_c` parsed, stored in `state_json`, and returned in the device summary; no DB migration |
| Simulator | Publishes `temperature_c` (42.5 °C demo value) and uses the shared state fields |
| Web | `TemperatureReading` panel on the device overview; shows valid/invalid and 70 °C warning note |
| Android | Device detail shows the DS18B20 temperature and sensor validity |
| GPIO | GPIO11 / J1A pin 17 = `PIN_TEMP_DS18B20`; optional relay-feedback function dropped |
| BOM | E-060 DS18B20, E-061 4.7 kΩ pull-up, E-062 3-pin JST, E-063 3-wire cable; addendum and procurement rows |
| Docs | Integration guide, ADR-018, safety/architecture/hardware/assembly/status updates |
| Schematic | Page 2 SELV path, page 3 pinout footer, page 4 assembly checklist; PDF regenerated |

No PCB copper, solder mask, pad, via, or enclosure geometry was edited. The sensor is soldered to the existing J1A through-hole pads from the bottom.

## 2. Verification results

| Check | Result | Evidence |
|---|---|---|
| Firmware host core tests | `PASS` — 89 checks, 0 failures | `reports/logs/firmware-host-test.log`, exit `0` |
| ESP-IDF target build | `PASS` — 265,824 bytes (0x40E60), SHA-256 `9D4255E7F8E7112B15CEEB66381C639790A6BE1A8B4D12DE9E29A22D3C275139` | `reports/logs/firmware-idf-build.log`, exit `0` |
| TypeScript typecheck (all workspaces) | `PASS` | `reports/logs/npm-typecheck.log`, exit `0` |
| Node tests (domain, MQTT contract, API, simulator) | `PASS` — 97 tests (36 + 12 + 43 + 6) | `reports/logs/npm-test.log`, exit `0` |
| Production web build | `PASS` | `reports/logs/npm-build.log`, exit `0` |
| Connectivity/BOM/GPIO crosscheck | `PASS` — 7/7 checks | `reports/logs/validate-connectivity.log`, exit `0` |
| Schematic netlist crosscheck | `ALL PASS` | `reports/logs/schematic-verify.log`, exit `0` |

The host test asserts the telemetry JSON contains `"temperature_c":42.50` when the reading is valid. The MQTT contract fixture validates the optional temperature fields.

## 3. Not proven / blocked

- Physical rework has not been performed; no board or sensor was available.
- 1-Wire reset/presence, scratchpad CRC, and a real temperature reading have not been measured on hardware.
- Reference-thermometer comparison, 24 h soak, sensor-removal interlock test, and thermal testing remain `BLOCKED`.
- No isolation, PE, mains, or safety certification test was performed.
- The DS18B20 is monitoring only. The TCO and fuse remain the hardware thermal protection.
- The Android APK was not built; only the TypeScript source was updated.

## 4. Safety position

The DS18B20 is a SELV monitoring sensor. A missing or invalid reading blocks ON in firmware, while OFF remains allowed. This is a monitoring interlock, not a certified thermal-protection function. Do not place the sensor or its cable in the mains zone. Do not energize mains to test the sensor; use USB/bench 3.3 V first.

## 5. Next physical steps

1. Solder the 3-wire cable to J1A pins 1/2 (3.3 V), 17 (GPIO11/DQ), 22 (GND) with the 4.7 kΩ pull-up.
2. Check continuity and isolation before power; confirm DQ idles high.
3. Read the DS18B20 over USB/bench 3.3 V and verify CRC.
4. Compare with a reference thermometer; run a 24 h soak.
5. Remove the sensor and confirm ON is rejected while OFF remains accepted.
6. Record the results and update this report; do not claim safety certification.

## 6. Related files

- `docs/hardware/DS18B20_INTEGRATION.md`
- `docs/decisions/ADR-018-DS18B20-TEMPERATURE.md`
- `bom/DS18B20_ADDENDUM.md`
- `hardware/schematic/SYSTEM_SCHEMATIC.pdf`
- `firmware/main/ds18b20.c`
- `firmware/main/board_config.h`
