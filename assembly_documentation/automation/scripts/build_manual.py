import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / ".venv" / "Lib" / "site-packages"))
sys.path.append(str(Path(__file__).resolve().parent))
import pymupdf
import drawing_lib as dl

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "assembly_documentation"
DATE = "2026-12-04"
C = DOC / "01_carrier_pcb"
P = DOC / "02_psu_pcb"
X = DOC / "03_combined_documentation"


def simple_pdf(path, title, lines, size=dl.PAGE_A3, footer=None):
    sheet = dl.PDFSheet(path, *size)
    dl.draw_border(sheet)
    sheet.text(15, 22, "SMART-PLUG-V2  |  " + title, size=4.0, bold=True)
    y = 40
    for line in lines:
        if line.startswith("## "):
            y += 3
            sheet.text(15, y, line[3:], size=2.8, bold=True)
            y += 8
        elif line.startswith("- "):
            sheet.text(22, y, "• " + line[2:], size=2.1)
            y += 6
        else:
            sheet.text(15, y, line, size=2.2)
            y += 6
    if footer:
        sheet.text(15, 277, footer, size=1.7)
    sheet.save()
    return path


def cover():
    path = DOC / "_manual/00_Cover.pdf"
    sheet = dl.PDFSheet(path, *dl.PAGE_A3)
    dl.draw_border(sheet)
    sheet.rect(20, 30, 380, 200, width=0.5, color="#000000", fill="#fafafa")
    sheet.text(35, 60, "PCB ENGINEERING ASSEMBLY", size=10, bold=True)
    sheet.text(35, 78, "DOCUMENTATION PACKAGE", size=10, bold=True)
    sheet.text(35, 100, "SMART-PLUG-V2", size=7, bold=True)
    sheet.text(35, 112, "ESP32-S3 IoT Smart Plug — Carrier SELV + PSU REV D", size=3.2)
    sheet.text(35, 130, "Two-board assembly, inspection, and procurement reference", size=2.8)
    sheet.text(35, 145, "For bare PCB assembly. Not a fabrication or energization release.", size=2.6, bold=True)
    sheet.text(35, 165, "Carrier revision: REV_D_CORE_ONLY / FAB_RULES_2026-11-28", size=2.3)
    sheet.text(35, 172, "PSU revision: REV_D_CORE_ONLY", size=2.3)
    sheet.text(35, 179, f"Document date: {DATE}", size=2.3)
    sheet.text(35, 190, "Status: PROVISIONAL — ENGINEERING REVIEW REQUIRED — NOT FOR MAINS ENERGIZATION", size=2.4, bold=True)
    sheet.text(35, 210, "Generated from native KiCad PCB data, not from screenshots or AI illustrations.", size=2.0)
    dl.draw_title_block(sheet, {"project": "SMART-PLUG-V2", "board": "CARRIER + PSU", "title": "COMPLETE ASSEMBLY MANUAL", "drawing_no": "MANUAL-01", "pcb_rev": "CARRIER FAB_RULES 2026-11-28 / PSU REV_D", "doc_rev": "A", "date": DATE, "scale": "NTS", "sheet": "1 / 1", "size": "A3", "source_file": "hardware/kicad/*.kicad_pcb", "source_sha": "SEE SOURCE_HASHES", "status": "PROVISIONAL"}, 280, 260, 125, 27)
    sheet.save()
    return path


def doc_id():
    return simple_pdf(
        DOC / "_manual/01_Document_Identification.pdf",
        "DOCUMENT IDENTIFICATION & SCOPE",
        [
            "## Document",
            "- Title: PCB ENGINEERING ASSEMBLY DOCUMENTATION PACKAGE.",
            "- Project: SMART-PLUG-V2 (ESP32-S3 IoT Smart Plug).",
            "- Boards: Carrier SELV 100 x 70 mm; PSU REV D 50 x 65 mm.",
            "- Revision: Carrier REV_D_CORE_ONLY / FAB_RULES_2026-11-28; PSU REV_D_CORE_ONLY.",
            f"- Date: {DATE}; document revision A.",
            "## Source of truth",
            "- Carrier: hardware/kicad/smartplug.kicad_pcb, SHA-256 BAEEF30F...",
            "- PSU: hardware/kicad/psu_rev_d.kicad_pcb, SHA-256 B02657FE...",
            "- Geometry from KiCad 10.0.8 pcbnew; native SVG/PDF/DXF/STEP exports.",
            "## Scope",
            "- Component identification, purchasing BOM, placement, orientation, soldering maps, step-by-step assembly, inspection.",
            "- Both PCB assembly and selected off-board modules; enclosure references are marked provisional.",
            "## Out of scope",
            "- This is not a fabrication release and not an energization procedure.",
            "- Mains testing, hipot, leakage, PE continuity, thermal, load, and certification are not performed.",
            "- Exact vendor part numbers and 3D models are not claimed where evidence is missing.",
        ],
        footer="Document status: PROVISIONAL. Use with the audit reports and source hashes.",
    )


def revision_history():
    return simple_pdf(
        DOC / "_manual/02_Revision_History.pdf",
        "REVISION HISTORY",
        [
            "## A — 2026-12-04",
            "- Initial assembly documentation package.",
            "- Carrier geometry uses the FAB_RULES_2026-11-28 revision (0.5 mm clearance, 0.8 mm drill, via 1.10/0.80).",
            "- PSU geometry uses the REV_D_CORE_ONLY board with no redesign.",
            "- Generated inventory, BOM, assembly, placement, pad maps, mechanical, orientation, steps, 3D references, and audit reports.",
            "## Open engineering holds",
            "- PSU mains safety and isolation not verified.",
            "- D1 polarity, TB1/TB2 fit, PS1 pinout, PSU C1 part number, and several BOM ratings require confirmation.",
            "- 3D component model library is not installed; populated STEP/STL do not contain validated component models.",
        ],
        footer="Do not treat a document revision as a PCB fabrication revision.",
    )


def overview():
    return simple_pdf(
        DOC / "_manual/03_Project_Overview.pdf",
        "PROJECT OVERVIEW & BOARD RELATIONSHIP",
        [
            "## Two-board architecture",
            "- PSU REV D: mains input, fuse, MOV, thermal cutoff, HLK-5M05 isolated 5 V module, three JST 5 V outputs.",
            "- Carrier SELV: ESP32-S3 DevKitC-1 sockets, 74HCT125 level shift, PZEM UART, relay driver, button input, test points.",
            "## Power and signal relationship",
            "- PSU J5 -> Carrier J8: +5 V / GND.",
            "- PSU J6 -> relay module: +5 V / GND (off-board).",
            "- PSU J7 -> PZEM module: +5 V / GND (off-board).",
            "- Carrier J2 -> PZEM UART; Carrier J3 -> relay inputs; Carrier J6 -> button; Carrier J1A/J1B -> ESP32-S3.",
            "## Safety boundary",
            "- The PSU is a mains board. The carrier is SELV only.",
            "- Do not route mains to the carrier. PE is a separate chassis stud, not a PCB net.",
            "- This package does not approve mains energization. Treat the PSU as HOLD until engineering and lab review.",
        ],
        footer="See the inter-board reference and electrical safety review for net-level details.",
    )


def pcb_identification():
    return simple_pdf(
        DOC / "_manual/04_PCB_Identification.pdf",
        "PCB IDENTIFICATION",
        [
            "## Carrier SELV",
            "- File: hardware/kicad/smartplug.kicad_pcb.",
            "- Size: 100 x 70 mm; 2 layers; FR4 1.6 mm; 1 oz copper.",
            "- 29 footprints: 22 assembled + 3 fiducials + 4 mounting holes.",
            "- 14 vias (1.10/0.80 mm); 121 tracks (0.40/0.60 mm).",
            "- SELV only; no mains. DRC 0/0 at 0.5 mm clearance.",
            "## PSU REV D",
            "- File: hardware/kicad/psu_rev_d.kicad_pcb.",
            "- Size: 50 x 65 mm; 2 layers; FR4 1.6 mm; 2 oz target.",
            "- 19 footprints: 13 assembled + 3 fiducials + 3 mounting holes.",
            "- Contains a 2 mm non-plated routed slot as part of Edge.Cuts.",
            "- MAINS HAZARD. DRC 0/0 from the existing report; safety tests are not performed.",
        ],
        footer="PCB revisions and hashes are listed in SOURCE_HASHES.txt and the title blocks.",
    )


def tools():
    return simple_pdf(
        DOC / "_manual/05_Required_Tools.pdf",
        "REQUIRED TOOLS & CONSUMABLES",
        [
            "## Soldering",
            "- Temperature-controlled soldering iron with fine tip; lead-free solder; no-clean flux.",
            "- Hot air / reflow tool for 0805, SOT-23, SMB, 1206 (or careful hand soldering).",
            "- Tweezers, solder wick, IPA, lint-free swabs, magnification.",
            "## Inspection",
            "- Digital multimeter; continuity and diode test.",
            "- USB microscope or loupe for solder joints and pin 1.",
            "- Isopropyl alcohol and a soft brush for flux removal.",
            "## Mechanical",
            "- M3 screwdrivers, M4 nut driver, torque controlled by hand; nylon washers/spacers.",
            "- Cable ties for the relay shelf; strain relief for cables.",
            "## Safety",
            "- Safety glasses. No mains energization by an untrained user.",
            "- PSU mains/hipot/leakage tests require a qualified person and a lab procedure.",
        ],
        footer="Do not use a mains-powered test fixture without a competent engineer.",
    )


def safety_notice():
    return simple_pdf(
        DOC / "_manual/06_Safety_Notice.pdf",
        "SAFETY NOTICE — READ FIRST",
        [
            "## HOLD — NOT RELEASED FOR ENERGIZATION",
            "- The PSU board contains 230 VAC mains. The carrier is SELV only.",
            "- This package documents assembly and inspection; it does not certify the product.",
            "- Do not connect mains, do not energize, and do not perform hipot/leakage tests unless you are a qualified person with a lab procedure.",
            "## User-level work",
            "- Visual inspection, unpowered continuity on SELV nets, mechanical fit, and component identification.",
            "- Do not touch the PSU primary side. Do not probe mains with a multimeter.",
            "## Evidence limits",
            "- Creepage/clearance to IEC 60664-1 is not verified.",
            "- Fuse/MOV/TCO/terminal ratings, 2 oz thermal rise, PE continuity, isolation, and enclosure flammability are not verified.",
            "- Solder mask is not a creepage/clearance substitute.",
            "- The printed enclosure is a prototype, not a certified electrical enclosure.",
        ],
        footer="If any safety evidence is missing, keep the PSU in HOLD.",
    )


def references_page():
    return simple_pdf(
        X / "references.pdf",
        "REFERENCE DOCUMENTS & SOURCE REGISTER",
        [
            "## Local datasheets copied to references/datasheets",
            "- BLX-A fuse holder (Tayda A-2584).",
            "- HLK-5M05 distributor datasheet.",
            "- JST XH datasheet.",
            "- Handsontec 2-channel relay module drawing.",
            "- Omron B3F tactile switch datasheet.",
            "- SEFUSE SF/E thermal cutoff datasheet (reference; purchased part is generic).",
            "- TDK SIOV varistor standard (reference; purchased part is generic 10D271K).",
            "- ESP32-S3-WROOM-1 datasheet (module reference; DevKitC-1 board is a carrier module).",
            "## Links and evidence",
            "- BOM rows include manufacturer/datasheet URLs in bom/BOM_ELECTRICAL.csv and BOM_MECHANICAL.csv.",
            "- Exact batch certificates, 3D models, and vendor measurements remain UNVERIFIED where noted.",
            "- See audit/MISSING_INFORMATION_REPORT.md and audit/DISCREPANCY_REPORT.md.",
        ],
        footer="Reference inclusion is not an approval of the purchased batch.",
    )


def discrepancy_page():
    return simple_pdf(
        X / "outstanding_discrepancies.pdf",
        "OUTSTANDING DISCREPANCIES & HOLDS",
        [
            "## Critical / HOLD",
            "- PSU mains safety: creepage, clearance, hipot, leakage, PE, thermal, load, and enclosure are not verified.",
            "- D1: board value/footprint is SMBJ5.0A (SMB); BOM also contains E-015 1N4007 (DO-41), which is not used. Verify cathode orientation.",
            "- TB1/TB2: BOM value KF129-2P, PCB footprint Phoenix MKDS 5.08 mm. Body/fit/rating are not proven.",
            "- PSU C1: radial 100 uF/10 V capacitor has no verified BOM row (E-019 is the carrier SMD part).",
            "- PS1/HLK-5M05: pin identities, isolation, and batch certificate are not verified.",
            "## Documentation / procurement",
            "- U9 is a DIP-14 footprint but the device is SOP-14; adapter E-009A is mandatory and must be continuity-checked.",
            "- F1 holder and 5x20 fuse are separate items; the holder is not the fuse.",
            "- 3D component model library is not installed; populated STEP/STL contain no validated component models.",
            "- Carrier B.Silkscreen is empty by design; front silk extends 1.22 mm outside the board at H1/H2.",
            "- Clearance minimum is 0.5 mm, but 95 points are 0.50–0.54 mm when checked at 0.55 mm.",
        ],
        footer="Resolve HOLD items before purchase or assembly. Do not energize mains.",
    )


def build_toc(sections, start_pages):
    path = DOC / "_manual/03_TOC.pdf"
    sheet = dl.PDFSheet(path, *dl.PAGE_A3)
    dl.draw_border(sheet)
    sheet.text(15, 22, "SMART-PLUG-V2  |  TABLE OF CONTENTS", size=4.0, bold=True)
    rows = [["#", "SECTION", "PAGE"]]
    for i, ((title, _path), page) in enumerate(zip(sections, start_pages), 1):
        rows.append([i, title, page])
    dl.draw_table(sheet, rows, 15, 40, [12, 260, 35], row_height=3.8, font_size=1.4)
    dl.draw_title_block(sheet, {"project": "SMART-PLUG-V2", "board": "CARRIER + PSU", "title": "TABLE OF CONTENTS", "drawing_no": "MANUAL-TOC", "pcb_rev": "CARRIER FAB_RULES 2026-11-28 / PSU REV_D", "doc_rev": "A", "date": DATE, "scale": "NTS", "sheet": "1 / 1", "size": "A3", "source_file": "assembly_documentation", "source_sha": "SEE SOURCE_HASHES", "status": "PROVISIONAL"}, 280, 260, 125, 27)
    sheet.save()
    return path


def add_page_numbers(doc):
    for i, page in enumerate(doc, 1):
        rect = page.rect
        x = rect.width / 2 - 12
        y = rect.height - 18
        page.draw_rect(pymupdf.Rect(x - 4, y - 3, x + 28, y + 10), color=None, fill=(1, 1, 1), overlay=True)
        page.insert_text((x, y + 6), str(i), fontsize=8, fontname="helv", color=(0, 0, 0))


def merge(paths, out, numbers=True):
    doc = pymupdf.open()
    for p in paths:
        if not Path(p).exists():
            print("MISSING", p, flush=True)
            continue
        doc.insert_pdf(pymupdf.open(p))
    if numbers:
        add_page_numbers(doc)
    doc.save(out)
    doc.close()
    print("wrote", out, "pages", len(pymupdf.open(out)), flush=True)


def main():
    (DOC / "_manual").mkdir(exist_ok=True)
    cover_pdf = cover()
    docid_pdf = doc_id()
    rev_pdf = revision_history()
    safety_pdf = safety_notice()
    overview_pdf = overview()
    pcb_pdf = pcb_identification()
    tools_pdf = tools()
    refs_pdf = references_page()
    disc_pdf = discrepancy_page()
    combined_catalog = X / "component_identification_catalog.pdf"
    merge([C / "07_component_details/CARRIER_07_Component_Catalog.pdf", P / "07_component_details/PSU_07_Component_Catalog.pdf"], combined_catalog, numbers=False)
    final_checklist = X / "final_assembly_checklist.pdf"
    merge([C / "12_inspection/CARRIER_12_Assembly_Inspection_Checklist.pdf", P / "12_inspection/PSU_12_Assembly_Inspection_Checklist.pdf", X / "electrical_safety_review.pdf"], final_checklist, numbers=False)

    # Merge all connector pages into one reference for the manual.
    connector_pages = []
    for key, base in (("CARRIER", C), ("PSU", P)):
        connector_pages += sorted((base / "10_connector_drawings").glob("*_10_Connector_*.pdf"))
    connector_all = X / "connector_reference_all.pdf"
    merge(connector_pages, connector_all, numbers=False)
    sections = [
        ("Safety notice", safety_pdf),
        ("Project overview", overview_pdf),
        ("PCB identification", pcb_pdf),
        ("Required tools", tools_pdf),
        ("Combined purchasing BOM", X / "combined_purchasing_bom.pdf"),
        ("Component identification catalog", combined_catalog),
        ("Carrier - front assembly", C / "01_assembly_drawings/CARRIER_01_Front_Assembly_A3.pdf"),
        ("Carrier - back assembly", C / "01_assembly_drawings/CARRIER_01_Back_Assembly_A3.pdf"),
        ("Carrier - placement", C / "02_component_placement/CARRIER_02_Component_Placement_A3.pdf"),
        ("Carrier - placement table", C / "02_component_placement/CARRIER_02_Placement_Table_A3.pdf"),
        ("Carrier - front silkscreen", C / "03_silkscreen/CARRIER_03_Front_Silkscreen_Sheet.pdf"),
        ("Carrier - back silkscreen", C / "03_silkscreen/CARRIER_03_Back_Silkscreen_Sheet.pdf"),
        ("Carrier - SMD pad map", C / "04_solder_pad_maps/CARRIER_04_front_smd.pdf"),
        ("Carrier - THT insertion map", C / "04_solder_pad_maps/CARRIER_04_front_tht.pdf"),
        ("Carrier - back solder map", C / "04_solder_pad_maps/CARRIER_04_back_tht.pdf"),
        ("Carrier - jumper/test map", C / "04_solder_pad_maps/CARRIER_04_jumper_tp.pdf"),
        ("Carrier - 1:1 pad map", C / "04_solder_pad_maps/CARRIER_04_Front_Pad_Map_1to1.pdf"),
        ("Carrier - orientation/polarity", C / "05_orientation_and_polarity/CARRIER_05_Orientation_Polarity.pdf"),
        ("Carrier - exploded/stack reference", C / "01_assembly_drawings/CARRIER_01_Exploded_Stack.pdf"),
        ("Carrier - mechanical", C / "06_mechanical_drawings/CARRIER_06_Mechanical_Dimensions.pdf"),
        ("Carrier - 3D bare isometric", C / "09_3d_assembly/CARRIER_3D_Bare_Isometric.pdf"),
        ("Carrier - stage 00 bare board", C / "08_step_by_step_assembly/CARRIER_08_Stage_00_BARE_PCB_IDENTIFICATION.pdf"),
        ("Carrier - stage 01 SMD passives", C / "08_step_by_step_assembly/CARRIER_08_Stage_01_SMD_PASSIVES.pdf"),
        ("Carrier - stage 02 SMD semiconductors", C / "08_step_by_step_assembly/CARRIER_08_Stage_02_SMD_SEMICONDUCTORS.pdf"),
        ("Carrier - stage 03 sockets/IC/test points", C / "08_step_by_step_assembly/CARRIER_08_Stage_03_THT_SOCKETS___IC___TEST_POINTS___JUMPER.pdf"),
        ("Carrier - stage 04 connectors", C / "08_step_by_step_assembly/CARRIER_08_Stage_04_CONNECTORS.pdf"),
        ("Carrier - stage 05 modules/mechanical", C / "08_step_by_step_assembly/CARRIER_08_Stage_05_MODULES___MECHANICAL.pdf"),
        ("Carrier - stage 06 inspection", C / "08_step_by_step_assembly/CARRIER_08_Stage_06_INSPECTION.pdf"),
        ("PSU - front assembly", P / "01_assembly_drawings/PSU_01_Front_Assembly_A3.pdf"),
        ("PSU - back assembly", P / "01_assembly_drawings/PSU_01_Back_Assembly_A3.pdf"),
        ("PSU - placement", P / "02_component_placement/PSU_02_Component_Placement_A3.pdf"),
        ("PSU - placement table", P / "02_component_placement/PSU_02_Placement_Table_A3.pdf"),
        ("PSU - front silkscreen", P / "03_silkscreen/PSU_03_Front_Silkscreen_Sheet.pdf"),
        ("PSU - back silkscreen", P / "03_silkscreen/PSU_03_Back_Silkscreen_Sheet.pdf"),
        ("PSU - SMD pad map", P / "04_solder_pad_maps/PSU_04_front_smd.pdf"),
        ("PSU - THT insertion map", P / "04_solder_pad_maps/PSU_04_front_tht.pdf"),
        ("PSU - back solder map", P / "04_solder_pad_maps/PSU_04_back_tht.pdf"),
        ("PSU - jumper/test map", P / "04_solder_pad_maps/PSU_04_jumper_tp.pdf"),
        ("PSU - 1:1 pad map", P / "04_solder_pad_maps/PSU_04_Front_Pad_Map_1to1.pdf"),
        ("PSU - orientation/polarity", P / "05_orientation_and_polarity/PSU_05_Orientation_Polarity.pdf"),
        ("PSU - exploded/stack reference", P / "01_assembly_drawings/PSU_01_Exploded_Stack.pdf"),
        ("PSU - mechanical", P / "06_mechanical_drawings/PSU_06_Mechanical_Dimensions.pdf"),
        ("PSU - 3D bare isometric", P / "09_3d_assembly/PSU_3D_Bare_Isometric.pdf"),
        ("PSU - stage 00 bare board", P / "08_step_by_step_assembly/PSU_08_Stage_00_BARE_PCB_IDENTIFICATION.pdf"),
        ("PSU - stage 01 SMD", P / "08_step_by_step_assembly/PSU_08_Stage_01_SMD_COMPONENTS.pdf"),
        ("PSU - stage 02 THT", P / "08_step_by_step_assembly/PSU_08_Stage_02_THT_COMPONENTS.pdf"),
        ("PSU - stage 03 connectors", P / "08_step_by_step_assembly/PSU_08_Stage_03_CONNECTORS.pdf"),
        ("PSU - stage 04 module", P / "08_step_by_step_assembly/PSU_08_Stage_04_POWER_MODULE.pdf"),
        ("PSU - stage 05 fuse/mechanical", P / "08_step_by_step_assembly/PSU_08_Stage_05_FUSE___MECHANICAL.pdf"),
        ("PSU - stage 06 inspection", P / "08_step_by_step_assembly/PSU_08_Stage_06_INSPECTION.pdf"),
        ("Connector reference", connector_all),
        ("Inter-board reference", X / "interboard_connection_reference.pdf"),
        ("Final inspection checklist", final_checklist),
        ("Outstanding discrepancies", disc_pdf),
        ("Reference documents", refs_pdf),
    ]
    # TOC needs page numbers; front matter is cover + doc id + revision + TOC.
    start = 5
    starts = []
    for title, path in sections:
        starts.append(start)
        if Path(path).exists():
            start += len(pymupdf.open(path))
    toc_pdf = build_toc(sections, starts)
    final_paths = [cover_pdf, docid_pdf, rev_pdf, toc_pdf] + [p for _t, p in sections]
    merge(final_paths, DOC / "COMPLETE_ASSEMBLY_MANUAL.pdf")
    # Quick start: cover, safety, overview, combined BOM, carrier placement, carrier orientation, carrier steps 00-05, PSU placement/orientation/steps, checklist.
    quick = [cover_pdf, safety_pdf, overview_pdf, X / "combined_purchasing_bom.pdf",
             C / "02_component_placement/CARRIER_02_Component_Placement_A3.pdf",
             C / "05_orientation_and_polarity/CARRIER_05_Orientation_Polarity.pdf",
             C / "08_step_by_step_assembly/CARRIER_08_Stage_00_BARE_PCB_IDENTIFICATION.pdf",
             C / "08_step_by_step_assembly/CARRIER_08_Stage_01_SMD_PASSIVES.pdf",
             C / "08_step_by_step_assembly/CARRIER_08_Stage_02_SMD_SEMICONDUCTORS.pdf",
             C / "08_step_by_step_assembly/CARRIER_08_Stage_03_THT_SOCKETS___IC___TEST_POINTS___JUMPER.pdf",
             C / "08_step_by_step_assembly/CARRIER_08_Stage_04_CONNECTORS.pdf",
             C / "08_step_by_step_assembly/CARRIER_08_Stage_05_MODULES___MECHANICAL.pdf",
             P / "02_component_placement/PSU_02_Component_Placement_A3.pdf",
             P / "05_orientation_and_polarity/PSU_05_Orientation_Polarity.pdf",
             P / "08_step_by_step_assembly/PSU_08_Stage_00_BARE_PCB_IDENTIFICATION.pdf",
             P / "08_step_by_step_assembly/PSU_08_Stage_01_SMD_COMPONENTS.pdf",
             P / "08_step_by_step_assembly/PSU_08_Stage_02_THT_COMPONENTS.pdf",
             P / "08_step_by_step_assembly/PSU_08_Stage_03_CONNECTORS.pdf",
             P / "08_step_by_step_assembly/PSU_08_Stage_04_POWER_MODULE.pdf",
             final_checklist, disc_pdf]
    merge(quick, DOC / "QUICK_START_ASSEMBLY.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
