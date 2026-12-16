# Hardware–Firmware Comparison

Date: 2026-12-06

Source: `firmware/main/board_config.h`, `hardware/interfaces/gpio_map.csv`,
`hardware/carrier/netlist.csv`, EasyEDA native netlist.

| Firmware define | GPIO | DevKit header | Carrier net | EasyEDA net | Result |
|---|---|---|---|---|---|
| PIN_RELAY_CTRL | 4 | J1A pin 4 | RELAY_CTRL | RELAY_CTRL | PASS |
| PIN_BUTTON | 5 | J1A pin 5 | BUTTON | BUTTON | PASS |
| PIN_PZEM_TX | 17 | J1A pin 10 | PZEM_TX_3V3 | PZEM_TX_3V3 | PASS |
| PIN_PZEM_RX | 18 | J1A pin 11 | PZEM_RX_3V3 | PZEM_RX_3V3 | PASS |
| PIN_TEMP_DS18B20 | 11 | J1A pin 17 (wire) | DS18B20_DQ | DS18B20_DQ | PASS |
| PIN_STATUS_RGB | 48 | onboard, not a carrier net | — | NC | PASS (by design) |

## Result

- 5 external GPIO assignments match the carrier netlist and the EasyEDA netlist.
- GPIO48 is the onboard WS2812 and is intentionally not a carrier net.
- The firmware does not prove the physical wiring; it only matches the design intent.
- The DS18B20 DQ wire is soldered to J1A pin 17 and is not a PCB copper net.
- Relay module active-LOW assumption must be verified on the received module.
