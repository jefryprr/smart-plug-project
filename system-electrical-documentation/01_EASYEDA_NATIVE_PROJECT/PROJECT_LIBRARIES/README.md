# Project Libraries

The native project was built with EasyEDA Pro 4.1.105 system-library devices.
The symbols and footprints used by the placed components are embedded in the
project `.esch2` files; opening the project does not require a separate custom
library.

## Key library devices used

| Function | EasyEDA library device | Notes |
|---|---|---|
| ESP32 DevKit | `ESP32-S3-DEVKITC-1-N8` | N8 symbol, N16R8 pin-compatible; documented deviation |
| 74HCT125 | `74HCT125DB,118` | SOP-14, DIP adapter on PCB |
| MOSFET | `AO3400` | SOT-23 |
| HLK-5M05 | `HLK-5M05` | 4-pin AC/DC module |
| Relay/terminal | `KF129-5.08-2P` | 2-pin 5.08 mm terminal |
| Fuse holder | `BLX-A保险座` | 2-pin |
| MOV | `10D271K` | 2-pin |
| TVS | `SMBJ5.0A` | 2-pin |
| Capacitors | `100uF 10V`, `电容35P-C0805` | 2-pin |
| Resistors | `R0805测试` | 2-pin |
| JST-XH | `XH2.54-2P`, `-3P`, `-4P`, `-8PIN` | generic pin numbers |
| 1x22 socket | `YXY-PZ2.54-1X22PIN-DIP` | 22 pins |
| Button | `SWITCH` | 2-pin |
| Test point | `TP-橘色测试点` | 1-pin |
| DS18B20 | `DS18B20` | 3-pin |
| Jumper | `Jumper2` | 2-pin |

## Limitations

- PZEM, relay module, CT, Type F plug/socket and PE stud use generic connector
  symbols. Pin names are documented by net labels and the static drawings.
- The project has no custom symbol library. This is deliberate: the official
  API's custom-symbol update path returned false in this environment, and the
  project was completed with verified library symbols rather than an
  unverified custom symbol file.
