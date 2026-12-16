import csv
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

SRC = 'reports/shopee/cart_final_items_55.csv'
OUT = 'reports/shopee/DAFTAR_BELANJA_SMART_PLUG.xlsx'

META = {
    1: dict(kategori='Konektor', satuan='set', status='WAJIB', link='https://shopee.co.id/product/1201382/29513958183', model='223319369228', catatan='4P male-female untuk PZEM/relay; pin 1 NC perlu dikustom.'),
    2: dict(kategori='Fastener', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1015397545/41552997947', model='295247447729', catatan='M3x8 button head; 2 pcs cadangan.'),
    3: dict(kategori='Fastener', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1015397545/40802993107', model='108694861841', catatan='M3x16 pan head untuk lid; 4 pakai + 2 cadangan.'),
    4: dict(kategori='Fastener', satuan='pcs', status='FALLBACK', link='https://shopee.co.id/product/1015397545/29087157845', model='290247546445', catatan='Fallback jika M4x16 bottoming di boss socket.'),
    5: dict(kategori='Fastener', satuan='pcs', status='UNVERIFIED', link='https://shopee.co.id/product/1015397545/28987157853', model='290247551498', catatan='M4x16 socket/PE; cek panjang vs flange + wall + boss.'),
    6: dict(kategori='Fastener', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1015397545/27728979146', model='218291381843', catatan='Spring washer M4 untuk PE.'),
    7: dict(kategori='Fastener', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1015397545/26528984171', model='', catatan='Flat washer M4 untuk PE.'),
    8: dict(kategori='Fastener', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1015397545/24192451358', model='227485905879', catatan='Mur M4 untuk PE stud.'),
    9: dict(kategori='Power & Switching', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1925606545/28895681927', model='282919242263', catatan='Cap tactile 6x6x15 mm; seller minta konfirmasi stok.'),
    10: dict(kategori='Enclosure & Mekanik', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1516257047/56521724885', model='361745648490', catatan='Gland utama: M16 IP68, range 5-10 mm, KSS AG-16.'),
    11: dict(kategori='Fastener', satuan='pack (10 pcs)', status='WAJIB', link='https://shopee.co.id/product/31343959/20129412228', model='181521097846', catatan='2 pack = 20 pcs; total dengan ABD 22 pcs.'),
    12: dict(kategori='Kabel', satuan='m', status='WAJIB', link='https://shopee.co.id/product/65450634/43011801019', model='305988698891', catatan='Heat-shrink 5 mm hitam, 2 m.'),
    13: dict(kategori='Pasif & Semi', satuan='pack (25 pcs)', status='WAJIB', link='https://shopee.co.id/product/65450634/26812843603', model='241700106912', catatan='100k 1% 0805; 10 dipakai + cadangan.'),
    14: dict(kategori='Pasif & Semi', satuan='pack (20 pcs)', status='WAJIB', link='https://shopee.co.id/product/65450634/26463850078', model='158829616637', catatan='100nF 50V X7R 0805.'),
    15: dict(kategori='Pasif & Semi', satuan='pack (20 pcs)', status='WAJIB', link='https://shopee.co.id/product/65450634/26212982016', model='246709267093', catatan='1N4007 DO-41, 20 pcs.'),
    16: dict(kategori='Power & Switching', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/65450634/6712855562', model='31163099479', catatan='Relay HW-383 2ch 5V optocoupler; klaim 10A/250VAC belum diuji.'),
    17: dict(kategori='Proteksi Mains', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/134242419/6257848313', model='22285536684', catatan='Littelfuse T 6.3A 5x20; 2 pakai + 3 cadangan; memenuhi min order TEKTRON Rp25.000.'),
    18: dict(kategori='Enclosure & Mekanik', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1010960/28073128912', model='401518245634', catatan='Thermal pad 10x10x1 mm; placement TBD.'),
    19: dict(kategori='Power & Switching', satuan='pack (10 pcs)', status='WAJIB', link='https://shopee.co.id/product/1107000397/22260082086', model='194723672626', catatan='Tactile 6x6x5 4-pin; 1 pakai + cadangan.'),
    20: dict(kategori='Enclosure & Mekanik', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1404168650/29517974514', model='247055520481', catatan='Grommet 10 mm untuk barrier.'),
    21: dict(kategori='Konektor', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1135641763/24460784699', model='295731360096', catatan='Header male 1x40; untuk ESP32 belum disolder.'),
    22: dict(kategori='Label', satuan='sheet', status='PRE-ORDER', link='https://shopee.co.id/product/100902052/5953954248', model='41123678442', catatan='Sticker vinyl A3+; kirim desain PROTOTYPE - NOT FOR USE via chat.'),
    23: dict(kategori='Fastener', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1863108264/41684326269', model='401490026225', catatan='Insert M3-5*4.2; 8 pakai + 2 cadangan.'),
    24: dict(kategori='Enclosure & Mekanik', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1256135134/42709912456', model='280832345963', catatan='Plug DV DIP-2P+E-16A, 16A/250V IP44 (2P+E lebih baik).'),
    25: dict(kategori='Enclosure & Mekanik', satuan='pcs', status='UNVERIFIED', link='https://shopee.co.id/product/1256135134/40609914166', model='39575743859', catatan='Socket DV DSMS-2P-16A; ukur body/depth vs cutout 45,6 mm.'),
    26: dict(kategori='Enclosure & Mekanik', satuan='pcs', status='CADANGAN', link='https://shopee.co.id/product/83275056/4659955289', model='250291590079', catatan='Gland M16 IP68 backup; range kabel tidak tercantum.'),
    27: dict(kategori='Enclosure & Mekanik', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/71510012/42257876677', model='275666947687', catatan='Ring terminal M4; 2 pakai + 2 cadangan; crimp.'),
    28: dict(kategori='Pasif & Semi', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/10027179/146274095', model='161991766669', catatan='100uF 25V (stok saat ini); 10V juga cukup.'),
    29: dict(kategori='Proteksi Mains', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/9011098/45700185815', model='340014225462', catatan='SMBJ5.0A 600W; 1 pakai + 1 cadangan.'),
    30: dict(kategori='Proteksi Mains', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/9011098/43874361283', model='296976311201', catatan='PTC 1A 1206 6V; 1 pakai + 1 cadangan.'),
    31: dict(kategori='Pasif & Semi', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/9011098/43520748054', model='243938979030', catatan='10k 1% 0805.'),
    32: dict(kategori='Pasif & Semi', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/9011098/40928813469', model='410569394939', catatan='20k 1% 0805.'),
    33: dict(kategori='Pasif & Semi', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/9011098/25536852916', model='215445186725', catatan='1k 1% 0805.'),
    34: dict(kategori='Power & Switching', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/9011098/5116010755', model='281748328564', catatan='AO3400A SOT-23; 1 pakai + 2 cadangan.'),
    35: dict(kategori='Label', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1205136263/25323781459', model='222679400604', catatan='Dymo 9 mm untuk label kabel.'),
    36: dict(kategori='Enclosure & Mekanik', satuan='pack (100 pcs)', status='WAJIB', link='https://shopee.co.id/product/120599375/23348439336', model='39679081774', catatan='Cable ties 2.5x100 mm hitam.'),
    37: dict(kategori='Kabel', satuan='m', status='WAJIB', link='https://shopee.co.id/product/7849796/2234450857', model='4237378754', catatan='Hookup 24AWG hitam, 2 m.'),
    38: dict(kategori='Kabel', satuan='m', status='WAJIB', link='https://shopee.co.id/product/7849796/2234450857', model='4237378753', catatan='Hookup 24AWG merah, 2 m.'),
    39: dict(kategori='Kabel', satuan='m', status='WAJIB', link='https://shopee.co.id/product/43765942/8344509400', model='', catatan='NYYHY 3x1.5 mm, 1 m; 0,5 m dipakai.'),
    40: dict(kategori='Enclosure & Mekanik', satuan='sheet', status='WAJIB', link='https://shopee.co.id/product/1061565224/58151327319', model='297151797015', catatan='Silicone 1 mm 300x300; potong 216x116.'),
    41: dict(kategori='Power & Switching', satuan='pcs', status='OPSIONAL', link='https://shopee.co.id/product/18550476/5875717042', model='63303048680', catatan='2 pcs tambahan; TIDAK perlu karena 10-pack IDOLA sudah cukup.'),
    42: dict(kategori='Konektor', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/70136393/27944265252', model='390568469511', catatan='Header female 1x40; potong 2x22.'),
    43: dict(kategori='Proteksi Mains', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/49834414/10800423849', model='', catatan='MOV 10D271K 270V/10 mm.'),
    44: dict(kategori='Power & Switching', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/88911101/20111970400', model='48871714966', catatan='74HCT125D SOP-14; butuh adapter.'),
    45: dict(kategori='MCU & Metering', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/62956347/41901420529', model='186087885060', catatan='PZEM-004T V4 100A close CT.'),
    46: dict(kategori='Konektor', satuan='pcs', status='CADANGAN', link='https://shopee.co.id/product/62956347/23700082559', model='49121904954', catatan='4P female pigtail spare; 2 set male-female sudah cukup.'),
    47: dict(kategori='Konektor', satuan='pcs', status='PROVISIONAL', link='https://shopee.co.id/product/62956347/1060542269', model='61159095054', catatan='KF301 15A/300V 5,08 mm; bukan KF129 25A. Beban 6A.'),
    48: dict(kategori='Konektor', satuan='set', status='WAJIB', link='https://shopee.co.id/product/147804825/23455158888', model='194590526583', catatan='Kabel JST 2P male+female 20 cm; 5 set.'),
    49: dict(kategori='Konektor', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/147804825/12393968788', model='157021626243', catatan='Header JST 4P male PCB.'),
    50: dict(kategori='Konektor', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/147804825/12393968788', model='157021626241', catatan='Header JST 2P male PCB; 3 pakai + 2 cadangan.'),
    51: dict(kategori='Power & Switching', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/710946707/29438739259', model='', catatan='Adapter SOP14/SSOP14/TSSOP14 ke DIP14, 1,27/0,65 -> 2,54 mm.'),
    52: dict(kategori='Proteksi Mains', satuan='pcs', status='UNVERIFIED', link='https://shopee.co.id/product/51364444/16542509113', model='215056826571', catatan='TCO 96C 10A 250V; body/pitch belum tercantum, ukur fisik.'),
    53: dict(kategori='Proteksi Mains', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/188895115/42400057795', model='258399161076', catatan='Fuse holder BLX-A 5x20; 1 pakai + 1 cadangan.'),
    54: dict(kategori='MCU & Metering', satuan='pcs', status='WAJIB', link='https://shopee.co.id/product/1346118344/42560600997', model='', catatan='HLK-5M05 5V 1A 5W.'),
    55: dict(kategori='MCU & Metering', satuan='pcs', status='PROVISIONAL', link='https://shopee.co.id/product/1555409167/53807075175', model='361024104189', catatan='ESP32-S3 N16R8 dual USB-C, varian belum disolder; solder 2x22 header.'),
}

rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
assert len(rows) == 55, len(rows)

wb = Workbook()
ws = wb.active
ws.title = 'Daftar Belanja'

headers = ['No', 'Kategori', 'Nama Barang', 'Varian/Spesifikasi', 'Qty', 'Satuan', 'Toko', 'Harga Satuan (Rp)', 'Total (Rp)', 'Status', 'Link Shopee', 'Model ID', 'Catatan']
header_fill = PatternFill('solid', fgColor='1F4E78')
header_font = Font(color='FFFFFF', bold=True)
thin = Side(style='thin', color='B7B7B7')
border = Border(left=thin, right=thin, top=thin, bottom=thin)

for col, h in enumerate(headers, 1):
    c = ws.cell(row=1, column=col, value=h)
    c.fill = header_fill
    c.font = header_font
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    c.border = border

status_fill = {
    'PROVISIONAL': PatternFill('solid', fgColor='FFF2CC'),
    'UNVERIFIED': PatternFill('solid', fgColor='FCE4D6'),
    'PRE-ORDER': PatternFill('solid', fgColor='DDEBF7'),
    'CADANGAN': PatternFill('solid', fgColor='E2EFDA'),
    'FALLBACK': PatternFill('solid', fgColor='E2EFDA'),
    'OPSIONAL': PatternFill('solid', fgColor='EDEDED'),
}

for i, r in enumerate(rows, 2):
    no = int(r['no'])
    m = META[no]
    values = [
        no, m['kategori'], r['item'], r['variant'], int(r['qty']), m['satuan'], r['shop'],
        int(r['unit_idr']), int(r['total_idr']), m['status'], m['link'], m['model'], m['catatan'],
    ]
    for col, v in enumerate(values, 1):
        c = ws.cell(row=i, column=col, value=v)
        c.border = border
        c.alignment = Alignment(vertical='top', wrap_text=(col in (3, 4, 7, 13)))
        if col in (8, 9):
            c.number_format = '#,##0'
        if col == 10 and m['status'] in status_fill:
            c.fill = status_fill[m['status']]
    link_cell = ws.cell(row=i, column=11)
    link_cell.hyperlink = m['link']
    link_cell.font = Font(color='0563C1', underline='single')
    link_cell.alignment = Alignment(vertical='top')

ws.freeze_panes = 'A2'
ws.auto_filter.ref = f'A1:M{len(rows)+1}'
widths = {'A': 5, 'B': 20, 'C': 55, 'D': 22, 'E': 7, 'F': 14, 'G': 26, 'H': 14, 'I': 12, 'J': 14, 'K': 48, 'L': 16, 'M': 60}
for col, w in widths.items():
    ws.column_dimensions[col].width = w
ws.row_dimensions[1].height = 34

# Total row
total_row = len(rows) + 2
ws.cell(row=total_row, column=1, value='TOTAL').font = Font(bold=True)
ws.cell(row=total_row, column=9, value=f'=SUM(I2:I{len(rows)+1})').font = Font(bold=True)
ws.cell(row=total_row, column=9).number_format = '#,##0'

# ── Summary sheet ──
ws2 = wb.create_sheet('Ringkasan')
ws2['A1'] = 'Ringkasan Daftar Belanja — Smart Plug ESP32-S3'
ws2['A1'].font = Font(bold=True, size=14)
ws2['A2'] = 'Sumber: audit cart 55 line; harga saat audit, bisa berubah.'
ws2['A2'].font = Font(italic=True, color='666666')

status_totals = defaultdict(int)
status_counts = defaultdict(int)
cat_totals = defaultdict(int)
for r in rows:
    m = META[int(r['no'])]
    status_totals[m['status']] += int(r['total_idr'])
    status_counts[m['status']] += 1
    cat_totals[m['kategori']] += int(r['total_idr'])

ws2['A4'] = 'Status'
ws2['B4'] = 'Jumlah Line'
ws2['C4'] = 'Total (Rp)'
for c in ('A4', 'B4', 'C4'):
    ws2[c].font = Font(bold=True)
    ws2[c].fill = PatternFill('solid', fgColor='D9E2F3')
row = 5
for st in ['WAJIB', 'PROVISIONAL', 'UNVERIFIED', 'PRE-ORDER', 'CADANGAN', 'FALLBACK', 'OPSIONAL']:
    ws2.cell(row=row, column=1, value=st)
    ws2.cell(row=row, column=2, value=status_counts.get(st, 0))
    ws2.cell(row=row, column=3, value=status_totals.get(st, 0)).number_format = '#,##0'
    row += 1
ws2.cell(row=row, column=1, value='TOTAL').font = Font(bold=True)
ws2.cell(row=row, column=2, value=len(rows)).font = Font(bold=True)
ws2.cell(row=row, column=3, value=sum(status_totals.values())).font = Font(bold=True)
ws2.cell(row=row, column=3).number_format = '#,##0'

row += 2
ws2.cell(row=row, column=1, value='Kategori').font = Font(bold=True)
ws2.cell(row=row, column=2, value='Total (Rp)').font = Font(bold=True)
row += 1
for cat, val in sorted(cat_totals.items(), key=lambda x: -x[1]):
    ws2.cell(row=row, column=1, value=cat)
    ws2.cell(row=row, column=2, value=val).number_format = '#,##0'
    row += 1

row += 2
notes = [
    'Catatan penting:',
    '1. Harga dan stok adalah snapshot audit; bisa berubah sebelum checkout.',
    '2. Total belum termasuk ongkir dan voucher checkout.',
    '3. ESP32 varian belum disolder: perlu solder 2x22 header male.',
    '4. Terminal KF301 15A/300V adalah PROVISIONAL, bukan KF129 25A.',
    '5. TCO dan socket masih UNVERIFIED dimensi; ukur fisik.',
    '6. M4x12 disiapkan sebagai FALLBACK panjang M4x16.',
    '7. Sticker vinyl PRE-ORDER; kirim desain via chat.',
    '8. KSS gland dan cap tactile: seller minta konfirmasi stok via chat.',
    '9. Line OPSIONAL/CADANGAN bisa dihapus untuk cart lebih ramping.',
    '10. Cart live snapshot 51 line: ESP32, gasket, dan sticker vinyl perlu di-add ulang; 2 pcs tactile nn_digital tidak perlu.',
]
for n in notes:
    ws2.cell(row=row, column=1, value=n)
    row += 1
ws2.column_dimensions['A'].width = 55
ws2.column_dimensions['B'].width = 18
ws2.column_dimensions['C'].width = 18

# ── Non-Shopee sheet ──
ws3 = wb.create_sheet('Tidak di Shopee')
ws3['A1'] = 'Item yang tidak dibeli di Shopee'
ws3['A1'].font = Font(bold=True, size=14)
non_shopee = [
    ('PCB carrier 100x70', 'Fabrikasi PCB terpisah; file hardware/carrier/', 'WAJIB'),
    ('PCB PSU 50x65', 'Fabrikasi PCB terpisah; file hardware/psu/', 'WAJIB'),
    ('Enclosure body + lid', '3D print; file hardware/mechanical/export/', 'WAJIB'),
    ('Bracket PSU/PZEM/relay, USB cover, DevKit key', '3D print; file hardware/mechanical/export/', 'WAJIB'),
    ('Solder, flux, IPA, swab', 'Consumable lokal', 'DISARANKAN'),
    ('Crimp tool + ferrule', 'Tool lokal; crimp mains harus diuji tarik', 'WAJIB'),
    ('Multimeter true-RMS CAT III', 'Tool; jangan ukur mains tanpa rating tepat', 'WAJIB'),
    ('DC power supply, USB meter, test fixture', 'Tool uji SELV', 'DISARANKAN'),
    ('Heat gun, soldering iron, wire stripper, screwdriver', 'Tool assembly', 'WAJIB'),
    ('Hipot/insulation, PE continuity, thermal/load, EMC', 'Jasa lab kompeten; bukan alat hobby', 'WAJIB'),
]
headers3 = ['Item', 'Cara Pengadaan', 'Prioritas']
for col, h in enumerate(headers3, 1):
    c = ws3.cell(row=3, column=col, value=h)
    c.font = header_font
    c.fill = header_fill
    c.border = border
for i, (a, b, c3) in enumerate(non_shopee, 4):
    ws3.cell(row=i, column=1, value=a).border = border
    ws3.cell(row=i, column=2, value=b).border = border
    ws3.cell(row=i, column=3, value=c3).border = border
ws3.column_dimensions['A'].width = 48
ws3.column_dimensions['B'].width = 55
ws3.column_dimensions['C'].width = 16

# ── Availability sheet ──
ws4 = wb.create_sheet('Cek Ketersediaan')
ws4['A1'] = 'Cek Ketersediaan & Checkout'
ws4['A1'].font = Font(bold=True, size=14)
checks = [
    ('Jumlah line', '55'),
    ('Total halaman cart', 'Rp691.164 (sebelum ongkir, setelah diskon Rp25.380)'),
    ('Toko libur', 'Tidak ada'),
    ('Stok habis', 'Tidak ada'),
    ('Pre-order', 'Sticker vinyl XpressPrint'),
    ('Minimum order TEKTRON', 'Rp25.000 — 5 fuse x Rp5.000 = pas'),
    ('Minimum order Jayatronik', 'Rp10.000 — 74HCT125D = pas'),
    ('Minimum order Rudi Story', 'Rp10.000 — subtotal ±Rp11.570 = pass'),
    ('Perlu chat stok', 'KSS gland (Nusantara Electrical), cap tactile (otomata)'),
    ('Shop rating kunci', 'Nusantara 5,00; otomata 4,94; XpressPrint 4,92; Tehnik Panel 4,85'),
]
for i, (a, b) in enumerate(checks, 3):
    ws4.cell(row=i, column=1, value=a).font = Font(bold=True)
    ws4.cell(row=i, column=2, value=b)
ws4.column_dimensions['A'].width = 30
ws4.column_dimensions['B'].width = 80

# ── Cart reconciliation sheet ──
def norm(s):
    return ''.join(ch.lower() if ch.isalnum() else ' ' for ch in (s or '')).strip()

current = list(csv.DictReader(open('reports/shopee/cart_final_items.csv', encoding='utf-8')))
current_pairs = {(norm(r['shop']), norm(r['item'])) for r in current}
current_titles = {norm(r['item']) for r in current}

ws5 = wb.create_sheet('Rekonsiliasi Cart')
ws5['A1'] = 'Rekonsiliasi daftar master vs cart live (snapshot 51 line)'
ws5['A1'].font = Font(bold=True, size=14)
ws5['A2'] = 'Cart live berubah-ubah; cek ulang sebelum checkout. Kolom Status Cart menunjukkan apakah item masih ada di snapshot terakhir.'
ws5['A2'].font = Font(italic=True, color='666666')
headers5 = ['No', 'Nama Barang', 'Varian', 'Qty', 'Status Cart', 'Link Shopee']
for col, h in enumerate(headers5, 1):
    c = ws5.cell(row=4, column=col, value=h)
    c.font = header_font
    c.fill = header_fill
    c.border = border
r5 = 5
for r in rows:
    no = int(r['no'])
    m = META[no]
    if (norm(r['shop']), norm(r['item'])) in current_pairs:
        cart_status = 'ADA'
    elif norm(r['item']) in current_titles:
        cart_status = 'ADA (varian beda)'
    elif m['status'] == 'OPSIONAL':
        cart_status = 'TIDAK PERLU'
    else:
        cart_status = 'PERLU RE-ADD'
    vals = [no, r['item'], r['variant'], int(r['qty']), cart_status, m['link']]
    for col, v in enumerate(vals, 1):
        c = ws5.cell(row=r5, column=col, value=v)
        c.border = border
        c.alignment = Alignment(vertical='top', wrap_text=(col in (2, 3)))
    link_cell = ws5.cell(row=r5, column=6)
    link_cell.hyperlink = m['link']
    link_cell.font = Font(color='0563C1', underline='single')
    if cart_status == 'PERLU RE-ADD':
        ws5.cell(row=r5, column=5).fill = PatternFill('solid', fgColor='FCE4D6')
    elif cart_status == 'TIDAK PERLU':
        ws5.cell(row=r5, column=5).fill = PatternFill('solid', fgColor='EDEDED')
    r5 += 1
ws5.column_dimensions['A'].width = 5
ws5.column_dimensions['B'].width = 60
ws5.column_dimensions['C'].width = 22
ws5.column_dimensions['D'].width = 7
ws5.column_dimensions['E'].width = 18
ws5.column_dimensions['F'].width = 55
ws5.freeze_panes = 'A5'
ws5.auto_filter.ref = f'A4:F{r5-1}'

wb.save(OUT)
print('saved', OUT)
print('rows', len(rows), 'total', sum(int(r['total_idr']) for r in rows))
print('status', dict(status_counts), dict(status_totals))
print('categories', dict(cat_totals))
