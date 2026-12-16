# MASTER REFERENCE ENGINEERING STUDY

**Date:** 2026-12-06  
**Reference lab:** `engineering-reference-lab/`  
**Repositories cloned:** 14 / 14 mandatory (A01–A03, B01, C01–C05, D01, E01–E04)  
**Native files inspected:** A01 `.esch`, A02 `.epro2`, A03 `.epro` (6 sheets)

## 1. Reference inventory and evidence

| ID | Repository | Commit | License | Native evidence | Status |
|---|---|---|---|---|---|
| A01 | ESP32 sensor fault alert | `bf53f98` | none | `.esch` 275 lines, 22 components, 13 wires | REVIEWED |
| A02 | ESP32-S3 USB devboard | `9b6cda2` | MIT | `.epro2` ZIP, `.epru` 6,129 lines | REVIEWED |
| A03 | SkyRizz E32 | `86dca18` | MIT | `.epro` 6 sheets, 469 components, 357 wires | REVIEWED |
| B01 | Super Easy EDA | `a98af21` | none | Python `.epro` writer | REVIEWED |
| C01 | File format V2 | `63f38c2` | none | official PDF/docs | REVIEWED |
| C02 | Format skill | `fd1cfea` | MIT | SKILL.md + validator | REVIEWED |
| C03 | API skill | `3615884` | none | API docs | REVIEWED |
| C04 | Client CLI | `5452c63` | none | CLI docs | REVIEWED |
| C05 | Viewer | `6277485` | MIT | viewer source | REVIEWED |
| D01 | Enhanced schematic skill | `0c4b9a0` | MIT | net-fanout skill | REVIEWED |
| E01–E04 | Four EasyEDA MCPs | see manifest | MIT | README/source | PARTIALLY REVIEWED |
| F | NetworkX/ELK/Graphviz/OR-Tools/Shapely | — | — | docs only | NOT APPLICABLE |

## 2. Native format findings

### A01 — single-sheet `.esch`

- 22 `COMPONENT`, 13 `WIRE`, 229 `ATTR`.
- `WIRE` is a **list of orthogonal segments** in one record:
  `["WIRE","id",[[x1,y1,x2,y2],...],"style",0]`.
- **0 `JUNCTION` records**; branches use shared endpoints.
- 22 components / 13 wire records shows one record can carry many segments.

### A02 — `.epro2` container

- ZIP contains `IMAGE/`, `project2.json`, and `ESP32S3_USB.epru` (1.86 MB).
- `.epru` is line-oriented JSON (`||`), 6,129 lines, 119 `COMPONENT`,
  77 `WIRE`, 121 `PIN`, 1,422 `LINE`.
- The payload mixes schematic and PCB documents; filtering by document UUID is
  required.

### A03 — multi-sheet `.epro`

- ZIP with `SHEET/<uuid>/1..6.esch`, `SYMBOL/*.esym`, `PCB`, `FOOTPRINT`.
- 4,011 records across 6 sheets; 469 `COMPONENT`, 357 `WIRE`, 3,053 `ATTR`.
- PDF has 6 pages, matching 6 native sheets.
- Again **0 explicit junction records** in inspected sheets.

## 3. Generator source findings (B01)

| Function | Line | Finding |
|---|---:|---|
| `add_component` | 253 | writes native component + symbol/device attrs; tracks local pins |
| `add_power` | 403 | native power symbol, pin at origin |
| `add_net_label` | 493 | native net-port symbol |
| `add_wire` | 564 | one native `WIRE` record with multi-segment point list |
| `add_junction` | 615 | optional junction writer |
| `get_pin_position` | 628 | local pin + CCW rotation transform |

The pin transform is explicit:

```python
rx = px*cos(rad) - py*sin(rad)
ry = px*sin(rad) + py*cos(rad)
abs_x = cx + rx; abs_y = cy + ry
```

This is the correct way to get pin anchors; the previous generator did use
`getGeometry`, so coordinate extraction was not the root failure.

## 4. Net-fanout limitation (D01)

`SKILL.md` line 4–6 instructs “fan out all pins to net flags/ports with short
connecting wires”; line 20–21 says the result is “ready for the user to route
connections manually.” This is exactly the previous Smart Plug failure mode:
134 stubs + net labels, only 7 direct links. D01 must not be used as the final
method.

## 5. Benchmark metrics

| Metric | A01 | A03 | Previous Smart Plug | Optimized Smart Plug |
|---|---:|---:|---:|---:|
| Sheets | 1 | 6 | 1 | 1 |
| Components | 22 | 469 | 46 | 46 |
| Wire records | 13 | 357 | 141 (7 direct + 134 stubs) | 141 |
| Components per sheet | 22 | ~78 | 46 | 46 |
| Junction records | 0 | 0 | 0 | 0 |
| Text/ATTR records | 229 | 3,053 | ~1,300 | ~1,200 |
| Direct-wire ratio (approx.) | high (13 wires/22 comps) | high (357/469) | 7/23 nets | 7/23 nets |

The references achieve direct wiring with **multi-segment WIRE records**, not
with more junction objects. The previous Smart Plug has a comparable component
count to one A03 sheet but a much lower direct-wire ratio.

## 6. Official API/format findings

- Coordinate unit: **0.01 inch = 10 mil = 0.254 mm** (D01 line 41, C01 docs).
- Native wires require orthogonal segments; `addWire` accepts a point list.
- `eda 0.3.78` exposes `addNetLabel`, `addWire`, `getGeometry`, `getNetlist`,
  `sch_Drc.check`, but **no public junction-create method**.
- The native record format supports multiple segments per `WIRE`, and branch
  connectivity can be represented by shared endpoints; explicit junction
  records are optional in the inspected projects.
- The official CLI is the most reliable execution engine in this environment;
  MCPs were not installed/tested.

## 7. MCP comparison

See `MCP_CAPABILITY_MATRIX.csv`. All four MCPs are **NOT TESTED**; only
README/source presence was reviewed. No claim is made that they can create
direct wires or junctions in EasyEDA Pro 4.1.105. The official CLI + extension
API remains the primary engine.

## 8. Techniques selected

1. Native multi-segment `WIRE` per branch (A01/B01).
2. Actual pin anchors from `getGeometry` / B01 transform.
3. Functional local clusters with direct wires.
4. Net labels only as identity on already-connected wires or common rails.
5. Page size after content bounds; no fixed A0-first placement.

## 9. Techniques rejected

1. D01 net fanout as final output.
2. Fixed module boxes with 100+ unit padding.
3. Uniform grid placement by reference list.
4. Net-label-only external connections.
5. Multi-sheet A03 architecture for the single-sheet deliverable.

## 10. Implementation decision

The reference evidence supports a **record-level direct-wire writer** or a
native API writer that emits multi-segment wires with shared endpoints. The
installed API can do the wires but not a global router; a full 46-component
direct routing pass still requires a router or manual GUI session. This is the
remaining blocker documented in `11_IMPLEMENTATION_DECISIONS.md`.

## 11. What was not executed

- Native editor open of A01/A02/A03: `NOT EXECUTED` (format/PDF inspected).
- B01 generator execution: `NOT VERIFIED` (dependency/network).
- MCP installation: `NOT TESTED`.
- Professional manufacturer schematics beyond the provided repositories:
  `NOT EXECUTED` in this pass.
