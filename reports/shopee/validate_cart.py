import csv
import re

rows = list(csv.DictReader(open('reports/shopee/cart_final_items.csv', encoding='utf-8')))
items = [(r['shop'], r['item'], r['variant'], int(r['qty'])) for r in rows]

def pack_size(name):
    m = re.search(r'(\d+)\s*pcs', name, re.I)
    return int(m.group(1)) if m else 1

def find(*keywords, exclude=()):
    out = []
    for shop, name, variant, qty in items:
        blob = (name + ' ' + variant).lower()
        if all(k.lower() in blob for k in keywords) and not any(x.lower() in blob for x in exclude):
            out.append((shop, name, variant, qty))
    return out

def qty_of(*keywords, exclude=()):
    return sum(x[3] for x in find(*keywords, exclude=exclude))

def pieces_of(*keywords, exclude=()):
    return sum(x[3] * pack_size(x[1]) for x in find(*keywords, exclude=exclude))

checks = [
    ('ESP32-S3 N16R8', qty_of('esp32-s3', 'n16r8'), 1),
    ('PZEM-004T V4', qty_of('pzem-004t'), 1),
    ('HLK-5M05', qty_of('hlk-5m05'), 1),
    ('Relay HW-383', qty_of('hw-383'), 1),
    ('74HCT125D', qty_of('74hct125'), 1),
    ('Adapter SOP14', qty_of('sop14'), 1),
    ('AO3400A', qty_of('ao3400'), 3),
    ('Tactile 6x6x5 pieces', pieces_of('tactile', '6x6x5') + pieces_of('tuch switch', '6x6x5'), 10),
    ('Cap tactile 15mm', qty_of('cap for tactile'), 1),
    ('Fuse 6.3A', qty_of('6.3a', 'fuse'), 2),
    ('Fuse holder BLX-A', qty_of('fuse holder'), 2),
    ('MOV 10D271K', qty_of('10d271k'), 1),
    ('TCO 96C', qty_of('thermofuse', '96'), 2),
    ('PTC 1A', qty_of('ptc'), 2),
    ('TVS SMBJ5.0A', qty_of('smbj5.0a'), 2),
    ('Header female', qty_of('header female'), 2),
    ('Header male', qty_of('header', 'male'), 2),
    ('Terminal KF301', qty_of('kf301'), 2),
    ('M4x16', qty_of('m4 x 16'), 5),
    ('M4x12', qty_of('m4 x 12'), 4),
    ('JST 2P PCB', qty_of('lurus,2 pin'), 5),
    ('JST 2P cable', qty_of('sepasang kabel jst'), 3),
    ('JST 4P cable', qty_of('xh2.54 4p'), 2),
    ('JST 4P male-female set', qty_of('male female', '4 pin'), 2),
    ('JST 4P PCB', qty_of('lurus,4 pin'), 2),
    ('Gland KSS 5-10mm', qty_of('m16', '5-10mm'), 1),
    ('Socket DV DSMS', qty_of('dsms-2p'), 1),
    ('Plug DV DIP', qty_of('dip-2p'), 1),
    ('M4 nut', qty_of('mur hexagon'), 2),
    ('M4 spring washer', qty_of('ring per ver'), 2),
    ('M4 flat washer', qty_of('ring plat wp'), 2),
    ('Ring terminal M4', qty_of('ring skun'), 4),
    ('Gasket silicone', qty_of('silicone rubber sheet'), 1),
    ('Cable ties', qty_of('kabel ties'), 1),
    ('Label vinyl', qty_of('sticker label vinyl'), 1),
    ('Dymo tape', qty_of('dymo'), 1),
    ('Mains NYYHY', qty_of('nyyhy'), 1),
    ('Hookup red+black', qty_of('kabel silikon'), 4),
    ('Heat shrink', qty_of('heat shrink'), 2),
    ('M3x8 pieces', pieces_of('button head cap m3 x 8mm') + qty_of('button l stainless m3 x 8'), 20),
    ('M3x16 pan head', qty_of('pan head', 'm3 x 16'), 4),
    ('Insert M3', qty_of('nut insert', 'm3-5'), 8),
    ('1N4007 pieces', pieces_of('1n4007'), 1),
    ('Resistor 1k', qty_of('1k 0805'), 10),
    ('Resistor 10k', qty_of('10k 0805'), 10),
    ('Resistor 20k', qty_of('20k 0805'), 10),
    ('Resistor 100k 1% pieces', pieces_of('100k', '1%'), 10),
    ('100uF', qty_of('100uf'), 2),
    ('100nF pieces', pieces_of('100nf'), 1),
    ('Thermal pad', qty_of('thermal pad'), 1),
    ('Grommet 10mm', qty_of('grommet', '10 mm'), 2),
]

print(f"{'CHECK':32} {'GOT':>4} {'MIN':>4}  STATUS")
fails = []
for name, got, minimum in checks:
    ok = got >= minimum
    if not ok:
        fails.append(name)
    print(f"{name:32} {got:>4} {minimum:>4}  {'PASS' if ok else 'FAIL'}")

wrong = [
    ('countersunk M3x16', find('jfl', 'm3 x 16')),
    ('100k 5%', find('100k', '5%')),
]
for name, hits in wrong:
    print(f"ABSENT {name:24} {'PASS' if not hits else 'FAIL ' + str(hits)}")

print('\nFAILS:', fails if fails else 'none')
