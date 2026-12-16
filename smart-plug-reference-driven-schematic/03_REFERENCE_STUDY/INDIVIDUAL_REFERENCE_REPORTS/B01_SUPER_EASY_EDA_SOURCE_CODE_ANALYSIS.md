# B01 — SUPER EASY EDA SOURCE CODE ANALYSIS

**Repository:** https://github.com/cheewee2000/super-easy-eda  
**Commit:** `a98af21ff56896f91a53240a0ec3ff9b16a4dbff`  
**License:** not declared  
**Local:** `engineering-reference-lab/02_GENERATOR_SOURCE_CODE/B01_SUPER_EASY_EDA`

## 1. Files inspected

- `README.md`, `CLAUDE.md`
- `scripts/generate_epro.py` (30,460 bytes)
- `scripts/easyeda_api.py` (29,258 bytes)
- `scripts/validate_schematic.py`
- `projects/esp32c3_minimal/generate.py`
- `projects/test_epro/generate.py`

## 2. Actual generator API

| Method | Source line | Finding |
|---|---:|---|
| `add_component(lcsc_id, designator, x, y, rotation, mirror)` | 253 | Writes native `COMPONENT` + symbol/device attributes; tracks local pins and transform |
| `add_power(net_name, x, y, rotation)` | 403 | Adds native power symbol; pin at origin |
| `add_net_label(name, x, y, rotation)` | 493 | Adds native net-port symbol |
| `add_wire(points, net=None)` | 564 | Writes one native `WIRE` record containing a list of orthogonal segments |
| `add_junction(x, y)` | 615 | Writes native junction record |
| `get_pin_position(designator, pin)` | 628 | Applies local pin position and **counter-clockwise rotation** |

The rotation formula is explicit:

```python
rx = px*cos(rad) - py*sin(rad)
ry = px*sin(rad) + py*cos(rad)
abs_x = cx + rx
abs_y = cy + ry
```

This is direct evidence that pin coordinates must be transformed from
symbol-local coordinates, not guessed from component centers.

## 3. Direct-wire relevance

`add_wire` is not a stub/label helper. It writes a native wire record with a
full point list, e.g. multiple orthogonal segments in one object. `add_junction`
exists in the writer, but the reference native files inspected (A01/A03) contain
0 explicit junction records; shared endpoints are used instead. This gives two
valid implementations:

1. one `WIRE` record per branch, sharing endpoints; or
2. explicit junction records when the target editor requires them.

## 4. Execution status

`EXECUTION NOT VERIFIED`: the repository's test project depends on
`kicad_sch_api` and an LCSC/network component fetch. The source was inspected,
not executed end-to-end. No claim is made that its `.epro` output opens in
EasyEDA Pro 4.1.105.

## 5. Techniques retained

- Native `WIRE` record with multi-segment orthogonal point lists.
- Explicit pin transform with rotation.
- Separate power/net-label objects.
- Optional junction writer.

## 6. Techniques rejected

- LCSC-only component source: Smart Plug already has a verified system library
  and board-specific symbols; replacing them would change the design.
- Fixed x/y tutorial placement: not acceptable as a final layout.

## 7. Limitation

The writer targets `.epro` (V2 archive), while the installed editor produced
`.eprj3` folder projects. The record grammar is similar but not identical; a
direct port requires format validation against the installed editor.
