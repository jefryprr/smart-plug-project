# REGENERATE — REFERENCE-DRIVEN PACKAGE

## 1. Reference lab

Reference repos and commits are recorded in
`03_REFERENCE_STUDY/REFERENCE_MANIFEST.csv` and
`09_AUTOMATION/dependency_manifest/reference_commits.json`.

To recreate the lab:

```powershell
git clone --depth 1 <repo-url> engineering-reference-lab/<group>/<id>
```

No reference repo is modified. Respect licenses; A01 and B01 have no declared
license and are study-only.

## 2. Coordinate calibration

- EasyEDA schematic unit = 0.254 mm (10 mil).
- Use `eda.sch_SourcePin.getGeometry` for actual pin anchors.
- Never infer pin anchors from component centers.
- Test page sizes: A0 4676×3304, A1 3304×2338, A2 2338×1652.

## 3. Current native project

The delivered project is a copy of the last electrically valid optimized
project:

```text
02_NATIVE_EASYEDA/SMART_PLUG_REFERENCE_DRIVEN_UNIFIED_SCHEMATIC/
```

It has one document (`UNIFIED_OPT`), one sheet (`SHEET_1`), 46 components,
225 pins, 134 mapped, 23 nets, 0 mismatch, 7 direct links.

## 4. Direct wiring status

Direct native links cover 7 nets / 19 endpoints (14.2%). The remaining 48 pins
are label-only. External cable direct coverage is 0%.

This is the blocker: the installed API has no public junction-create method and
no net-aware schematic router. Attempts to add direct wires to the dense label
network produced 20–74 mismatches; the valid netlist was restored.

## 5. Export

The master PDF/SVG/PNG are the exported optimized schematic, renamed for this
package:

```powershell
# native export paths used by the previous valid project
unified-system-schematic/01_MASTER_DRAWING_OPTIMIZED/...
```

## 6. Validation

```powershell
.venv\Scripts\python.exe unified-system-schematic\05_AUTOMATION\scripts\build_optimized_validation.py
.venv\Scripts\python.exe unified-system-schematic\05_AUTOMATION\tests\acceptance_tests_optimized.py
```

The scorecard remains PARTIAL/HOLD; do not mark COMPLETED.
