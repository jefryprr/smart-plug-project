# CadQuery Source and Regeneration

**CAD:** CadQuery 2.8.0 + OCP, Python 3.11 (`.venv`)  
**Drawing/PDF:** Matplotlib + ReportLab + svglib  
**Validation:** PyMuPDF + trimesh

## Files

| File | Purpose |
|---|---|
| `mechanical_data.py` | Single source of truth: components, holes, fasteners, dimensions, clearance, CSV/JSON exporters |
| `build_drawings.py` | Generates the 16 A3 SVG/PNG/PDF drawing sheets |
| `build_pdf.py` | Builds the main A4/A3 PDF with embedded vector drawings and tables |
| `validate_package.py` | Checks PDF pages, drawings, tables, STL watertightness |

The parametric geometry itself is imported from the existing repository source:

- `hardware/mechanical/source/enclosure.py`
- `hardware/mechanical/source/components.py`
- `hardware/mechanical/source/brackets.py`
- `hardware/mechanical/source/relay_shelf.py`
- `hardware/mechanical/parameters.yaml`

Copies of the source files are kept in this folder for traceability.

## Regenerate

Run from the repository root with the project virtual environment:

```powershell
.venv\Scripts\python.exe outputs\mechanical_engineering\03_CADQUERY_SOURCE\mechanical_data.py
.venv\Scripts\python.exe outputs\mechanical_engineering\03_CADQUERY_SOURCE\build_drawings.py
.venv\Scripts\python.exe outputs\mechanical_engineering\03_CADQUERY_SOURCE\build_pdf.py
.venv\Scripts\python.exe outputs\mechanical_engineering\03_CADQUERY_SOURCE\validate_package.py
```

## Coordinate transform

The CAD source is centred. The document uses global coordinates:

```
X = x_cad + 110
Y = y_cad + 60
Z = z_cad
```

## Important

- The drawings and PDF are generated from the same data model; do not edit the
  drawing numbers manually. Change the data/source and regenerate.
- The package is PROVISIONAL. A successful regeneration is a digital PASS, not a
  physical fit or mains-safety PASS.
- If a measured module differs, update `parameters.yaml` and `components.py`,
  then regenerate and re-run the clearance/PDF validation.
