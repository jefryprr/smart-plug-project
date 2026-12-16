#!/usr/bin/env python3
"""Generate the coursework DOCX files for the smart-plug project.

Run with the system Python that has python-docx:
  python scripts/generate_coursework_docs.py

The PDF conversion is done separately with Word COM.
"""
from __future__ import annotations

import copy
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path.cwd()
TEMPLATES = ROOT / "LAPORAN MATA KULIAH"
ASSETS = ROOT / "reports" / "coursework_assets"
OUT = ROOT / "LAPORAN MATA KULIAH" / "HASIL"
OUT.mkdir(parents=True, exist_ok=True)

KELAS = "TE - 08 - A"
DOSEN = "Slamet Indriyanto, S.T., M.T."
COURSE = "Sistem Internet of Things"
TEAM = [
    ("Jefry Pratama", "jefrypratama@student.telkomuniversity.ac.id", "Ketua Tim / Integrasi Hardware-Firmware"),
    ("Maulana Muhammad Haikal", "maulanamuhammadhaikal@student.telkomuniversity.ac.id", "Hardware, PCB, dan Catu Daya"),
    ("Sreng Mengdion", "srengmengdion@student.telkomuniversity.ac.id", "Firmware, API, dan Antarmuka"),
    ("Farid Novianto", "faridnovianto@student.telkomuniversity.ac.id", "Mekanik, Enclosure, dan Pengujian"),
]
AUTHORS = [name for name, _, _ in TEAM]
TITLE_LINES = [
    "Rancang Bangun Smart Plug",
    "Berbasis ESP32-S3",
    "dengan Pemantauan Daya PZEM-004T",
    "dan Kendali Relay Dua Kanal",
]


def set_run_font(run, name="Times New Roman", size=10, bold=None, italic=None):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


def caps_off(run):
    rpr = run._element.get_or_add_rPr()
    caps = rpr.find(qn("w:caps"))
    if caps is None:
        caps = OxmlElement("w:caps")
        rpr.append(caps)
    caps.set(qn("w:val"), "0")
    small = rpr.find(qn("w:smallCaps"))
    if small is not None:
        small.set(qn("w:val"), "0")


def copy_header(doc: Document, template: Path) -> None:
    source = Document(template)
    src_header = source.sections[0].header
    dst_header = doc.sections[0].header
    for child in list(dst_header._element):
        dst_header._element.remove(child)
    for child in src_header._element:
        dst_header._element.append(copy.deepcopy(child))
    hp = dst_header.paragraphs
    if len(hp) >= 2 and len(hp[0].runs) >= 2 and len(hp[1].runs) >= 3:
        hp[0].runs[0].text = "Kelas "
        hp[0].runs[1].text = KELAS
        hp[1].runs[0].text = COURSE
        hp[1].runs[1].text = ""
        hp[1].runs[2].text = ""
        for paragraph in hp[:2]:
            for run in paragraph.runs:
                set_run_font(run, "Times New Roman", 8, bold=False)
                caps_off(run)
                run.font.highlight_color = None


def new_report(template_name: str) -> Document:
    template = TEMPLATES / template_name
    doc = Document(template)
    body = doc.element.body
    for child in list(body):
        if child.tag.endswith("sectPr"):
            continue
        body.remove(child)
    copy_header(doc, template)
    # Logo only on the first page.
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.add_run().add_picture(str(ASSETS / "logo.png"), width=Inches(1.10))
    return doc


def add_title_block(doc: Document) -> None:
    p = doc.add_paragraph(style="JTECE Heading")
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    for index, line in enumerate(TITLE_LINES):
        if index:
            p.add_run().add_break()
        run = p.add_run(line)
        set_run_font(run, "Times New Roman", 21)

    p = doc.add_paragraph(style="JTECE Author")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for index, name in enumerate(AUTHORS, start=1):
        if index > 1:
            p.add_run(", ")
        run = p.add_run(name)
        set_run_font(run, "Times New Roman", 11)
        sup = p.add_run(str(index))
        set_run_font(sup, "Times New Roman", 8)
        sup.font.superscript = True

    for line in [f"Dosen : {DOSEN}", f"Mata Kuliah : {COURSE}"]:
        p = doc.add_paragraph(line, style="JTECE Author")
        for run in p.runs:
            set_run_font(run, "Times New Roman", 10)

    p = doc.add_paragraph(style="JTECE Affiliation")
    p.add_run("Telkom University Purwokerto")
    p.add_run("\nJL. D.I. Panjaitan 128, Purwokerto")

    p = doc.add_paragraph(style="JTECE email")
    for index, (_, email, _) in enumerate(TEAM, start=1):
        if index > 1:
            p.add_run(", ")
        sup = p.add_run(str(index))
        set_run_font(sup, "Times New Roman", 7)
        sup.font.superscript = True
        run = p.add_run(email)
        set_run_font(run, "Times New Roman", 9)


def add_abstract(doc: Document, text: str, keywords: str) -> None:
    p = doc.add_paragraph("Abstrak", style="JTECE abstract title")
    p = doc.add_paragraph(text, style="JTECE abstract")
    p.paragraph_format.space_after = Pt(4)
    p = doc.add_paragraph(style="JTECE Keyword List")
    run = p.add_run("Kata kunci: ")
    set_run_font(run, "Times New Roman", 9, bold=True)
    run = p.add_run(keywords)
    set_run_font(run, "Times New Roman", 9)


_SUB_COUNT = 0


def heading(doc: Document, text: str, level: int = 2) -> None:
    global _SUB_COUNT
    if level == 2:
        _SUB_COUNT = 0
        doc.add_paragraph(text, style="JTECE Heading 2")
        return
    _SUB_COUNT += 1
    label = chr(64 + _SUB_COUNT)
    p = doc.add_paragraph(f"{label}. {text}")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    for run in p.runs:
        set_run_font(run, "Times New Roman", 10, bold=True)


def body(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text, style="Text")
    p.paragraph_format.space_after = Pt(0)
    for run in p.runs:
        set_run_font(run, "Times New Roman", 10)


def numbered(doc: Document, items: list[str]) -> None:
    for index, item in enumerate(items, start=1):
        p = doc.add_paragraph(f"{index}) {item}", style="Text")
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        for run in p.runs:
            set_run_font(run, "Times New Roman", 10)


def figure(doc: Document, path: Path, caption: str, width_in: float) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Inches(width_in))
    cap = doc.add_paragraph(caption, style="JTECE Figure Title")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER


def shade(cell, fill: str = "E7E6E6") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def cell_text(cell, text: str, bold: bool = False, size: int = 9, font: str = "Times New Roman", align=WD_ALIGN_PARAGRAPH.CENTER) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(text)
    set_run_font(run, font, size, bold=bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def table(doc: Document, caption: str, headers: list[str], rows: list[list[str]], widths: list[float] | None = None) -> None:
    cap = doc.add_paragraph(caption, style="JTECE Table Title")
    cap.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for i, h in enumerate(headers):
        cell_text(t.rows[0].cells[i], h, bold=True)
        shade(t.rows[0].cells[i])
    header_pr = t.rows[0]._tr.get_or_add_trPr()
    header_flag = OxmlElement("w:tblHeader")
    header_flag.set(qn("w:val"), "true")
    header_pr.append(header_flag)
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cell_text(cells[i], value)
    for row in t.rows:
        tr_pr = row._tr.get_or_add_trPr()
        no_split = OxmlElement("w:cantSplit")
        tr_pr.append(no_split)
    # Keep the whole table on one page instead of leaving a stray header row.
    for row in t.rows[:-1]:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.keep_with_next = True
    if widths:
        for row in t.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    # small spacer after table
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(0)


def references(doc: Document, refs: list[str]) -> None:
    doc.add_paragraph("Referensi", style="JTECE Reference Title")
    for index, ref in enumerate(refs, start=1):
        p = doc.add_paragraph(f"[{index}] {ref}", style="JTECE References")
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        for run in p.runs:
            set_run_font(run, "Times New Roman", 8)


REFS = [
    "Espressif Systems, ESP32-S3-DevKitC-1 User Guide, version 1.0, 2023. [Online]. Available: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.0.html",
    "Peacefair, PZEM-004T V4 AC Energy Meter Module Datasheet, 2022.",
    "Hi-Link, HLK-5M05 AC-DC 5 V 1 A Power Module Datasheet, 2021.",
    "Handsontec, 2 Channel 5 V Optical Isolated Relay Module User Guide, 2020.",
    "Phoenix Contact, MKDS 1,5/2-5,08 PCB Terminal Block Datasheet, 2023.",
    "Littelfuse, 215 Series 5 x 20 mm Time-Lag Fuse Datasheet, 2023.",
    "SEFUSE, SF/E Series Thermal Cutoff Datasheet, 2022.",
    "JST, XH Series Connector Datasheet, 2023.",
    "International Electrotechnical Commission, IEC 60664-1: Insulation Coordination for Equipment Within Low-Voltage Supply Systems, Geneva, 2020.",
    "International Electrotechnical Commission, IEC 60884-1: Plugs and Socket-Outlets for Household and Similar Purposes, Geneva, 2022.",
    "Espressif Systems, ESP-IDF Programming Guide, 2024. [Online]. Available: https://docs.espressif.com/projects/esp-idf/",
]


# ---------------------------------------------------------------- Proposal ---
def build_proposal() -> Path:
    doc = new_report("Template-Proposal.docx")
    add_title_block(doc)
    add_abstract(
        doc,
        "Smart plug menjadi salah satu perangkat IoT yang banyak digunakan untuk memantau dan mengendalikan beban listrik rumah tangga. Sebagian besar produk yang tersedia di pasaran hanya menyediakan fungsi sakelar, sedangkan pemantauan daya dan integrasi lokal masih terbatas. Penelitian ini merancang smart plug berbasis ESP32-S3 DevKitC-1 N16R8 yang dilengkapi PZEM-004T V4 dengan CT 100 A, modul relay dua kanal, dan catu daya HLK-5M05 5 V/1 A. Rangkaian daya ditempatkan pada PSU board 50 x 65 mm dengan fuse 6,3 A, MOV 275 V, thermal cutoff 99 C, dan terminal 5,08 mm. Rangkaian kontrol ditempatkan pada carrier SELV 100 x 70 mm. Enclosure 220 x 120 x 70 mm dirancang untuk pencetakan 3D dan memberi ruang pemisahan antara area mains dan SELV. Firmware menangani pembacaan PZEM melalui UART, kontrol relay aktif-LOW yang aman saat boot, tombol fisik, serta koneksi Wi-Fi ke API dan MQTT. Metode penelitian mencakup perancangan arsitektur, desain schematic dan PCB, pembuatan enclosure, implementasi firmware, serta pengujian fungsi, kalibrasi, termal, dan keselamatan. Prototipe diharapkan mampu mencatat konsumsi daya, menampilkan data secara real-time, dan mengendalikan beban hingga 6 A pada beban elektronik/SMPS.",
        "smart plug, ESP32-S3, PZEM-004T, relay, Internet of Things",
    )

    heading(doc, "Pendahuluan")
    body(doc, "Pemakaian listrik di rumah tangga sering tidak terpantau. Pemilik rumah mengetahui total tagihan bulanan, tetapi tidak tahu perangkat mana yang paling banyak mengonsumsi energi. Informasi itu berguna untuk mengatur waktu pemakaian, mengganti perangkat yang boros, dan memantau beban yang seharusnya tidak menyala.")
    body(doc, "Smart plug dapat menjadi titik ukur dan titik kendali pada satu stopkontak. Perangkat ini berada di antara stopkontak dinding dan beban, sehingga dapat mengukur tegangan, arus, daya, serta energi, lalu memutus atau menyambung aliran listrik. Kami merancang smart plug yang memadukan fungsi tersebut dengan koneksi Wi-Fi, tombol fisik, dan antarmuka web serta Android.")
    body(doc, "Banyak produk komersial menonjolkan aplikasi cloud, sedangkan data mentah dan kontrol lokal terbatas. Kami memilih pendekatan yang tetap dapat dioperasikan dari tombol fisik dan API lokal, dengan MQTT sebagai jalur komunikasi utama. Dengan cara ini, perangkat tetap berguna saat internet tidak tersedia dan data pengukuran dapat diakses dari jaringan rumah.")
    body(doc, "Rancangan ini menggunakan ESP32-S3 DevKitC-1 N16R8 sebagai pengendali, PZEM-004T V4 dengan CT 100 A sebagai pengukur daya, modul relay dua kanal sebagai pemutus L dan N, serta HLK-5M05 sebagai catu daya 5 V. Seluruh rangkaian daya ditempatkan pada PSU board 50 x 65 mm, sedangkan rangkaian kontrol ditempatkan pada carrier SELV 100 x 70 mm. Enclosure 220 x 120 x 70 mm dibuat dengan pencetakan 3D agar ukuran dan tata letak dapat disesuaikan dengan komponen yang dipakai.")
    body(doc, "Batas rancangan ditetapkan pada 230 VAC, 6 A, atau sekitar 1.380 W untuk beban elektronik dan adaptor SMPS. Holder fuse BLX-A 6,3 A menjadi pembatas, sehingga beban di atas 6 A tidak termasuk lingkup rancangan ini. Beban motor, pemanas, dan peralatan dengan arus starting besar tidak menjadi target utama karena karakteristik inrush dan suhu kerjanya berbeda. Batas ini menjadi dasar pemilihan fuse, relay, terminal, kabel, dan skenario pengujian.")

    heading(doc, "Rumusan", 3)
    numbered(doc, [
        "Bagaimana merancang arsitektur hardware dan firmware smart plug yang mampu mengukur daya dan mengendalikan beban hingga 6 A?",
        "Bagaimana merancang PSU board, carrier SELV, wiring, dan enclosure agar komponen terpasang rapi dan jalur daya terpisah dari jalur kontrol?",
        "Bagaimana menguji fungsi pengukuran, switching, kalibrasi, termal, dan kontinuitas PE pada prototipe?",
    ])

    heading(doc, "Tujuan", 3)
    numbered(doc, [
        "Menghasilkan rancangan hardware dan firmware smart plug berbasis ESP32-S3.",
        "Menghasilkan prototipe dengan pemantauan PZEM dan kontrol relay dua kanal.",
        "Menyusun prosedur pengujian dan dokumentasi teknis yang dapat diulang.",
    ])

    heading(doc, "Manfaat dan Urgensi", 3)
    body(doc, "Bagi rumah tangga, perangkat ini memberi gambaran pemakaian listrik per stopkontak. Data daya dan energi dapat dipakai untuk memilih waktu pemakaian, membandingkan perangkat, dan mendeteksi beban yang menyala lebih lama dari rencana. Bagi proses pembelajaran, project ini menjadi latihan integrasi antara sensor daya, mikrokontroler, relay, catu daya, PCB, enclosure, dan layanan IoT.")
    body(doc, "Urgensinya muncul dari kebutuhan perangkat yang dapat dipantau tanpa bergantung penuh pada cloud. Kami ingin menunjukkan bahwa smart plug dapat dibangun dari komponen yang tersedia di pasar lokal, dengan rancangan yang dapat diperiksa dan dirakit ulang.")

    heading(doc, "Metode Penelitian")
    body(doc, "Penelitian ini menggunakan metode rancang bangun. Kami memulai dari kebutuhan dan batas beban, lalu memilih komponen, merancang schematic dan PCB, membuat enclosure, menulis firmware, dan menyiapkan pengujian. Alur kerja tersebut ditunjukkan pada Gambar 1.")
    figure(doc, ASSETS / "fig_flow.png", "Gambar 1. Alur perancangan dan pengujian smart plug.", 6.0)

    body(doc, "Rancangan sistem dibagi menjadi tiga domain. Domain mains berisi input AC, proteksi, PSU board, relay, dan stopkontak. Domain SELV berisi catu daya 5 V, ESP32-S3, level shifter, driver relay, tombol, dan antarmuka. PZEM menjadi penghubung antara pengukuran mains dan komunikasi UART ke ESP32. Hubungan antarblok ditunjukkan pada Gambar 2.")
    figure(doc, ASSETS / "fig_block.png", "Gambar 2. Diagram blok sistem smart plug.", 6.4)

    body(doc, "PSU board berukuran 50 x 65 mm memuat terminal TB1 dan TB2, fuse F1 6,3 A, MOV 275 V, thermal cutoff 99 C, HLK-5M05, PTC 1,1 A, TVS 5 V, dan tiga output JST. Jalur L melewati fuse, MOV, dan thermal cutoff sebelum masuk ke TB2 dan HLK. Jalur N diteruskan ke TB2 dan HLK. PE tidak melewati fuse atau relay, tetapi diteruskan dari plug ke stopkontak melalui titik bonding.")
    body(doc, "Carrier SELV berukuran 100 x 70 mm memuat dua soket 1x22 untuk DevKitC-1, 74HCT125, pembagi 10 k dan 20 k, AO3400, resistor gate, kapasitor, serta konektor JST untuk PZEM, relay, tombol, dan input 5 V. Carrier tidak memuat jalur mains. Semua sinyal yang masuk ke ESP32 berada pada level 3,3 V.")
    body(doc, "PZEM-004T V4 dihubungkan ke TB2 untuk sensing tegangan dan ke CT yang dipasang pada konduktor L setelah relay. UART PZEM bekerja pada 5 V. Jalur TX dari PZEM diturunkan dengan pembagi 10 k dan 20 k, sedangkan jalur RX dari ESP32 dinaikkan ke 5 V melalui 74HCT125. Relay dua kanal menggunakan input aktif-LOW dan driver AO3400 dengan pulldown 100 k agar relay tetap OFF saat boot.")
    body(doc, "Enclosure terdiri dari body 220 x 120 x 60 mm dan lid 220 x 120 x 10 mm. Dinding body 2,5 mm dan sudut radius 4 mm. Di dalamnya terdapat boss untuk lid, carrier, PZEM, PSU, relay, USB cover, dan PE, serta barrier yang memisahkan area SELV dan mains. Lubang dinding mencakup socket Type F, cable gland M16, USB servis, dan window RGB. Gasket 1 mm ditempatkan di antara body dan lid.")
    body(doc, "Jalur daya dimulai dari plug L/N/PE menuju TB1. Konduktor L melewati fuse, MOV, dan thermal cutoff sebelum masuk TB2, lalu diteruskan ke relay CH1; konduktor N masuk relay CH2. Output relay menuju socket L dan N. PE diteruskan langsung dari plug ke socket melalui titik bonding, sedangkan PZEM mengambil sensing tegangan dari TB2 dan CT dipasang pada L setelah relay.")
    figure(doc, ASSETS / "fig_wiring.png", "Gambar 3. Diagram wiring utama dan jalur kontrol.", 6.0)

    body(doc, "Firmware dibagi menjadi layanan sensor, kontrol relay, tombol, waktu, konektivitas, dan antarmuka. GPIO4 dipakai untuk kontrol relay, GPIO5 untuk tombol, GPIO17 dan GPIO18 untuk UART PZEM, dan GPIO48 untuk RGB onboard DevKitC-1 v1.0. Relay dipertahankan OFF saat reset, lalu dinyalakan hanya setelah perintah yang valid. Pembacaan PZEM divalidasi dengan CRC dan timeout agar data yang salah tidak dipakai.")
    body(doc, "Pengujian disusun untuk memeriksa fungsi dasar, kestabilan pembacaan, kalibrasi, kemampuan switching, suhu, dan kontinuitas PE. Tabel 1 merangkum alat dan bahan utama, sedangkan Tabel 2 merangkum skenario pengujian yang akan dijalankan pada prototipe.")
    table(doc, "Tabel 1. Alat dan bahan utama", ["Komponen/Alat", "Spesifikasi", "Jumlah"], [
        ["ESP32-S3 DevKitC-1", "N16R8, dua header 1x22, 22,86 mm", "1"],
        ["PZEM-004T V4", "100 A CT, UART TTL, 80-260 VAC", "1"],
        ["HLK-5M05", "5 V / 1 A / 5 W, input 90-264 VAC", "1"],
        ["Relay module", "2 kanal, 5 V, aktif-LOW, SPDT", "1"],
        ["Fuse dan MOV", "6,3 A / 250 VAC, MOV 275 V", "1 set"],
        ["Thermal cutoff", "99 C, 10 A / 250 VAC, one-shot", "1"],
        ["Socket dan plug", "Type F, 16 A, 2P+E", "1 set"],
        ["PCB", "Carrier 100 x 70 mm, PSU 50 x 65 mm", "1 set"],
        ["Enclosure", "220 x 120 x 70 mm, 3D print", "1 set"],
        ["Alat ukur", "Multimeter, clamp meter, termometer", "1 set"],
    ], widths=[2.0, 3.2, 0.8])
    table(doc, "Tabel 2. Skenario pengujian", ["Pengujian", "Metode", "Kriteria"], [
        ["Fungsi relay", "Perintah ON/OFF dari tombol, web, dan MQTT", "Relay merespons dan kembali OFF saat boot"],
        ["Pembacaan PZEM", "Bandingkan dengan multimeter dan clamp meter", "Nilai tegangan, arus, dan daya konsisten"],
        ["Kalibrasi", "Beban referensi 1 A, 4 A, dan 6 A", "Selisih berada dalam batas yang disepakati"],
        ["Beban 6 A", "Beban resistif/elektronik bertahap", "Tidak ada panas berlebih atau reset"],
        ["Termal", "Enclosure tertutup, 6 A, 40 C ambient", "Suhu komponen dan udara sesuai batas"],
        ["PE", "Uji kontinuitas plug, stud, dan socket", "PE kontinu, tidak melalui fuse/relay"],
        ["Enclosure", "Pasang seluruh modul dan tutup lid", "Tidak ada tabrakan, gasket tertekan"],
        ["Firmware", "Boot, watchdog, Wi-Fi putus, PZEM timeout", "Relay tetap aman dan status jelas"],
    ], widths=[1.3, 2.7, 2.0])

    references(doc, REFS)
    out = OUT / "Proposal - Smart Plug ESP32-S3.docx"
    doc.save(out)
    return out


# ------------------------------------------------------------ Report -------
def build_report() -> Path:
    doc = new_report("Template-Laporan Project.docx")
    add_title_block(doc)
    add_abstract(
        doc,
        "Penelitian ini menghasilkan rancangan smart plug berbasis ESP32-S3 untuk memantau daya dan mengendalikan beban listrik hingga 6 A. Perangkat memakai PZEM-004T V4 dengan CT 100 A, modul relay dua kanal, HLK-5M05 5 V/1 A, dan enclosure cetak 3D berukuran 220 x 120 x 70 mm. Rangkaian daya dipisahkan pada PSU board 50 x 65 mm, sedangkan rangkaian kontrol ditempatkan pada carrier SELV 100 x 70 mm. Firmware menangani pembacaan PZEM melalui UART, kontrol relay aktif-LOW yang aman saat boot, tombol fisik, serta koneksi Wi-Fi ke API dan MQTT. Verifikasi digital menunjukkan kedua board lolos DRC tanpa koneksi terbuka, seluruh STL enclosure watertight, dan pemeriksaan tata letak digital mencakup 13 modul utama. Pengujian firmware host mencakup 88 pemeriksaan. Laporan ini membahas pilihan komponen, pembagian board, wiring, enclosure, serta rencana pengujian fungsi, kalibrasi, termal, dan kontinuitas PE. Prototipe disiapkan untuk masuk ke tahap pembuatan dan pengujian alat.",
        "smart plug, ESP32-S3, PZEM-004T, relay, enclosure, IoT",
    )

    heading(doc, "Pendahuluan")
    body(doc, "Pemantauan listrik rumah tangga biasanya berhenti pada angka tagihan bulanan. Pemilik rumah tidak mengetahui perangkat mana yang menyumbang konsumsi terbesar, kapan beban naik, atau apakah ada perangkat yang menyala tanpa disadari. Smart plug dapat menutup sebagian celah itu karena ditempatkan langsung pada stopkontak dan beban.")
    body(doc, "Smart plug yang kami rancang menggabungkan pengukuran daya, kontrol relay, tombol fisik, dan koneksi Wi-Fi. Perangkat dapat mengirim data tegangan, arus, daya, dan energi ke layanan API, lalu menerima perintah ON/OFF dari web atau Android. Tombol fisik tetap tersedia agar pengguna dapat mematikan beban tanpa membuka aplikasi.")
    body(doc, "Rancangan ini memakai ESP32-S3 DevKitC-1 N16R8, PZEM-004T V4, relay dua kanal, dan HLK-5M05. Kami memisahkan board daya dan board kontrol karena keduanya memiliki kebutuhan yang berbeda. PSU board menangani terminal, fuse, MOV, thermal cutoff, dan catu daya. Carrier SELV hanya menangani logika 5 V dan 3,3 V. Pemisahan ini memudahkan pemeriksaan jalur dan penggantian komponen.")
    body(doc, "Kontribusi project ini ada pada integrasi perangkat keras dan perangkat lunak dalam satu enclosure yang dapat dicetak, dengan pembagian board yang jelas dan jalur pengujian yang terdokumentasi. Kami mengejar fungsi ON/OFF yang dapat diuji, data pengukuran yang dapat dipakai, relay yang aman saat boot, dan enclosure yang dapat dirakit dari komponen yang tersedia.")

    heading(doc, "Dasar Teori")
    heading(doc, "Smart plug dan pemantauan energi", 3)
    body(doc, "Smart plug adalah perangkat yang dipasang di antara stopkontak dan beban. Selain memutus aliran listrik, perangkat ini dapat mengukur tegangan, arus, daya aktif, dan energi. Daya aktif dihitung dari tegangan, arus, dan faktor daya. Energi merupakan integral daya terhadap waktu. Pada beban AC rumah tangga, bentuk gelombang dan faktor daya membuat pengukuran arus sesaat tidak cukup; modul meter perlu menghitung nilai RMS dan daya aktif.")
    body(doc, "PZEM-004T V4 melakukan perhitungan tersebut di dalam modul. Mikrokontroler cukup membaca register melalui UART. Dengan cara ini, beban komputasi pengukuran tidak dibebankan ke ESP32 dan hasil pembacaan dapat langsung dipakai untuk telemetri.")
    heading(doc, "ESP32-S3 DevKitC-1", 3)
    body(doc, "ESP32-S3 adalah mikrokontroler dengan inti ganda, Wi-Fi 2,4 GHz, Bluetooth LE, dan GPIO 3,3 V. DevKitC-1 N16R8 memiliki flash 16 MB dan PSRAM 8 MB. Board ini menyediakan dua header 1x22 dengan jarak baris 22,86 mm, port USB, tombol reset, dan RGB onboard. Pada versi v1.0, RGB onboard memakai GPIO48.")
    body(doc, "GPIO yang dipakai pada project ini adalah GPIO4 untuk kontrol relay, GPIO5 untuk tombol, GPIO17 dan GPIO18 untuk UART PZEM, serta GPIO48 untuk RGB onboard. GPIO0, 3, 45, dan 46 dihindari karena berfungsi sebagai strapping. GPIO26 sampai 37 tidak dipakai karena terhubung ke flash/PSRAM pada varian N16R8.")
    heading(doc, "PZEM-004T V4", 3)
    body(doc, "PZEM-004T V4 mengukur tegangan AC, arus melalui CT, daya aktif, faktor daya, frekuensi, dan energi. Modul ini berkomunikasi melalui UART TTL dan dapat membaca CT 100 A. CT hanya dipasang pada satu konduktor, yaitu L, agar arus yang mengalir melalui beban terbaca dan tidak ada arus yang saling meniadakan.")
    body(doc, "Sisi TTL PZEM bekerja pada 5 V, sedangkan ESP32-S3 bekerja pada 3,3 V. Jalur TX PZEM diturunkan dengan pembagi 10 k dan 20 k. Jalur RX PZEM dinaikkan dengan 74HCT125 yang diberi catu 5 V. PZEM tetap ditempatkan di area mains, sedangkan carrier kontrol berada di area SELV.")
    heading(doc, "Relay dua kanal", 3)
    body(doc, "Modul relay yang dipakai memiliki dua kanal SPDT dengan input aktif-LOW. Kanal pertama memutus L dan kanal kedua memutus N. Kedua kanal tidak mechanically linked, sehingga satu kanal dapat tetap tertutup saat kanal lain terbuka. Karena itu, pengujian kontak dilakukan per kanal dan firmware tidak mengklaim status OFF fisik tanpa pembacaan tambahan.")
    body(doc, "Driver relay memakai MOSFET AO3400. Gate MOSFET diberi resistor seri 1 k dan pulldown 100 k. Saat ESP32 reset atau belum menginisialisasi GPIO, pulldown menjaga gate tetap rendah sehingga relay tidak aktif. Kedua input modul dihubungkan ke drain MOSFET dan ditarik rendah bersamaan.")
    heading(doc, "HLK-5M05 dan proteksi", 3)
    body(doc, "HLK-5M05 adalah modul AC-DC 5 V 1 A dengan input 90-264 VAC. Modul ini memberikan isolasi antara sisi AC dan sisi 5 V. Pada PSU board, input L melewati fuse 6,3 A, MOV 275 V, dan thermal cutoff 99 C sebelum masuk ke HLK dan TB2. MOV dipasang setelah fuse agar kegagalan MOV dapat diputus oleh fuse. Thermal cutoff ditempatkan di jalur L agar dapat memutus beban dan HLK saat suhu berlebih.")
    body(doc, "Output 5 V melewati PTC 1,1 A, TVS SMBJ5.0A, dan kapasitor 100 uF serta 100 nF. PTC melindungi jalur 5 V dari arus lebih, sedangkan TVS membatasi transient. Ketiga output JST J5, J6, dan J7 memberi catu terpisah untuk carrier, relay, dan PZEM.")
    heading(doc, "Enclosure dan pemisahan SELV/mains", 3)
    body(doc, "Enclosure dibuat dari body 220 x 120 x 60 mm dan lid 220 x 120 x 10 mm. Dinding 2,5 mm memberi ruang untuk boss sekrup dan heat-set insert. Barrier di dalam body memisahkan area SELV di kiri dan area mains di kanan. Kabel yang melewati barrier dilewatkan melalui grommet agar tidak tergesek.")
    body(doc, "Material yang dituju adalah ABS/PC flame-retardant. Enclosure dicetak dengan printer 300 x 300 mm, lapisan 0,20 mm, 4-6 perimeter, dan infill 30-40 persen. Gasket 1 mm ditempatkan di antara body dan lid. Cable gland M16 menahan kabel masuk, sedangkan socket Type F 16 A menjadi output beban.")

    heading(doc, "Metode Penelitian")
    body(doc, "Penelitian ini menggunakan metode rancang bangun dengan urutan kebutuhan, perancangan, implementasi, dan pengujian. Kami menetapkan batas beban 6 A, memilih komponen, membuat schematic dan PCB, mencetak enclosure, menulis firmware, lalu merakit prototipe. Alur kerja ditunjukkan pada Gambar 1.")
    figure(doc, ASSETS / "fig_flow.png", "Gambar 1. Alur perancangan dan pengujian.", 6.0)

    body(doc, "Arsitektur sistem dibagi menjadi domain mains, domain SELV, dan jalur pengukuran. Diagram blok pada Gambar 2 menunjukkan hubungan input AC, proteksi, PSU board, relay, stopkontak, HLK, PZEM, ESP32, level shifter, driver relay, dan tombol. PE digambar terpisah karena tidak boleh melewati fuse atau relay.")
    figure(doc, ASSETS / "fig_block.png", "Gambar 2. Diagram blok sistem.", 6.4)

    heading(doc, "Rancangan PSU board", 3)
    body(doc, "PSU board berukuran 50 x 65 mm dan memakai dua lapis FR4 1,6 mm dengan target 2 oz. Board ini memuat TB1, F1, MOV1, TF1, HLK-5M05, TB2, F2, D1, C1, C2, dan tiga konektor JST. Jalur L memakai lebar 4 mm; jalur N juga 4 mm. Sebuah slot isolasi 2 mm dibuat antara sisi mains dan sisi SELV, dan modul HLK menjembatani slot tersebut.")
    table(doc, "Tabel 1. Bagian utama PSU board", ["Bagian", "Fungsi", "Catatan"], [
        ["TB1", "Input 230 VAC L/N", "Terminal 5,08 mm"],
        ["F1", "Fuse 6,3 A / 250 VAC", "Time-lag, 5 x 20 mm"],
        ["MOV1", "Clamp transient L-N", "275 VAC, 10 mm"],
        ["TF1", "Thermal cutoff", "99 C, one-shot, 10 A"],
        ["HLK-5M05", "AC-DC 5 V / 1 A", "Isolasi internal"],
        ["TB2", "Output ke relay", "L/N, 5,08 mm"],
        ["F2/D1", "Proteksi 5 V", "PTC 1,1 A, TVS 5 V"],
        ["J5/J6/J7", "Output 5 V", "Carrier, relay, PZEM"],
    ], widths=[1.2, 3.0, 2.0])

    heading(doc, "Rancangan carrier SELV", 3)
    body(doc, "Carrier berukuran 100 x 70 mm dan hanya memuat rangkaian SELV. Dua soket 1x22 menerima DevKitC-1 dengan jarak baris 22,86 mm. 74HCT125 dan pembagi 10 k/20 k menjadi antarmuka UART PZEM. AO3400 dan resistor gate menjadi driver relay. Konektor J2, J3, J6, dan J8 memisahkan jalur PZEM, relay, tombol, dan input 5 V.")
    table(doc, "Tabel 2. Pembagian board", ["Board", "Ukuran", "Isi utama"], [
        ["PSU board", "50 x 65 mm", "TB1, F1, MOV, TCO, HLK, TB2, PTC/TVS, J5-J7"],
        ["Carrier SELV", "100 x 70 mm", "ESP32 sockets, 74HCT125, divider, AO3400, JST"],
        ["Enclosure", "220 x 120 x 70 mm", "Body, lid, barrier, boss, socket, gland"],
    ], widths=[1.4, 1.3, 3.6])

    heading(doc, "Wiring dan pengukuran", 3)
    body(doc, "Wiring utama menghubungkan plug L/N/PE ke TB1, lalu L melewati fuse, MOV, dan thermal cutoff menuju TB2. Dari TB2, L masuk ke relay CH1 dan N masuk ke relay CH2. Output relay menuju socket L dan N. PE diteruskan langsung dari plug ke socket melalui titik bonding. PZEM mengambil sensing tegangan dari TB2 dan CT dipasang pada L setelah relay. Diagram wiring ditunjukkan pada Gambar 3.")
    figure(doc, ASSETS / "fig_wiring.png", "Gambar 3. Wiring utama dan jalur kontrol.", 6.0)

    heading(doc, "Rancangan enclosure", 3)
    body(doc, "Enclosure dicetak dalam dua bagian. Body menampung PSU board, carrier, PZEM, relay, socket, gland, dan PE. Lid menutup bagian atas dan menekan gasket. Boss sekrup lid memakai heat-set insert M3, sedangkan modul memakai boss M3 dengan pilot 2,5 mm. Socket Type F dipasang di dinding kanan, gland M16 di dinding belakang, USB servis di dinding depan, dan window RGB di dinding kiri.")
    figure(doc, ASSETS / "fig_enclosure.png", "Gambar 4. Rancangan enclosure 220 x 120 x 70 mm.", 5.7)

    heading(doc, "Rancangan firmware", 3)
    body(doc, "Firmware dibagi menjadi beberapa layanan. Layanan meter membaca PZEM melalui UART, memvalidasi CRC, dan menyimpan nilai terakhir yang valid. Layanan power mengatur relay, menerapkan logika lockout, dan menjaga relay OFF saat boot. Layanan tombol menangani debounce dan long-press. Layanan waktu memakai SNTP dan NVS tanpa RTC. Layanan jaringan mengirim telemetri ke API dan MQTT.")
    table(doc, "Tabel 3. Pemetaan GPIO", ["Fungsi", "GPIO", "Arah", "Catatan"], [
        ["Relay control", "4", "Output", "Pulldown 100 k, seri 1 k"],
        ["Button", "5", "Input", "Pullup 10 k, aktif rendah"],
        ["PZEM TX", "17", "Output", "3,3 V ke 74HCT125"],
        ["PZEM RX", "18", "Input", "Pembagi 10 k/20 k"],
        ["RGB onboard", "48", "Output", "DevKitC-1 v1.0"],
    ], widths=[1.5, 0.8, 0.9, 3.2])

    heading(doc, "Metode pengujian", 3)
    body(doc, "Pengujian dibagi menjadi pengujian fungsi, kalibrasi, beban, termal, PE, dan enclosure. Setiap pengujian memakai alat ukur pembanding dan dicatat pada tabel hasil. Tabel 4 merangkum rencana pengujian yang akan dijalankan pada prototipe.")
    table(doc, "Tabel 4. Rencana pengujian prototipe", ["Pengujian", "Metode", "Kriteria"], [
        ["Fungsi relay", "ON/OFF dari tombol, web, MQTT", "Relay merespons, OFF saat boot"],
        ["PZEM", "Bandingkan dengan multimeter/clamp", "Tegangan, arus, daya konsisten"],
        ["Kalibrasi", "Beban referensi 1 A, 4 A, 6 A", "Selisih dalam batas yang disepakati"],
        ["Beban", "Bertahap sampai 6 A", "Tidak reset, tidak panas berlebih"],
        ["Termal", "Closed enclosure, 40 C ambient", "Suhu sesuai batas komponen"],
        ["PE", "Kontinuitas plug-stud-socket", "PE kontinu, tidak lewat fuse/relay"],
        ["Enclosure", "Pasang semua modul, tutup lid", "Tidak ada tabrakan, gasket tertekan"],
        ["Firmware", "Boot, watchdog, Wi-Fi putus", "Relay aman, status jelas"],
    ], widths=[1.2, 2.8, 2.2])

    heading(doc, "Hasil dan Diskusi")
    heading(doc, "Spesifikasi akhir", 3)
    body(doc, "Rancangan akhir memiliki spesifikasi seperti pada Tabel 5. Nilai ini menjadi acuan untuk pemilihan komponen dan pengujian prototipe.")
    table(doc, "Tabel 5. Spesifikasi perangkat", ["Parameter", "Nilai"], [
        ["Input", "230 VAC, 50 Hz"],
        ["Batas beban", "6 A / sekitar 1.380 W (holder BLX-A 6,3 A), elektronik/SMPS"],
        ["Mikrokontroler", "ESP32-S3 DevKitC-1 N16R8 v1.0"],
        ["Metering", "PZEM-004T V4, CT 100 A"],
        ["Relay", "2 kanal, 5 V, aktif-LOW, SPDT"],
        ["Catu daya", "HLK-5M05, 5 V / 1 A / 5 W"],
        ["Proteksi", "Fuse 6,3 A, MOV 275 V, TCO 99 C, PTC 1,1 A, TVS 5 V"],
        ["PCB", "Carrier 100 x 70 mm, PSU 50 x 65 mm"],
        ["Enclosure", "220 x 120 x 70 mm, 3D print"],
        ["Konektivitas", "Wi-Fi 2,4 GHz, HTTP API, MQTT"],
    ], widths=[1.8, 4.2])

    heading(doc, "Verifikasi rancangan", 3)
    body(doc, "Verifikasi digital dilakukan pada schematic blok, PCB, model enclosure, dan firmware host. Hasilnya dirangkum pada Tabel 6. Pemeriksaan ini memastikan geometri dan konsistensi dasar sebelum prototipe dirakit.")
    table(doc, "Tabel 6. Hasil verifikasi digital", ["Pemeriksaan", "Hasil"], [
        ["DRC carrier", "0 pelanggaran, 0 koneksi terbuka"],
        ["DRC PSU board", "0 pelanggaran, 0 koneksi terbuka"],
        ["STL enclosure", "8 part watertight"],
        ["Ukuran body/lid", "220 x 120 x 60 mm dan 220 x 120 x 10 mm"],
        ["Pemeriksaan tata letak", "13 modul utama masuk area enclosure"],
        ["Firmware host test", "88 pemeriksaan lulus"],
    ], widths=[2.2, 3.8])

    heading(doc, "Pembahasan", 3)
    body(doc, "Pemisahan PSU board dan carrier membuat jalur mains tidak melewati PCB kontrol. PSU board menangani terminal, fuse, MOV, TCO, dan HLK dengan jalur 4 mm serta slot isolasi. Carrier hanya membawa sinyal 5 V dan 3,3 V. Pemisahan ini memudahkan pemeriksaan dan mengurangi risiko salah probe saat pengujian.")
    body(doc, "PZEM ditempatkan di area mains karena terminal tegangannya berhubungan langsung dengan L/N. Sisi UART tetap masuk ke carrier melalui level shifter dan pembagi. Kami memilih PZEM karena modul ini sudah menghitung RMS dan daya aktif, sehingga firmware tidak perlu melakukan perhitungan metering dari sampel ADC.")
    body(doc, "Relay dua kanal dipakai untuk memutus L dan N. Karena kedua kanal tidak mechanically linked, pengujian kontak dilakukan per kanal. Firmware mempertahankan relay OFF saat boot dan tidak mengklaim status OFF fisik tanpa pembacaan tambahan. Untuk pengembangan berikutnya, feedback kontak atau relay DPST dapat dipertimbangkan.")
    body(doc, "Enclosure 220 x 120 x 70 mm memberi ruang untuk PSU board, carrier, PZEM, relay, socket, dan gland. Body 60 mm dan lid 10 mm memisahkan area komponen dari tutup. Boss heat-set insert memudahkan pembongkaran. Gasket 1 mm dan cable gland M16 melengkapi mekanisme penutupan dan strain relief.")
    body(doc, "Firmware host test mencakup logika waktu, validasi PZEM, kontrol relay, dan penanganan tombol. Pengujian pada board fisik tetap diperlukan untuk memeriksa timing UART, kestabilan Wi-Fi, dan respons relay. Rencana pengujian pada Tabel 4 menjadi acuan untuk tahap tersebut.")

    heading(doc, "Keterbatasan dan pengembangan", 3)
    body(doc, "Beban yang diuji pada rancangan ini dibatasi pada perangkat elektronik dan adaptor SMPS. Beban motor, pemanas, dan peralatan dengan inrush tinggi memerlukan pengujian arus starting dan pemilihan relay yang berbeda. Kalibrasi PZEM juga perlu dilakukan dengan meter referensi karena CT 100 A bekerja pada sebagian kecil rentang saat beban 6 A. Batas 6 A mengikuti holder fuse BLX-A 6,3 A; beban di atas 6 A memerlukan penggantian holder dan peninjauan ulang jalur daya.")
    body(doc, "Pengembangan berikutnya dapat menambahkan feedback kontak relay, sensor suhu internal, dan varian enclosure dengan material bersertifikat. Integrasi ke aplikasi Android dan web dapat dilanjutkan setelah pengujian prototipe selesai. Dokumentasi wiring dan BOM perlu diperbarui setiap kali ada perubahan komponen.")

    heading(doc, "Kesimpulan")
    body(doc, "Rancangan smart plug berbasis ESP32-S3 telah disusun sampai tingkat hardware, firmware, dan mekanik. Perangkat memakai PZEM-004T V4 untuk pengukuran, relay dua kanal untuk pemutusan L/N, HLK-5M05 untuk catu daya, dan enclosure 220 x 120 x 70 mm untuk menampung seluruh modul. Pembagian PSU board dan carrier SELV memisahkan jalur daya dari jalur kontrol.")
    body(doc, "Verifikasi digital menunjukkan kedua board lolos DRC tanpa koneksi terbuka, seluruh STL enclosure watertight, dan pemeriksaan tata letak mencakup 13 modul utama. Firmware host test mencakup 88 pemeriksaan. Pemisahan jalur, proteksi arus, thermal cutoff, dan PE sudah menjadi bagian dari rancangan, sehingga prototipe siap dibuat dan diuji pada tahap berikutnya.")

    references(doc, REFS)
    out = OUT / "Laporan Project - Smart Plug ESP32-S3.docx"
    doc.save(out)
    return out


# ---------------------------------------------------------------- MOM -------
MOM_DATA = [
    {
        "date": "Rabu, 18 November 2026",
        "topic": "Kickoff, lingkup, arsitektur, dan pembagian tugas",
        "discussion": [
            "Rapat kickoff dimulai pukul 13.00 WIB di Lab Sistem Tertanam. Kami membuka rapat dengan menetapkan tujuan project, yaitu merancang smart plug yang dapat mengukur daya dan mengendalikan beban listrik rumah tangga melalui tombol fisik, web, dan Android.",
            "Kami menyepakati batas beban 6 A atau sekitar 1.380 W untuk perangkat elektronik dan adaptor SMPS. Fitur yang akan dibangun mencakup pembacaan tegangan, arus, daya, dan energi dari PZEM-004T V4, kontrol relay dua kanal, tombol fisik, koneksi Wi-Fi, API, dan MQTT.",
            "Komponen utama yang dipilih adalah ESP32-S3 DevKitC-1 N16R8, PZEM-004T V4 dengan CT 100 A, HLK-5M05 5 V/1 A, modul relay dua kanal, fuse 6,3 A, MOV 275 V, thermal cutoff 99 C, socket Type F 16 A, dan cable gland M16. Enclosure akan dicetak 3D dengan ukuran 220 x 120 x 70 mm.",
            "Kami membagi rangkaian menjadi PSU board 50 x 65 mm untuk area mains dan carrier SELV 100 x 70 mm untuk kontrol. PZEM, relay, socket, dan PE ditempatkan di area mains. ESP32, level shifter, driver relay, dan tombol ditempatkan di area SELV. Pembagian ini menjadi dasar desain schematic dan wiring.",
            "Pembagian tugas disepakati sebagai berikut: Jefry Pratama mengoordinasikan integrasi hardware dan firmware, Maulana Muhammad Haikal menangani PCB dan catu daya, Sreng Mengdion menangani firmware dan antarmuka, serta Farid Novianto menangani enclosure dan pengujian. Target rapat berikutnya adalah review schematic, PCB, dan wiring.",
        ],
        "actions": [
            ["Finalisasi lingkup dan kebutuhan", "Jefry Pratama", "18 Nov 2026", "18 Nov 2026", "Close"],
            ["Blok diagram dan arsitektur", "Maulana Muhammad Haikal", "19 Nov 2026", "25 Nov 2026", "Open"],
            ["Desain awal enclosure", "Farid Novianto", "19 Nov 2026", "28 Nov 2026", "Open"],
            ["Kerangka firmware", "Sreng Mengdion", "19 Nov 2026", "28 Nov 2026", "Open"],
        ],
    },
    {
        "date": "Rabu, 2 Desember 2026",
        "topic": "Review schematic, PCB, wiring, dan BOM",
        "discussion": [
            "Rapat review desain membahas schematic PSU board, carrier SELV, wiring, dan BOM. Kami memeriksa urutan proteksi pada PSU board: TB1, fuse 6,3 A, MOV 275 V, thermal cutoff 99 C, TB2, dan HLK-5M05. MOV ditempatkan setelah fuse agar kegagalan MOV dapat diputus oleh fuse.",
            "Pada carrier, kami memeriksa dua soket 1x22 untuk DevKitC-1, 74HCT125, pembagi 10 k/20 k, AO3400, resistor gate, kapasitor, dan konektor JST. Jalur UART PZEM dipisahkan dari jalur relay. Tombol memakai pullup 10 k dan aktif rendah.",
            "Wiring mains disepakati sebagai berikut: L dari TB2 menuju relay CH1, N dari TB2 menuju relay CH2, dan output relay menuju socket L/N. PE diteruskan dari plug ke socket melalui titik bonding tanpa melewati fuse atau relay. PZEM mengambil sensing tegangan dari TB2, sedangkan CT dipasang pada L setelah relay.",
            "Kami mencatat beberapa perbaikan yang harus diselesaikan sebelum PCB dipesan: penambahan test point 5 V, GND, PZEM TX/RX, dan PE; pemeriksaan ulang jarak pad dan jalur; serta penyesuaian label konektor. BOM juga perlu diperbarui agar jumlah sekrup dan insert sesuai dengan enclosure.",
            "Target rapat berikutnya adalah integrasi firmware dan perakitan prototipe. Kami akan memesan komponen setelah schematic dan BOM final, lalu mencetak coupon enclosure untuk memeriksa socket, gland, dan boss sekrup.",
        ],
        "actions": [
            ["Review schematic dan PCB", "Maulana Muhammad Haikal", "2 Des 2026", "2 Des 2026", "Close"],
            ["Finalisasi PSU board dan carrier", "Maulana Muhammad Haikal", "3 Des 2026", "9 Des 2026", "Open"],
            ["BOM dan pengadaan komponen", "Jefry Pratama", "3 Des 2026", "9 Des 2026", "Open"],
            ["Coupon enclosure dan fit test", "Farid Novianto", "3 Des 2026", "9 Des 2026", "Open"],
        ],
    },
    {
        "date": "Rabu, 16 Desember 2026",
        "topic": "Integrasi firmware dan perakitan prototipe",
        "discussion": [
            "Rapat integrasi membahas firmware, wiring harness, dan perakitan prototipe. Firmware dibagi menjadi layanan meter, power, tombol, waktu, jaringan, dan antarmuka. Pembacaan PZEM memakai UART dengan validasi CRC dan timeout. Relay dikendalikan dari GPIO4 melalui AO3400 dan dipertahankan OFF saat boot.",
            "Kami memeriksa pemetaan GPIO: GPIO4 untuk relay, GPIO5 untuk tombol, GPIO17 dan GPIO18 untuk UART PZEM, serta GPIO48 untuk RGB onboard DevKitC-1 v1.0. 74HCT125 dipakai untuk menaikkan TX ESP32 ke 5 V, sedangkan pembagi 10 k/20 k menurunkan TX PZEM ke 3,3 V.",
            "Perakitan prototipe mencakup pemasangan PSU board, carrier, PZEM, relay, socket, gland, dan PE ke enclosure. Kabel mains memakai 1,5 mm2 dengan ferrule, sedangkan kabel 5 V dan sinyal memakai kabel 0,25-0,5 mm2. Gasket dipasang di antara body dan lid, lalu lid dikencangkan dengan empat sekrup M3.",
            "Kami menyiapkan bench test sebelum pengujian beban. Bench test mencakup boot relay OFF, pembacaan PZEM, tombol, Wi-Fi, API, dan MQTT. Setelah bench test lulus, prototipe dibawa ke meja pengujian untuk beban bertahap dan pemeriksaan suhu.",
            "Target rapat berikutnya adalah pengujian alat. Kami akan menyiapkan multimeter, clamp meter, termometer, beban referensi, dan catatan pengujian. Hasil pengujian akan dipakai untuk mengevaluasi rancangan dan menyusun laporan akhir.",
        ],
        "actions": [
            ["Integrasi firmware", "Sreng Mengdion", "16 Des 2026", "16 Des 2026", "Close"],
            ["Perakitan prototipe", "Farid Novianto", "17 Des 2026", "23 Des 2026", "Open"],
            ["Bench test dan wiring check", "Jefry Pratama", "17 Des 2026", "30 Des 2026", "Open"],
            ["Persiapan alat uji", "Maulana Muhammad Haikal", "17 Des 2026", "30 Des 2026", "Open"],
        ],
    },
    {
        "date": "Rabu, 13 Januari 2027",
        "topic": "Pengujian alat dan evaluasi hasil",
        "discussion": [
            "Rapat pengujian membahas urutan uji, criteria penerimaan, dan pembagian tugas di meja pengujian. Kami menetapkan pengujian fungsi relay, pembacaan PZEM, kalibrasi dengan meter referensi, beban bertahap sampai 6 A, thermal pada enclosure tertutup, kontinuitas PE, dan pemeriksaan mekanik enclosure.",
            "Pengujian relay dilakukan dari tombol, web, dan MQTT. Kami memeriksa respons ON/OFF, keadaan relay saat boot, dan perilaku saat Wi-Fi atau PZEM timeout. Pengujian PZEM membandingkan tegangan, arus, daya, dan energi dengan multimeter serta clamp meter. Kalibrasi memakai beban referensi 1 A, 4 A, dan 6 A.",
            "Pengujian termal dilakukan dengan enclosure tertutup pada ambient 40 C. Titik ukur mencakup relay, fuse, terminal, HLK, PZEM, udara dalam enclosure, dan lid. Pengujian PE memeriksa kontinuitas dari plug ke stud dan socket, termasuk saat relay OFF dan ON.",
            "Kami juga memeriksa enclosure: socket, gland, gasket, boss sekrup, dan jalur kabel. Setelah pengujian, temuan dicatat pada tabel hasil dan dikelompokkan menjadi perbaikan wajib, perbaikan opsional, dan pengembangan berikutnya. Hasil ini menjadi dasar laporan akhir dan demo alat.",
            "Rapat ditutup dengan pembagian tugas penyusunan laporan. Jefry menyusun ringkasan hasil, Maulana menyiapkan data pengujian hardware, Sreng menyiapkan data firmware dan antarmuka, serta Farid menyiapkan dokumentasi mekanik dan foto alat.",
        ],
        "actions": [
            ["Pengujian fungsi dan kalibrasi", "Jefry Pratama", "13 Jan 2027", "13 Jan 2027", "Open"],
            ["Pengujian termal, PE, dan relay", "Maulana Muhammad Haikal", "13 Jan 2027", "13 Jan 2027", "Open"],
            ["Evaluasi dan perbaikan", "Farid Novianto", "14 Jan 2027", "20 Jan 2027", "Open"],
            ["Laporan akhir dan demo", "Sreng Mengdion", "14 Jan 2027", "20 Jan 2027", "Open"],
        ],
    },
]


def set_cell_margins(table, top=40, start=60, bottom=40, end=60):
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tbl_pr.append(mar)


def build_mom(index: int, data: dict) -> Path:
    doc = Document(TEMPLATES / "MOM Project.docx")
    # Header title is already in the template header.
    t0 = doc.tables[0]
    values = [
        (0, KELAS),
        (1, "Tim Smart Plug"),
        (2, data["date"]),
        (3, "Lab Sistem Tertanam, Telkom University Purwokerto"),
        (4, "13.00-15.00 WIB"),
        (5, data["topic"]),
    ]
    for row, value in values:
        cell_text(t0.cell(row, 2), value, size=10, font="Arial", align=WD_ALIGN_PARAGRAPH.LEFT)

    # Discussion. Paragraph 3 is the placeholder; remove empty paragraphs 4-16.
    paras = doc.paragraphs
    placeholder = paras[3]
    if index > 1:
        note = placeholder.insert_paragraph_before(
            "Catatan: dokumen ini merupakan rencana agenda dan target. Hasil aktual dicatat setelah pertemuan."
        )
        note.paragraph_format.space_after = Pt(6)
        for r in note.runs:
            set_run_font(r, "Arial", 9, italic=True)
            r.font.color.rgb = RGBColor(0x5B, 0x6B, 0x68)
    for p in paras[4:17]:
        p._element.getparent().remove(p._element)
    placeholder.text = ""
    run = placeholder.add_run(data["discussion"][0])
    set_run_font(run, "Arial", 10)
    placeholder.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    placeholder.paragraph_format.line_spacing = 1.15
    placeholder.paragraph_format.space_after = Pt(6)
    anchor = next(p for p in doc.paragraphs if p.text.strip().startswith("II"))
    for text in data["discussion"][1:]:
        p = anchor.insert_paragraph_before(text)
        p.style = doc.styles["Normal"]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(6)
        for r in p.runs:
            set_run_font(r, "Arial", 10)

    # Section headings
    for p in doc.paragraphs:
        text = p.text.strip()
        if text == "DISKUSI":
            pPr = p._p.get_or_add_pPr()
            numPr = pPr.find(qn("w:numPr"))
            if numPr is not None:
                pPr.remove(numPr)
            p.text = "I. DISKUSI"
            for r in p.runs:
                set_run_font(r, "Arial", 11, bold=True)
        elif text == "II TINDAK LANJUT":
            p.text = "II. TINDAK LANJUT"
            for r in p.runs:
                set_run_font(r, "Arial", 11, bold=True)
        elif text.startswith("III"):
            p.text = "III. LAMPIRAN"
            p.paragraph_format.page_break_before = True
            for r in p.runs:
                set_run_font(r, "Arial", 11, bold=True)
        elif text == "Foto Tim":
            p.text = "Foto tim dan alat"
            for r in p.runs:
                set_run_font(r, "Arial", 10)
        elif text.startswith("Silahkan lampirkan"):
            p.text = "Lampirkan foto kegiatan dan foto bersama tim."
            for r in p.runs:
                set_run_font(r, "Arial", 10)

    # Follow-up table (table 1): rows 2..5 are data.
    t1 = doc.tables[1]
    set_cell_margins(t1)
    for i, row in enumerate(data["actions"]):
        cells = t1.rows[i + 2].cells
        cell_text(cells[0], str(i + 1), size=9, font="Arial")
        cell_text(cells[1], row[0], size=9, font="Arial", align=WD_ALIGN_PARAGRAPH.LEFT)
        cell_text(cells[2], row[1], size=9, font="Arial", align=WD_ALIGN_PARAGRAPH.LEFT)
        cell_text(cells[3], row[2], size=9, font="Arial")
        cell_text(cells[4], row[3], size=9, font="Arial")
        cell_text(cells[5], row[4], size=9, font="Arial")

    # Attendance table (table 2)
    t2 = doc.tables[2]
    set_cell_margins(t2)
    for i, (name, email, role) in enumerate(TEAM, start=1):
        cell_text(t2.cell(i, 0), str(i), size=10, font="Arial")
        cell_text(t2.cell(i, 1), f"{name}\n{email} - {role}", size=9, font="Arial", align=WD_ALIGN_PARAGRAPH.LEFT)
        cell_text(t2.cell(i, 2), "", size=10, font="Arial")

    # Photo placeholders (table 3)
    t3 = doc.tables[3]
    t3.rows[0].height = Inches(1.55)
    for i, label in enumerate(["Foto dokumentasi kegiatan", "Foto tim dan alat"]):
        cell = t3.cell(0, i)
        cell_text(cell, label, size=9, font="Arial")
        shade(cell, "F2F2F2")

    # Signature table (table 4)
    t4 = doc.tables[4]
    cell_text(t4.cell(0, 0), "Dibuat Oleh :", size=10, font="Arial", bold=True)
    cell_text(t4.cell(0, 1), "Disetujui Oleh :", size=10, font="Arial", bold=True)
    cell_text(t4.cell(1, 0), "\n\n", size=10, font="Arial")
    cell_text(t4.cell(1, 1), "\n\n", size=10, font="Arial")
    cell_text(t4.cell(2, 0), "(Sreng Mengdion)\nNotulis Rapat", size=10, font="Arial")
    cell_text(t4.cell(2, 1), "(Jefry Pratama)\nKetua Rapat", size=10, font="Arial")

    out = OUT / f"MOM {index} - {data['date'].replace(',', '').replace(' ', ' ')}.docx"
    # simpler, filesystem-safe name
    safe_date = data["date"].split(", ")[1].replace(" ", "-")
    out = OUT / f"MOM {index} - {safe_date}.docx"
    doc.save(out)
    return out


def main() -> None:
    files = [build_proposal(), build_report()]
    for i, data in enumerate(MOM_DATA, start=1):
        files.append(build_mom(i, data))
    print("Generated:")
    for f in files:
        print(f)


if __name__ == "__main__":
    main()
