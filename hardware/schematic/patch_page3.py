from pathlib import Path

p = Path('hardware/schematic/generate_page3.py')
s = p.read_text(encoding='utf-8')

# Add CT direction and PE hardware notes
s = s.replace('"CT_P / CT_N    CT1 clamp ONLY on L\\n"',
              '"CT_P / CT_N    CT1 clamp ONLY on L; arrow toward load\\n"')
s = s.replace('"PE1: P1 PE -> M4 stud -> X1 PE. Never fused/switched."',
              '"PE1: P1 PE -> M4 stud -> X1 PE. Never fused/switched.\\n"\n            "Ring terminals + M4 nut/washer; continuity test required."')

# Add PSU protection section before the bottom band
needle = '''    # bottom band
    ax.add_patch(Rectangle((0.5, 0.25), 19.0, 0.65, facecolor="#FFF5F5",'''
repl = '''    section(ax, 13.1, 0.95, 6.4, 1.25, "PSU PROTECTION — PIN CONNECTIONS",
            "F1: 1 L_IN      2 L_FUSED  (6.3 A time-lag, BLX-A)\\n"
            "MOV1: 1 L_FUSED  2 N_MAINS  (10D271K, across L-N)\\n"
            "TF1: 1 L_FUSED   2 L_LOAD   (TCO 96 degC, 10 A)\\n"
            "F2: 1 +5V        2 +5V_PRE  (PTC 1 A)\\n"
            "D1: 1 +5V        2 GND      (SMBJ5.0A)\\n"
            "C1/C2: +5V / GND  (100 uF / 100 nF)")

    # bottom band
    ax.add_patch(Rectangle((0.5, 0.25), 19.0, 0.65, facecolor="#FFF5F5",'''
if needle not in s:
    print('MISS bottom band')
else:
    s = s.replace(needle, repl)

p.write_text(s, encoding='utf-8')
print('patched page3')
