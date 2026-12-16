from pathlib import Path

p = Path('hardware/schematic/generate_page2_clean.py')
s = p.read_text(encoding='utf-8')

repls = [
    ('"5 V INPUT"', '"PSU 5 V INPUT"'),
    ('"5 V PROTECTION"', '"PSU 5 V PROTECTION"'),
    ('"5 V OUTPUTS"', '"PSU 5 V OUTPUTS"'),
    ('"J5 carrier  ·  J6 relay  ·  J7 PZEM"', '"PSU J5 carrier  ·  PSU J6 relay  ·  PSU J7 PZEM"'),
    ('"No mains on this board. J8 +5V_IN from J5; JP1 bridge for PSU, open for USB."',
     '"No mains on this board. CAR J8 +5V_IN from PSU J5; JP1 bridge for PSU, open for USB."'),
    ('"J8  +5V_IN / GND"', '"CAR J8  +5V_IN / GND"'),
    ('g.card(ax, 8.0, 2.5, 1.8, 1.3, "J6", "1 BUTTON\\n2 GND\\npanel button",',
     'g.card(ax, 8.0, 2.5, 1.8, 1.3, "CAR J6", "1 BUTTON\\n2 GND\\npanel button",'),
    ('ports = [("GPIO17", 7.55), ("GPIO18", 7.05), ("GPIO4", 5.9), ("GPIO5", 3.15)]',
     'ports = [("GPIO17", 7.55), ("GPIO18", 7.05), ("GPIO4", 5.9)]'),
    ('"J2: 1 NC · 2 PZEM_RX_5V · 3 PZEM_TX_5V · 4 GND*\\n"',
     '"CAR J2: 1 NC · 2 PZEM_RX_5V · 3 PZEM_TX_5V · 4 GND*\\n"'),
    ('"5 V / GND from PSU J7 (not J2)\\n"', '"5 V / GND from PSU J7 (not CAR J2)\\n"'),
    ('g.card(ax, 16.0, 7.4, 2.6, 1.8, "J2  PZEM", "1 NC\\n2 RX\\n3 TX\\n4 GND*",',
     'g.card(ax, 16.0, 7.4, 2.6, 1.8, "CAR J2  PZEM", "1 NC\\n2 RX\\n3 TX\\n4 GND*",'),
    ('"*J2 pin 4 is spare; do not double-connect GND."',
     '"*CAR J2 pin 4 is spare; do not double-connect GND."'),
    ('"J3: 1 NC · 2 GND* · 3/4 RELAY_IN\\n"', '"CAR J3: 1 NC · 2 GND* · 3/4 RELAY_IN\\n"'),
    ('"J6: VCC/GND to K1 · Q1 pulls both IN low\\n"',
     '"PSU J6: +5V/GND to K1 VCC/GND · Q1 pulls both IN low\\n"'),
    ('g.card(ax, 16.0, 3.6, 2.6, 1.5, "J3  RELAY", "1 NC\\n2 GND*\\n3/4 IN tied",',
     'g.card(ax, 16.0, 3.6, 2.6, 1.5, "CAR J3  RELAY", "1 NC\\n2 GND*\\n3/4 IN tied",'),
    ('"VCC/GND from J6\\nIN1/IN2 ← J3"', '"VCC/GND from PSU J6\\nIN1/IN2 ← CAR J3"'),
    ('"*J3 pin 2 is spare; relay GND from J6."',
     '"*CAR J3 pin 2 is spare; relay GND from PSU J6."'),
    ('"J6 +5V/GND → K1 VCC/GND;  J7 +5V/GND → PZEM.  J2/J3 GND pins are SPARE."',
     '"PSU J6 +5V/GND → K1 VCC/GND;  PSU J7 +5V/GND → PZEM.  CAR J2/J3 GND pins are SPARE."'),
]
for old, new in repls:
    if old not in s:
        print('MISS', old[:70])
    s = s.replace(old, new)

# Add GPIO5 -> SW1 arrow after ports loop
needle = '''    for label, y in ports:
        g.netlabel(ax, 11.35, y, label, g.SIG_COL, 5.4)
        g.wire(ax, [(8.85, y), (11.1, y)], g.SIG_COL, 1.4, arrow=True)
'''
repl = '''    for label, y in ports:
        g.netlabel(ax, 11.35, y, label, g.SIG_COL, 5.4)
        g.wire(ax, [(8.85, y), (11.1, y)], g.SIG_COL, 1.4, arrow=True)

    # GPIO5 goes to the panel button, not to the right edge
    g.wire(ax, [(6.2, 4.7), (6.2, 3.8)], g.SIG_COL, 1.4, arrow=True)
    g.netlabel(ax, 6.55, 4.25, "GPIO5", g.SIG_COL, 5.2)
    g.wire(ax, [(7.75, 3.15), (8.0, 3.15)], g.SIG_COL, 1.2, arrow=True)
'''
if needle not in s:
    print('MISS ports block')
else:
    s = s.replace(needle, repl)

p.write_text(s, encoding='utf-8')
print('patched page2 names')
