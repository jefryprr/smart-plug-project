from pathlib import Path

p = Path('hardware/schematic/generate_page2_clean.py')
s = p.read_text(encoding='utf-8')
s = s.replace('g.pin(ax, 4.6, 9.25, " +5V_PRE", "right", g.P5_COL, 6.0, True)',
              'g.pin(ax, 4.45, 9.45, " +5V_PRE", "left", g.P5_COL, 6.0, True)')
s = s.replace('g.pin(ax, 4.6, 8.65, " GND", "right", g.GND_COL, 6.0, True)',
              'g.pin(ax, 4.45, 8.85, " GND", "left", g.GND_COL, 6.0, True)')
s = s.replace('    g.note(ax, 2.8, 7.55, "+5V_PRE / GND", size=5.4, color=g.P5_COL)\n', '')
s = s.replace('    g.note(ax, 2.55, 4.85, "+5V / GND", size=5.2, color=g.P5_COL)\n', '')
s = s.replace('    g.netlabel(ax, 5.0, 9.05, "+5V/GND", g.P5_COL, 5.2)\n', '')
p.write_text(s, encoding='utf-8')
print('cleaned page2 labels')
