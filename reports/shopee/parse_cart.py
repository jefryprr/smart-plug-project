from pathlib import Path
import csv
import re

text = Path('reports/shopee/cart_final_audit.txt').read_text(encoding='utf-8')
lines = [l.strip() for l in text.splitlines() if l.strip()]
items = []
shop = None
i = 0
while i < len(lines):
    l = lines[i]
    if l == 'Shop Section' and i + 1 < len(lines):
        shop = lines[i + 1]
    if l == 'cart_accessibility_item':
        title = lines[i + 1] if i + 1 < len(lines) else ''
        j = i + 2
        variant = ''
        unit = None
        total = None
        while j < len(lines) and lines[j] != 'cart_accessibility_item' and not lines[j].startswith('Shop Section'):
            if lines[j] == 'Variasi:' and j + 1 < len(lines):
                variant = lines[j + 1]
            m = re.fullmatch(r'Rp([\d.]+)', lines[j])
            if m:
                v = int(m.group(1).replace('.', ''))
                if unit is None:
                    unit = v
                else:
                    total = v
            if lines[j].startswith('Total price:'):
                total = int(lines[j].split('Rp')[1].replace('.', ''))
                break
            j += 1
        qty = round(total / unit) if unit and total else None
        items.append((shop, title, variant, unit, total, qty))
    i += 1

with open('reports/shopee/cart_final_items.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['no', 'shop', 'item', 'variant', 'unit_idr', 'total_idr', 'qty'])
    for n, (s, t, v, u, tt, q) in enumerate(items, 1):
        w.writerow([n, s, t, v, u, tt, q])

print('LINES', len(items), 'SUM', sum(x[4] for x in items if x[4]))
