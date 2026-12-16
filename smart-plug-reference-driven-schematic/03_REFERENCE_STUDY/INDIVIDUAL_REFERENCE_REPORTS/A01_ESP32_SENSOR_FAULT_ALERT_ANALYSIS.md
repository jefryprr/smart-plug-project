# A01 — ESP32 SENSOR FAULT ALERT PCB

**Repository:** https://github.com/girishkumarakshay-rgb/esp32-sensor-fault-alert-pcb  
**Commit:** `bf53f9834c6bb7ff4fc0eec08806d439ee5f0423`  
**License:** not declared in repository  
**Local:** `engineering-reference-lab/01_NATIVE_EASYEDA_PROJECTS/A01_ESP32_SENSOR_FAULT_ALERT`

## 1. Files actually inspected

- `README.md` (7,174 bytes)
- `easyeda_files/esp32_sensor_fault_alert_schematic.esch` (19,860 bytes)
- `easyeda_files/esp32_sensor_fault_alert_pcb_layout.epcb` (80,239 bytes)
- `bom/esp32_sensor_fault_alert_bom.csv`
- `images/schematic.png` (245,065 bytes)
- `docs/esp32_sensor_fault_alert_pcb_project_report.pdf`

## 2. Native format findings

The `.esch` file is a **line-oriented JSON array format**, not a zipped project.
Record counts:

| Record | Count |
|---|---:|
| Total lines | 275 |
| `COMPONENT` | 22 |
| `WIRE` | 13 |
| `ATTR` | 229 |
| `FONTSTYLE` | 8 |
| `LINESTYLE` | 1 |
| `JUNCTION` | 0 |

A `WIRE` record contains a **list of orthogonal segments** in one record, e.g.:

```json
["WIRE","e1204",[[410,415,515,415],[410,380,410,415], ...],"st9",0]
```

There is no explicit junction record in this file. Branches are represented by
segments sharing an endpoint. This is important: EasyEDA can infer connectivity
at shared wire endpoints without a separate junction object.

## 3. Layout / readability observations

- 22 components on one sheet; 13 wire records. The component/wire ratio is
  high because one wire record can carry many segments.
- Components are placed by circuit function (ESP32, sensor header, LEDs,
  resistors), not by reference order.
- The schematic image shows compact local groups, direct segmented wires, and
  only a few labels.
- The page is A3/A4 class, so symbols are readable relative to the page.

**Lesson:** multi-segment `WIRE` records plus shared endpoints are sufficient for
a direct-wired schematic; explicit junction objects are not mandatory in this
native format.

## 4. Limitations

- No license file; reuse of source is limited to study, not code copying.
- Native editor open test was **not executed**; format was inspected directly.
- The project is small (22 components) and does not prove a 46-component
  multi-domain layout.

## 5. Applicable technique

Use one native `WIRE` record per net branch with orthogonal segment lists, and
share endpoints instead of relying on a junction API. This directly addresses
the previous API limitation.
