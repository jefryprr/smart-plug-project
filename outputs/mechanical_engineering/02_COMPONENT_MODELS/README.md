# Component Models

The current package does not redistribute proprietary vendor STEP files. The
mechanical assembly uses **simplified parametric envelopes** from
`hardware/mechanical/source/components.py` and the dimensions in
`parameters.yaml`.

## Model status

| Model | Type | Status | Source |
|---|---|---|---|
| Enclosure body/lid | CadQuery solid | DESIGN_DEFINED | `source/enclosure.py` |
| Gasket, USB cover, key, plunger, light pipe, spacers | CadQuery solid | DESIGN_DEFINED | `source/enclosure.py` |
| PZEM bracket, PSU bracket | CadQuery solid | DESIGN_DEFINED | `source/brackets.py` |
| Relay shelf | CadQuery solid | DESIGN_DEFINED | `source/relay_shelf.py` |
| Carrier PCB | Box envelope | DESIGN_DEFINED | `parameters.yaml` |
| ESP32-S3 DevKitC | Box envelope | DATASHEET outline / ESTIMATED height | Espressif DXF v1.1 + research |
| PZEM-004T V4 | Box envelope | ESTIMATED | research 2.3 |
| HLK-5M05 | Box envelope | DATASHEET | Hi-Link datasheet |
| Relay module | Box envelope | ESTIMATED | research 2.2 |
| Socket | Box/cylinder envelope | ESTIMATED | research 2.1 |
| Cable gland | Box/cylinder envelope | DATASHEET/cart | KSS AG-16 |
| PE stud | Box/cylinder envelope | DESIGN_DEFINED | `parameters.yaml` |
| OLED/RTC/external RGB | **Not modelled** | DEFERRED | not in REV_D BOM |

## What to add when available

1. Vendor STEP for the DV socket, relay module, PZEM V4, HLK-5M05, and M16 gland.
2. Measured PCB thickness and module heights.
3. Actual insert and screw models if a detailed tolerance stack is required.

Do not replace a measured model with a generic catalogue model and claim
`VERIFIED` without checking the actual purchased part.
