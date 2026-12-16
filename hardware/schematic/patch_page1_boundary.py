from pathlib import Path

p = Path('hardware/schematic/generate_schematic.py')
s = p.read_text(encoding='utf-8')

# Add boundary overlays after PZEM card/labels block, before notes.
needle = '''    note(ax, 13.0, 4.1, "CT1 clamps L only\\n(see page 3)", size=5.6,
         color=SIG_COL, ha="left", va="top", weight="bold")
'''
repl = '''    note(ax, 13.0, 4.1, "CT1 clamps L only\\n(see page 3)", size=5.6,
         color=SIG_COL, ha="left", va="top", weight="bold")

    # Visual boundary inside the two boundary devices.
    for x, y, w, h, name in [
        (0.8, 1.2, 2.8, 3.2, "HLK"),
        (12.4, 1.2, 3.4, 3.2, "PZEM"),
    ]:
        mid = y + h / 2
        ax.add_patch(Rectangle((x, mid), w, h / 2, facecolor="#FFE0E0",
                               edgecolor="none", alpha=0.28, zorder=4.6))
        ax.add_patch(Rectangle((x, y), w, h / 2, facecolor="#DFF5E5",
                               edgecolor="none", alpha=0.28, zorder=4.6))
        ax.plot([x + 0.10, x + w - 0.10], [mid, mid], color=ISO, lw=1.0,
                linestyle=(0, (3, 3)), zorder=6)
        ax.text(x + w - 0.10, y + h - 0.28, "MAINS", ha="right", va="top",
                fontsize=5.2, color="#9B2C2C", fontweight="bold", zorder=8)
        ax.text(x + w - 0.10, y + 0.12, "SELV", ha="right", va="bottom",
                fontsize=5.2, color="#276749", fontweight="bold", zorder=8)
'''
if needle not in s:
    print('MISS boundary block')
else:
    s = s.replace(needle, repl)

p.write_text(s, encoding='utf-8')
print('patched page1 boundary')
