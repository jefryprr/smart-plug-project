from pathlib import Path

p = Path('hardware/schematic/generate_schematic.py')
s = p.read_text(encoding='utf-8')
s = s.replace('PAGE 1/3 — MAINS POWER PATH', 'PAGE 1/4 — MAINS POWER PATH')
p.write_text(s, encoding='utf-8')

p2 = Path('hardware/schematic/generate_page2_clean.py')
s2 = p2.read_text(encoding='utf-8')
s2 = s2.replace('PAGE 2/3 — SELV CONTROL PATH', 'PAGE 2/4 — SELV CONTROL PATH')
s2 = s2.replace('''    g.pin(ax, 4.6, 6.55, " +5V", "right", g.P5_COL, 6.0, True)
    g.pin(ax, 4.6, 5.95, " GND", "right", g.GND_COL, 6.0, True)

''', '')
s2 = s2.replace('''    g.pin(ax, 4.6, 3.55, "+5V", "right", g.P5_COL, 6.0, True)
    g.pin(ax, 4.6, 3.05, "GND", "right", g.GND_COL, 6.0, True)
''', '')
s2 = s2.replace('''    g.wire(ax, [(2.65, 5.1), (2.65, 4.5)], g.P5_COL, 2.0, arrow=True)
    g.wire(ax, [(3.35, 5.1), (3.35, 4.5)], g.GND_COL, 2.0, arrow=True)
''', '''    g.wire(ax, [(2.65, 5.1), (2.65, 4.5)], g.P5_COL, 2.0, arrow=True)
    g.wire(ax, [(3.35, 5.1), (3.35, 4.5)], g.GND_COL, 2.0, arrow=True)
    g.note(ax, 2.55, 4.85, "+5V / GND", size=5.2, color=g.P5_COL)
''')
s2 = s2.replace('''    # 5V into carrier
    g.wire(ax, [(4.6, 9.25), (5.45, 9.25)], g.P5_COL, 2.0, arrow=True)''', '''    ax.text(5.45, 1.95,
            "Carrier decoupling: C1 100 uF, C2/C3 100 nF, C4 100 nF  ·  "
            "TP1 +5V, TP2 GND, TP4 RELAY_GATE, TP5 BUTTON",
            fontsize=5.4, color=g.MUTED, va="center", ha="left", zorder=8)

    # 5V into carrier
    g.wire(ax, [(4.6, 9.25), (5.45, 9.25)], g.P5_COL, 2.0, arrow=True)''')
p2.write_text(s2, encoding='utf-8')
print('patched page1/2')
