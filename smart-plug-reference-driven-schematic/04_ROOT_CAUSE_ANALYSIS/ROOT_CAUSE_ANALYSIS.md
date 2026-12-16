# ROOT CAUSE ANALYSIS — WHY THE PREVIOUS SCHEMATIC LOOKED WRONG

**Scope:** audit of the A0 unified sheet and the later “optimized” sheet.
**Status:** findings are based on the actual EasyEDA project, exported PDFs,
generator scripts, and measured geometry — not assumptions.

## 1. Coordinate and unit facts (measured)

| Fact | Value | Evidence |
|---|---|---|
| EasyEDA schematic unit | 10 mil = **0.254 mm** | page 4676 × 3304 units = 1189 × 842 mm |
| A0 page | 4676 × 3304 units | project page metadata |
| A1 page | 3304 × 2338 units | page-size probe |
| Typical 0805 resistor body | ~20 × 10 units = **5.1 × 2.5 mm** | `component_geometry.json` |
| HLK-5M05 module body | 70 × 30 units = **17.8 × 7.6 mm** | geometry dump |
| ESP32 module body | 840 × 230 units = **213 × 58 mm** | geometry dump |
| Native label text | **4.42 pt ≈ 1.56 mm** | PDF span measurement |
| Previous A0 component bbox | 3096 × 1587 pt = **1092 × 560 mm** | PDF ref analysis |
| Optimized component bbox | 3047 × 792 pt = **1075 × 279 mm** | PDF ref analysis |

There is **no unit-conversion bug**: 4676 units really is 1189 mm. The
symbols are simply small in absolute terms, and the page is large.

## 2. Actual causes

### 2.1 Placement was a coordinate dictionary, not a connectivity layout

`make_unified_plan.py` and `make_optimized_plan.py` assign fixed `(x, y)`
positions per reference. They do not compute placement from the connectivity
graph. Gaps of 150–300 units (38–76 mm) were used even between a resistor and
its driver transistor. This is why components look isolated and the page is
sparse.

### 2.2 Page size was chosen before the circuit was laid out

The first project was created as A0 (4676 × 3304). The optimized version used
a custom 4676 × 1900 page, but the component positions were still a fixed list,
not a bottom-up layout. The canvas was reduced, but the placement pattern was
not rebuilt from local circuits.

### 2.3 The generator made stubs and labels, not wires

`build_unified_native.js` creates one 80-unit wire per mapped pin and one net
label at its end. It has **no global router**, no obstacle avoidance, and no
pin-to-pin path planning. The `links` array was empty for most of the run; only
7 point-to-point links were added later. That is the direct cause of the
“collection of stubs” appearance.

### 2.4 Native net labels made connectivity correct but visually opaque

The netlist was correct (0 mismatches), but the user had to search for matching
labels across the canvas. A correct netlist is not the same as a traceable
drawing.

### 2.5 Earlier direct-wire attempts failed for a tool-specific reason

Routes that overlapped existing pin stubs merged into the stub wire object.
Deleting the merged ID also deleted the stub, which broke labels and produced
20–39 mismatches. This led to the conservative labels-only strategy. The
correct fix is a **new sheet with no pre-existing stubs**, then a router that
uses pin coordinates and a global occupancy map — not adding wires on top of
the old label network.

### 2.6 Native text size is library-controlled

The source API (`sch_SourcePrimitiveText.add`, `addNetLabel`) has no font-size
option. The 4.42 pt text comes from the library symbol/theme. Reducing the
page helps relative size, but cannot make the absolute text larger without
changing symbols/library or the editor theme.

### 2.7 Functional boundaries were used as a substitute for compaction

The previous optimized version drew large dashed boxes around sparse groups.
The boxes made the empty space more obvious. Boundaries are useful only after
the internal circuit is compact.

## 3. What must change

1. **New schematic sheet with no stubs/labels first.**
2. Place components by local circuit topology, not a reference list.
3. Route primary nets with a global orthogonal router using actual pin
   coordinates and a global occupancy map.
4. Keep labels only for common rails (`GND`, `+5V`, `+3V3`, `+5V_IN`) and
   unresolved interfaces.
5. Size the page after the routed bounding box is known.
6. Accept that native 1.56 mm text cannot reach 2.5 mm without a library/theme
   change; document this as a tool limitation.

## 4. Evidence files

- `unified-system-schematic/05_AUTOMATION/scripts/make_optimized_plan.py`
- `unified-system-schematic/05_AUTOMATION/generated/build_optimized_native.js`
- `unified-system-schematic/05_AUTOMATION/generated/component_geometry.json`
- `unified-system-schematic/04_VALIDATION/LAYOUT_METRICS.json`
- `unified-system-schematic/04_VALIDATION/VISUAL_QA_OPTIMIZED.md`
- `unified-system-schematic/05_AUTOMATION/logs/add_links_power.log`
- `unified-system-schematic/05_AUTOMATION/logs/verify_after_power.log`
