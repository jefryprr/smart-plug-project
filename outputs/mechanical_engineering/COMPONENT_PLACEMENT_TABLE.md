# Component Placement Table

Global coordinates in mm. Origin at left-bottom-front outer corner. Status codes: DESIGN_DEFINED, DATASHEET, ESTIMATED, UNVERIFIED, BLOCKED.

| ID | Name | X | Y | Z | Size X x Y x Z | Domain | Status |
|---|---|---:|---:|---:|---|---|---|
| ENC-BOT | Enclosure body, 220 x 120 x 60 mm | 110.0 | 60.0 | 30.0 | 220.0 x 120.0 x 60.0 | MECHANICAL | DESIGN_DEFINED |
| ENC-LID | Enclosure lid, 220 x 120 x 10 mm | 110.0 | 60.0 | 65.0 | 220.0 x 120.0 x 10.0 | MECHANICAL | DESIGN_DEFINED |
| GSK-01 | Silicone gasket 218 x 118 x 1.0 mm | 110.0 | 60.0 | 59.5 | 218.0 x 118.0 x 1.0 | MECHANICAL | DESIGN_DEFINED |
| PCB-CAR | SELV carrier PCB 100 x 70 x 1.6 mm | 55.0 | 60.0 | 8.8 | 100.0 x 70.0 x 1.6 | SELV | DESIGN_DEFINED |
| U1 | ESP32-S3-DevKitC-1 v1.1 (62.7 x 25.4 board) | 41.7 | 46.4 | 19.8 | 62.7 x 25.4 x 5.0 | SELV | DATASHEET |
| SW1 | Tactile switch + printed 56.9 mm plunger | 48.0 | 88.0 | 41.3 | 14.0 x 14.0 x 52.4 | SELV | ENGINEERING_CALCULATION |
| KEY-01 | DevKit reverse-insertion key, left wall | 14.0 | 60.0 | 28.8 | 5.0 x 63.0 x 18.5 | MECHANICAL | DESIGN_DEFINED |
| RGB-01 | Onboard RGB lid light pipe | 48.6 | 40.8 | 44.2 | 5.8 x 5.8 x 46.5 | MECHANICAL | DESIGN_DEFINED |
| PZEM | PZEM-004T V4 energy meter PCB | 130.0 | 60.0 | 19.0 | 31.0 x 74.0 x 18.0 | MAINS | ESTIMATED |
| PZEM-BRK | PZEM mounting bracket 37 x 80 x 2 mm | 130.0 | 60.0 | 9.0 | 37.0 x 80.0 x 2.0 | MAINS | DESIGN_DEFINED |
| CT1 | 100 A split/closed CT clamp | 130.0 | 102.0 | 40.0 | 30.0 x 30.0 x 15.0 | MAINS | ESTIMATED |
| PSU-BOARD | PSU board 50 x 65 mm + HLK-5M05/terminals | 179.0 | 37.5 | 25.0 | 50.0 x 65.0 x 30.0 | MAINS | ESTIMATED |
| PSU-BRK | PSU mounting plate 50 x 65 x 2 mm | 179.0 | 37.5 | 9.0 | 50.0 x 65.0 x 2.0 | MAINS | DESIGN_DEFINED |
| RLY-SHELF | Relay L-shelf 56 x 60.5 x 3 mm | 188.0 | 41.0 | 35.5 | 56.0 x 60.5 x 3.0 | MECHANICAL | DESIGN_DEFINED |
| K1 | 2-channel 5 V optocoupler relay module | 189.0 | 50.0 | 46.2 | 50.0 x 41.0 x 18.5 | MAINS | ESTIMATED |
| PE1 | PE stud / M4 bonding point | 155.0 | 110.0 | 5.5 | 12.0 x 12.0 x 6.0 | MAINS | DESIGN_DEFINED |
| X1 | DV DSMS-2P-16A Schuko surface socket | 196.2 | 94.5 | 35.0 | 42.5 x 45.4 x 45.4 | MAINS | ESTIMATED |
| G1 | M16 cable gland, 5-10 mm cable | 130.0 | 116.0 | 18.0 | 22.0 x 22.0 x 12.0 | MAINS | DATASHEET |
| BAR-01 | Internal mechanical barrier 2 x 100 x 50 mm | 106.0 | 60.0 | 27.5 | 2.0 x 100.0 x 50.0 | MECHANICAL | DESIGN_DEFINED |
| USB-COVER | USB service cover 40 x 26 x 3 mm + lip | 68.0 | 0.0 | 30.0 | 40.0 x 8.0 x 26.0 | MECHANICAL | DESIGN_DEFINED |
| SPACER-M3 | Printed M3 x 1.0 mm carrier spacer | 8.5 | 28.5 | 7.5 | 7.0 x 7.0 x 1.0 | MECHANICAL | DESIGN_DEFINED |

Full CSV: `COMPONENT_PLACEMENT_TABLE.csv`; bounding boxes and rotations: `06_COORDINATE_TABLES/component_placement.json`.