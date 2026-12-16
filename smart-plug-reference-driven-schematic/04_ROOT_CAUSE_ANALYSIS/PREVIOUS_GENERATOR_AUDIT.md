# PREVIOUS GENERATOR AUDIT

**Audited files**

- `unified-system-schematic/05_AUTOMATION/scripts/make_optimized_plan.py`
- `unified-system-schematic/05_AUTOMATION/generated/build_optimized_native.js`
- `unified-system-schematic/05_AUTOMATION/scripts/add_optimized_links.js`
- `unified-system-schematic/05_AUTOMATION/scripts/add_optimized_links2.js`
- `unified-system-schematic/05_AUTOMATION/scripts/route_direct_nets*.py`

## Findings

| Observation | Evidence | Impact |
|---|---|---|
| Fixed `(x,y)` dictionary placement | `make_optimized_plan.py` POS map | components placed by list, not connectivity |
| 55-unit stub + net label at every mapped pin | `build_optimized_native.js` STUB/label loop | visual “stub field”; only 7 direct links |
| No global router | no route graph/A* in build script | inter-subsystem paths are label-only |
| A0-style fixed canvas | page 4676×1900 before final bounds | unused whitespace |
| 10-unit pin pitch on U1/U2/connectors | `component_geometry.json` | adjacent labels merge/short if direct stubs added |
| Direct links only for 7 nets | `add_optimized_links*.js` | 19/134 endpoints direct (14.2%) |
| Net-label-only external wiring | cable schedule is table only | 0% external direct coverage |
| Title block template A4 | `.esch2` title block part | cosmetic page-size mismatch (fixed later) |

## Comparison with D01

D01 `SKILL.md` explicitly instructs “fan out all pins … with short connecting
wires” and calls the result “ready for the user to route connections manually.”
The previous generator follows that pattern. This is the primary visual root
cause, not a coordinate conversion bug.

## Comparison with B01

B01 `add_wire` writes one native `WIRE` record with a multi-segment point list.
The previous generator writes one 55-unit segment per pin and a label. It never
uses the multi-segment wire capability for the main nets.

## Correction required

Replace the stub/label loop with a net-level writer:

1. one multi-segment native wire per net branch;
2. pin anchors from `getGeometry`;
3. shared endpoints or explicit junction records;
4. labels only as annotations/common rails;
5. route before page sizing.
