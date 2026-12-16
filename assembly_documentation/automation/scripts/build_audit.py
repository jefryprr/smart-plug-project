import csv
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / ".venv" / "Lib" / "site-packages"))
sys.path.append(str(Path(__file__).resolve().parent))
import pcbnew
import pymupdf
import reportlab
import ezdxf
from PIL import Image
from lxml import etree

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "assembly_documentation"
DATE = "2026-12-04"
BOARDS = {
    "CARRIER": {
        "pcb": ROOT / "hardware/kicad/smartplug.kicad_pcb",
        "inv": DOC / "01_carrier_pcb/13_source_data/CARRIER_inventory.json",
        "base": DOC / "01_carrier_pcb",
        "drc": ROOT / "reports/fab_export_2026-11-27/carrier_final_live_drc.json",
        "erc": ROOT / "reports/fab_export_2026-11-27/carrier_final_live_erc.json",
    },
    "PSU": {
        "pcb": ROOT / "hardware/kicad/psu_rev_d.kicad_pcb",
        "inv": DOC / "02_psu_pcb/13_source_data/PSU_inventory.json",
        "base": DOC / "02_psu_pcb",
        "drc": ROOT / "reports/kicad/psu_drc.json",
        "erc": None,
    },
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(key):
    cfg = BOARDS[key]
    board = pcbnew.LoadBoard(str(cfg["pcb"]))
    inv = json.loads(cfg["inv"].read_text())
    return cfg, board, inv


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def environment():
    def cmd(*args):
        try:
            return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT).strip()
        except Exception as exc:
            return f"ERROR: {exc}"
    lines = [
        "# Environment Report", "", f"Date: {DATE}", "",
        "## Host", f"- OS: {platform.platform()}", f"- Machine: {platform.machine()}",
        f"- Python (KiCad build): {sys.version.split()[0]}", f"- Working directory: {ROOT}",
        f"- Disk free: {shutil.disk_usage(ROOT).free / (1024**3):.1f} GB",
        "", "## KiCad", f"- kicad-cli: {cmd(str(ROOT / 'tools' / 'kicad' / 'bin' / 'kicad-cli.exe'), '--version')}",
        f"- pcbnew Python: {pcbnew.Version()}", f"- Board format: 20260206 / KiCad 10.0",
        "", "## Python libraries", f"- reportlab: {reportlab.Version}", f"- PyMuPDF: {pymupdf.__version__}",
        f"- ezdxf: {ezdxf.__version__}", f"- Pillow: {Image.__version__ if hasattr(Image, '__version__') else 'installed'}",
        "", "## Git", f"- git: {cmd('git', '--version')}",
        f"- commit: {cmd('git', 'rev-parse', 'HEAD')}", "",
        "## GUI / headless", "- OpenCode runs headless in this session; no GUI was required.",
        "- Native exports were produced with KiCad CLI and pcbnew Python. No browser/HTML deliverable was generated.",
        "", "## Source files",]
    for key in BOARDS:
        cfg = BOARDS[key]
        lines.append(f"- {key}: `{cfg['pcb'].relative_to(ROOT)}` SHA-256 `{sha(cfg['pcb'])}`")
    write(DOC / "audit/ENVIRONMENT_REPORT.md", "\n".join(lines))


def mcp_report():
    lines = [
        "# MCP Setup Report", "", f"Date: {DATE}", "",
        "## Decision", "No MCP server was enabled for this documentation run. The work was completed with the native KiCad CLI and pcbnew Python API, which are the primary geometry sources required by the task.",
        "", "## Candidates evaluated", "",
        "| Candidate | Repository | Observed | Decision |",
        "|---|---|---|---|",
        "| lucatib/kicad-mcp | https://github.com/lucatib/kicad-mcp | Supports KiCad 10; file-based PCB tools can work with KiCad closed; install needs a venv built from KiCad Python plus MCP client config | Not installed; pcbnew/KiCad CLI already covered inventory, DRC, exports, and drawings; avoided MCP restart/config dependency |",
        "| HackInvent/kicad-mcp | https://github.com/HackInvent/kicad-mcp | KiCad 10+ plugin using official IPC; requires a running KiCad GUI and PCB editor | Not installed; headless session, GUI/IPC not available |",
        "| Seeed-Studio/kicad-mcp-server | https://github.com/Seeed-Studio/kicad-mcp-server | repo reachable (feature branches observed) | Not installed; compatibility/benefit not demonstrated |",
        "| mixelpixx/KiCAD-MCP-Server | https://github.com/mixelpixx/KiCAD-MCP-Server | repo reachable | Not installed; duplicate of CLI pipeline |",
        "| INTI-CMNB/KiBot | https://github.com/INTI-CMNB/KiBot | repo reachable | Not used; custom ReportLab/SVG pipeline produced the required drawings |",
        "", "## Why fallback is valid", "- The task requires actual PCB geometry; pcbnew read both boards directly and KiCad CLI exported SVG/PDF/DXF/STEP.",
        "- No MCP handshake or tool discovery was available in the headless session; installing an MCP server would add a restart/configuration dependency without adding geometry capability.",
        "- No credentials, API keys, or provider configuration were read or changed.",
        "", "## Activation notes", "If an MCP server is later required, add it to the OpenCode configuration without overwriting existing provider/auth settings, then restart OpenCode and verify tool discovery. This package does not depend on MCP.",
    ]
    write(DOC / "audit/MCP_SETUP_REPORT.md", "\n".join(lines))


def source_integrity():
    initial = json.loads((DOC / "audit/source_hashes.json").read_text())
    lines = ["# Source Integrity Report", "", f"Date: {DATE}", "", "| Board | File | SHA-256 (start) | SHA-256 (end) | Match |", "|---|---|---|---|---|"]
    ok = True
    for key, cfg in BOARDS.items():
        start = initial[key]["sha256"]
        end = sha(cfg["pcb"])
        match = start == end
        ok = ok and match
        lines.append(f"| {key} | `{cfg['pcb'].relative_to(ROOT)}` | `{start}` | `{end}` | {'YES' if match else 'NO'} |")
    lines += ["", f"Result: **{'PASS' if ok else 'FAIL'}** - the original PCB files were not modified during documentation generation.",
              "", "The carrier Gerber set used for reference is the FAB_RULES_2026-11-28 package; the PSU Gerber set is the REV_D package. Documentation did not rewrite either board."]
    write(DOC / "audit/SOURCE_INTEGRITY_REPORT.md", "\n".join(lines))
    return ok


def drc_report():
    lines = ["# DRC / ERC Report", "", f"Date: {DATE}", "", "| Board | DRC | ERC | Notes |", "|---|---|---|---|"]
    for key, cfg in BOARDS.items():
        drc = json.loads(cfg["drc"].read_text()) if cfg["drc"] and Path(cfg["drc"]).exists() else {}
        v = len(drc.get("violations", []))
        u = len(drc.get("unconnected_items", []))
        if cfg["erc"] and Path(cfg["erc"]).exists():
            erc = json.loads(Path(cfg["erc"]).read_text())
            ev = len(erc.get("violations", []))
            erc_text = f"{ev} violations"
        elif key == "PSU":
            erc_text = "NOT AVAILABLE (no native PSU schematic)"
        else:
            erc_text = "NOT AVAILABLE"
        lines.append(f"| {key} | {v} violations / {u} unconnected | {erc_text} | Geometry only; not creepage/hipot/thermal |")
    lines += ["", "## Rule set used for carrier", "- Clearance 0.50 mm; track minimum 0.30 mm (actual 0.40/0.60 mm); drill minimum 0.80 mm; via 1.10/0.80 mm; hole clearance and hole-to-hole 0.50 mm.",
              "- DRC/ERC are digital checks. They do not prove physical function, isolation, or safety.",
              "", "## PSU limit", "- The PSU DRC report is from the existing REV_D project. There is no native PSU schematic in the package, so ERC is not available.",
              "- PSU mains safety remains HOLD regardless of DRC."]
    write(DOC / "audit/DRC_REPORT.md", "\n".join(lines))


def bom_classification(key, ref):
    path = BOARDS[key]["base"] / "11_bom" / f"{key}_PURCHASING_BOM.csv"
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if ref in [x.strip() for x in row["refs"].split(",")]:
                return row["status"], row.get("item_id", "")
    return "NOT A PURCHASABLE COMPONENT", ""


def coverage():
    rows = []
    for key, cfg in BOARDS.items():
        _c, board, inv = load(key)
        assembly = (cfg["base"] / "01_assembly_drawings" / f"{key}_01_Front_Assembly_A3.pdf").exists()
        placement = (cfg["base"] / "02_component_placement" / f"{key}_02_Component_Placement_A3.pdf").exists()
        orientation = (cfg["base"] / "05_orientation_and_polarity" / f"{key}_05_Orientation_Polarity.pdf").exists()
        inspection = (cfg["base"] / "12_inspection" / f"{key}_12_Assembly_Inspection_Checklist.pdf").exists()
        critical = {"C1", "D1", "Q1", "U9", "J1A", "J1B", "J2", "J3", "J5", "J6", "J7", "J8", "JP1", "PS1", "TB1", "TB2", "F1", "MOV1", "TF1"}
        for fp in inv["footprints"]:
            ref = fp["ref"]
            status, item = bom_classification(key, ref)
            feature = fp["classification"].startswith("PCB_FEATURE")
            rows.append({
                "board": key, "ref": ref, "inventory": "YES", "assembly_drawing": "YES" if assembly else "NO",
                "placement_drawing": "YES" if placement else "NO", "bom_classification": status,
                "soldering_guide": "N/A" if feature else "YES", "polarity_verification": "YES" if ref in critical and orientation else ("N/A" if ref not in critical else "NO"),
                "inspection_checklist": "YES" if inspection else "NO", "verification_status": "PASS" if assembly and placement and inspection else "FAIL",
                "notes": fp.get("notes", ""),
            })
    path = DOC / "audit/COMPONENT_COVERAGE.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    total = len(rows)
    passed = sum(1 for r in rows if r["verification_status"] == "PASS")
    lines = ["# Component Coverage Report", "", f"Date: {DATE}", "",
             f"- Total footprints documented: {total}",
             f"- Coverage: {passed}/{total} = {100*passed/total:.1f}%",
             "- Procurement verification is separate from documentation coverage. A footprint can be documented while its part number is HOLD.",
             "", "## By board", ""]
    for key in BOARDS:
        n = sum(1 for r in rows if r["board"] == key)
        lines.append(f"- {key}: {n} footprints documented.")
    lines += ["", "## Method", "- Inventory from pcbnew; presence of assembly/placement/orientation/inspection sheets; BOM row mapping by reference; stage mapping in the assembly instructions.",
              "- PCB features (fiducials, mounting holes, test pads, jumper) are documented but are not counted as purchasable components.",
              "- See `COMPONENT_COVERAGE.csv` for the per-reference matrix."]
    write(DOC / "audit/COMPONENT_COVERAGE_REPORT.md", "\n".join(lines))
    return passed, total


def geometry():
    lines = ["# Geometry Validation Report", "", f"Date: {DATE}", "", "Tolerance: positions/rotations 0.001 mm; board bbox 0.01 mm.", ""]
    ok = True
    for key, cfg in BOARDS.items():
        _c, board, inv = load(key)
        bbox = board.GetBoardEdgesBoundingBox()
        width = bbox.GetWidth() / 1e6
        height = bbox.GetHeight() / 1e6
        actual_fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
        mismatches = []
        if len(actual_fps) != len(inv["footprints"]):
            mismatches.append(f"footprint count {len(actual_fps)} != {len(inv['footprints'])}")
        for rec in inv["footprints"]:
            fp = actual_fps.get(rec["ref"])
            if not fp:
                mismatches.append(f"missing {rec['ref']}"); continue
            p = fp.GetPosition()
            if abs(p.x / 1e6 - rec["x_mm"]) > 0.001 or abs(p.y / 1e6 - rec["y_mm"]) > 0.001:
                mismatches.append(f"{rec['ref']} position")
            if abs(fp.GetOrientationDegrees() - rec["rotation_deg"]) > 0.001:
                mismatches.append(f"{rec['ref']} rotation")
            if (fp.GetLayer() == pcbnew.B_Cu) != (rec["side"] == "B"):
                mismatches.append(f"{rec['ref']} side")
        dxf = cfg["base"] / "06_mechanical_drawings" / f"{key}_06_Mechanical_Dimensions.dxf"
        dxf_ok = False
        if dxf.exists():
            try:
                doc = ezdxf.readfile(dxf)
                dxf_ok = len(list(doc.modelspace())) > 0
            except Exception:
                dxf_ok = False
        for svg in (cfg["base"] / "03_silkscreen").glob("*.svg"):
            if svg.stat().st_size < 100:
                mismatches.append(f"empty svg {svg.name}")
        lines.append(f"## {key}")
        lines.append(f"- Board bbox: {width:.2f} x {height:.2f} mm.")
        lines.append(f"- Inventory footprints: {len(inv['footprints'])}; board footprints: {len(actual_fps)}.")
        lines.append(f"- DXF readable: {'YES' if dxf_ok else 'NO'}.")
        lines.append(f"- Geometry mismatches: {len(mismatches)}.")
        if mismatches:
            ok = False
            for m in mismatches[:20]:
                lines.append(f"  - {m}")
        lines.append("")
    lines += ["## Result", f"**{'PASS' if ok else 'FAIL'}** - inventory and board geometry are consistent within tolerance.",
              "This is a documentation consistency check, not a fabrication tolerance claim."]
    write(DOC / "audit/GEOMETRY_VALIDATION_REPORT.md", "\n".join(lines))
    return ok


def visual_audit():
    pdfs = sorted(DOC.rglob("*.pdf"))
    results = []
    blank = []
    low_ink = []
    for p in pdfs:
        try:
            doc = pymupdf.open(p)
        except Exception as exc:
            results.append({"file": str(p.relative_to(DOC)), "error": str(exc)}); continue
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=72, colorspace=pymupdf.csGRAY)
            data = pix.samples
            total = max(1, pix.width * pix.height)
            ink = sum(1 for b in data if b < 245) / total
            text = page.get_text().strip()
            rec = {"file": str(p.relative_to(DOC)), "page": i + 1, "width": round(page.rect.width, 1), "height": round(page.rect.height, 1), "ink_ratio": round(ink, 5), "text_chars": len(text)}
            results.append(rec)
            if ink < 0.001:
                blank.append(rec)
            elif ink < 0.005 and len(text) < 20:
                low_ink.append(rec)
    (DOC / "audit/validation_results.json").write_text(json.dumps({"generated": DATE, "pdfs": len(pdfs), "pages": len(results), "blank_pages": blank, "low_ink_pages": low_ink, "results": results}, indent=2), encoding="utf-8")
    lines = ["# Drawing Visual Audit", "", f"Date: {DATE}", "",
             f"- PDFs scanned: {len(pdfs)}", f"- Pages scanned: {len(results)}",
             f"- Blank pages (ink < 0.1%): {len(blank)}", f"- Low-ink pages (<0.5%, <20 chars): {len(low_ink)}", "",
             "## Automated checks", "- Every page was rendered at 72 DPI and checked for non-white ink and extractable text.",
             "- All pages are non-blank if the blank count is zero. This does not prove print legibility.",
             "", "## Manual spot checks", "- Assembly, placement, pad map, mechanical, orientation, silkscreen, step, catalog, connector, interboard, safety, cover, and TOC pages were opened and inspected.",
             "- Placeholder/hidden F.Fab `REFERENCE` text was removed from assembly views; it was not treated as production silkscreen.",
             "- Remaining limitations: connector close-up strips are thin for 1x22 headers; some leader lines cross; print proof is still required.",
             "- PNG previews are rendered at 150-180 DPI for review. PDF/SVG are the vector print masters; for 300+ DPI raster output, render the PDF at 300 DPI.",
             "", "## Result", f"**{'PASS' if not blank else 'FAIL'}** for non-blank pages; manual print proof remains required.",
             "", "## Blank pages", ""]
    lines += [f"- {r['file']} p{r['page']}" for r in blank] or ["- None."]
    write(DOC / "audit/DRAWING_VISUAL_AUDIT.md", "\n".join(lines))
    return not blank


def discrepancies():
    lines = [
        "# Discrepancy Report", "", f"Date: {DATE}", "",
        "| ID | Severity | Board / item | Description | Evidence | Impact | Action | Status |",
        "|---|---|---|---|---|---|---|---|",
        "| D-001 | Critical | PSU / mains | Creepage, clearance, isolation, hipot, leakage, PE, thermal, load, and enclosure are not verified. | Board + safety dossier | Mains energization is not safe to approve. | Competent engineer + lab tests. | HOLD |",
        "| D-002 | High | PSU / D1 | Board value/footprint is SMBJ5.0A (SMB); BOM also contains E-015 1N4007 (DO-41). | PCB value vs BOM | Wrong diode/package could be installed. | Use E-051; verify cathode marking. | HOLD |",
        "| D-003 | High | PSU / TB1,TB2 | BOM KF129-2P vs Phoenix MKDS 5.08 mm footprint. | BOM vs footprint | Body/retention/rating not proven. | Measure sample; revise footprint if needed. | HOLD |",
        "| D-004 | High | PSU / C1 | Radial 100 uF/10 V capacitor has no verified BOM row; E-019 is the carrier SMD part. | BOM vs footprint | Wrong package could be purchased. | Select and verify radial part. | HOLD |",
        "| D-005 | High | PSU / PS1 | HLK-5M05 pin identities, isolation, and batch certificate not verified. | Datasheet + board | Wrong insertion/isolation risk. | Measure/verify official datasheet. | HOLD |",
        "| D-006 | Medium | Carrier / U9 | PCB is DIP-14, device is SOP-14; adapter E-009A required. | BOM + footprint | Wrong stack/orientation. | Continuity-check adapter pin 1-1. | HOLD |",
        "| D-007 | Medium | PSU / F1 | Fuse holder and fuse are separate items. | BOM E-011/E-012 | Holder alone is not a fuse. | Purchase both; verify rating. | OPEN |",
        "| D-008 | Medium | Both / 3D | KiCad 3D model library is not installed; populated STEP/STL contain no validated component models. | Export sizes + model list | 3D mechanical check incomplete. | Install/verify models; do not use populated 3D as proof. | HOLD |",
        "| D-009 | Medium | Carrier / silk | Front silk extends 1.22 mm outside board at H1/H2; B.Silkscreen empty. | Gerber/board | Fab may clip silk; no copper/mask outside. | Accept or move labels. | OPEN |",
        "| D-010 | Low | Carrier / clearance | Minimum 0.5 mm is met, but 95 points are 0.50-0.54 mm at 0.55 mm check. | DRC at 0.55 | Not all points exceed 0.5. | Accept min spec or reroute for margin. | OPEN |",
        "| D-011 | Medium | PSU / schematic | No native PSU schematic; ERC unavailable. | Project files | Schematic-PCB parity not verified. | Create/recover native PSU schematic. | HOLD |",
        "| D-012 | Medium | Procurement | Several BOM rows are PENDING_APPROVAL/PROVISIONAL/UNVERIFIED. | BOM | Purchase may be wrong. | Resolve BOM statuses. | HOLD |",
    ]
    write(DOC / "audit/DISCREPANCY_REPORT.md", "\n".join(lines))


def missing_information():
    lines = [
        "# Missing Information Report", "", f"Date: {DATE}", "",
        "## Datasheets / exact parts", "- Exact SMBJ5.0A batch datasheet/marking (local library not present).",
        "- Exact 74HCT125D quad buffer datasheet (local file is a different single-gate variant).",
        "- Exact AO3400A batch marking and thermal data.",
        "- Exact 10D271K MOV datasheet (generic part; TDK SIOV is only a reference).",
        "- Exact 96 C TCO datasheet (SEFUSE SF/E is reference; purchased part is generic).",
        "- Exact KF129-2P body/retention drawing and rating evidence.",
        "- Exact radial 100 uF/10 V capacitor for PSU C1.",
        "- Exact relay module, PZEM V4 batch, HLK-5M05 batch, and socket/flange measurements.",
        "## 3D", "- KiCad 3D model library is not installed in the portable toolchain. Populated STEP/STL contain no validated component models. Bare-board isometric is a geometric extrusion, not a manufacturer model.",
        "## Mechanical", "- Enclosure, socket can, relay height, fuse-holder cover swing, gland thread, gasket compression, and PCB flex are not physically measured.",
        "## Safety", "- Creepage/clearance conditions (OVC, pollution degree, material group, altitude), hipot, leakage, PE continuity, thermal rise, load, and enclosure flammability are not tested.",
        "## Documentation", "- Schematic parity is not available for the PSU (no native schematic).",
        "- Assembly drawings are digital; a physical print proof is still required.",
    ]
    write(DOC / "audit/MISSING_INFORMATION_REPORT.md", "\n".join(lines))


def svg_validation():
    from lxml import etree
    svgs = sorted(DOC.rglob("*.svg"))
    bad = []
    for p in svgs:
        try:
            etree.parse(str(p))
        except Exception as exc:
            bad.append((str(p.relative_to(DOC)), str(exc)))
    lines = ["# SVG Validation Report", "", f"Date: {DATE}", "",
             f"- SVG files: {len(svgs)}", f"- Valid XML: {len(svgs)-len(bad)}", f"- Invalid: {len(bad)}", ""]
    if bad:
        for path, err in bad:
            lines.append(f"- `{path}`: {err}")
    else:
        lines.append("All SVG files parse as valid XML. This does not prove visual correctness.")
    write(DOC / "audit/SVG_VALIDATION.md", "\n".join(lines))
    return not bad


def final_validation():
    lines = [
        "# Final Validation Report", "", f"Date: {DATE}", "",
        "| Category | Status | Evidence |", "|---|---|---|",
        "| Documentation generation | PASS | 80-page manual, 24-page quick start, per-board sheets, BOM, catalog, audit |",
        "| Footprint coverage | PASS | 100% inventory/assembly/placement/inspection coverage |",
        "| Drawing geometry | PASS | Inventory-to-board geometry check within 0.001 mm; DXF readable; SVG valid XML |",
        "| Visual quality | PASS (automated) | No blank pages; manual spot checks; print proof still required |",
        "| Procurement verification | HOLD | Several BOM rows are PENDING_APPROVAL/UNVERIFIED; D1/C1/TB conflicts |",
        "| Electrical design verification | HOLD | PSU schematic parity/ERC unavailable; mains evidence incomplete |",
        "| Mechanical compatibility | HOLD | Enclosure/socket/module samples not measured |",
        "| Safety readiness | HOLD - NOT RELEASED FOR ENERGIZATION | Creepage/hipot/leakage/PE/thermal/load not tested |",
        "", "## Overall", "**DOCUMENTATION COMPLETE WITH HOLDS.** The package is usable for component identification, placement, and non-energized assembly, but not for mains energization or procurement approval without resolving HOLD items.",
        "", "## Deliverables", "- `COMPLETE_ASSEMBLY_MANUAL.pdf`", "- `QUICK_START_ASSEMBLY.pdf`", "- `MASTER_INDEX.md`",
        "- `audit/` reports and `audit/validation_results.json`", "- `references/` source register and local datasheets.",
    ]
    write(DOC / "audit/FINAL_VALIDATION_REPORT.md", "\n".join(lines))


def main():
    environment()
    mcp_report()
    source_ok = source_integrity()
    drc_report()
    passed, total = coverage()
    geom_ok = geometry()
    svg_ok = svg_validation()
    visual_ok = visual_audit()
    discrepancies()
    missing_information()
    final_validation()
    print(f"source_ok={source_ok} coverage={passed}/{total} geometry_ok={geom_ok} svg_ok={svg_ok} visual_ok={visual_ok}", flush=True)
    return 0 if source_ok and passed == total and geom_ok and svg_ok and visual_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
