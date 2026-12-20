# -*- coding: utf-8 -*-
"""يولّد بوست «أسعار الأسبوع» من بيانات الموقع."""
import json, os, sys
REPO = os.environ.get('QARENLY_REPO') or os.getcwd()
SRC = os.environ.get('QARENLY_SRC') or os.path.join(REPO, 'index.html')
if not os.path.isfile(SRC):
    sys.exit(f"مش لاقي index.html في: {SRC} — شغّل من جذر المستودع")
h = open(SRC, encoding='utf-8').read()
i = h.index('const DATA='); j = h.index('const fmt=', i)
D = json.loads(h[i+len('const DATA='):j].rstrip().rstrip(';'))
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def ar(n): return f'{int(round(n)):,}'.replace(',', '٬').translate(AR)
BANDS = [('تحت ١٠ آلاف', 0, 10000), ('١٠–٢٠ ألف', 10000, 20000), ('٢٠–٣٠ ألف', 20000, 30000),
         ('٣٠–٥٠ ألف', 30000, 50000), ('فوق ٥٠ ألف', 50000, 10**9)]
phones = []
for p in D['phones']:
    offs = sorted(p['offers'], key=lambda o: o['price'])
    phones.append(dict(p, lo=offs[0]['price'], cheap=offs[0]['store'], hi=offs[-1]['price'], n=len(offs)))
print(f"📊 أسعار الأسبوع — تحديث {D['updated']}\n")
print("أرخص موبايل في كل فئة:")
for name, a, b in BANDS:
    xs = [p for p in phones if a <= p['lo'] < b]
    if not xs: continue
    p = min(xs, key=lambda p: p['lo'])
    print(f"• {name}: {p['name_ar']} — {ar(p['lo'])} ج.م ({p['cheap']})")
print("\nأكبر فروق بين متجرين:")
for p in sorted([p for p in phones if p['n'] > 1], key=lambda p: p['hi'] - p['lo'], reverse=True)[:3]:
    print(f"• {p['name_ar']}: فرق {ar(p['hi']-p['lo'])} ج.م ({p['cheap']} {ar(p['lo'])} مقابل {ar(p['hi'])})")
cars = sorted(D['cars'], key=lambda c: min(o['price'] for o in c['offers']))
c0 = cars[0]
print(f"\nأرخص عربية جديدة: {c0['name_ar']} — {ar(min(o['price'] for o in c0['offers']))} جنيه (سعر الوكيل)")
print("\nكل الأسعار بمصدرها وتاريخها: https://ma443604-droid.github.io/qarenly/")
