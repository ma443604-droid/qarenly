# -*- coding: utf-8 -*-
"""يولّد seo-build/texts.json من نفس بيانات index.html (DATA) — أرقام بس، من غير أي رأي.
بيتشغّل أوتوماتيك من build.py قبل توليد الصفحات، فالنص بيتحدّث مع أي تغيير في الأسعار.
"""
import json, os, re, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AR = '٠١٢٣٤٥٦٧٨٩'

def _d(s):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(s))

def ar(n):
    return _d(f"{round(float(n)):,}".replace(',', '٬'))

BANDS = [(0, 10000, 'تحت ١٠ آلاف'), (10000, 20000, '١٠–٢٠ ألف'),
         (20000, 30000, '٢٠–٣٠ ألف'), (30000, 50000, '٣٠–٥٠ ألف'),
         (50000, 10**12, 'فوق ٥٠ ألف')]

def band_of(lo):
    for a, b, name in BANDS:
        if a <= lo < b:
            return name
    return BANDS[-1][2]

def load_data():
    t = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'const DATA=(\{.*?\});', t, re.S)
    return json.loads(m.group(1))

def main():
    import importlib.util
    spec = importlib.util.spec_from_file_location('gen', os.path.join(HERE, 'gen.py'))
    gen = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(gen)
        slug_map = gen.SLUG
    except Exception:
        slug_map = {}
    d = load_data()
    phones = [p for p in d['phones']]
    for p in phones:
        live = [o for o in p['offers'] if not o.get('oos')] or p['offers']
        p['_lo'] = min(o['price'] for o in live)
    out = {}
    for p in phones:
        live = [o for o in p['offers'] if not o.get('oos')]
        has_live = bool(live)
        if not has_live:
            live = p['offers']
        lo_o = min(live, key=lambda o: o['price'])
        hi_o = max(p['offers'], key=lambda o: o['price'])
        lo, hi = lo_o['price'], hi_o['price']
        band = band_of(p['_lo'])
        name = p['name_ar']
        date = lo_o['date']
        dtxt = None
        try:
            import datetime
            y, m_, dd = [int(x) for x in date.split('-')]
            months = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
            dtxt = f"{_d(dd)} {months[m_-1]} {_d(y)}"
        except Exception:
            dtxt = date
        parts = []
        h = int(hashlib.md5(p['id'].encode()).hexdigest(), 16)
        variant = h % 2
        if not has_live:
            # مفيش عرض متاح: منقولش "متاح من" ولا "أرخص سعر" — بنقول آخر سعر معروف + إنه مش متوفر
            parts.append(f"آخر سعر معروف لـ{name} هو {ar(lo)} ج.م عند {lo_o['store']}، بتاريخ {dtxt}، والمنتج مش متوفر حاليًا في المتاجر اللي بنتابعها.")
        elif len(live) > 1 and hi > lo:
            if variant == 0:
                parts.append(f"أرخص سعر لـ{name} دلوقتي {ar(lo)} ج.م عند {lo_o['store']}، بتاريخ {dtxt}.")
            else:
                parts.append(f"{name} متاح من {ar(lo)} ج.م عند {lo_o['store']}، والسعر ده بتاريخ {dtxt}.")
            parts.append(f"في المقابل {hi_o['store']} بيسعّره {ar(hi)} ج.م، والفرق بين المتجرين {ar(hi-lo)} ج.م.")
        else:
            parts.append(f"{name} متاح من {ar(lo)} ج.م عند {lo_o['store']}، والسعر ده بتاريخ {dtxt}.")
            parts.append("سعر واحد متاح دلوقتي؛ لو ظهر عند متجر تاني هنحدّث الصفحة.")
        if has_live:
            oos = [o['store'] for o in p['offers'] if o.get('oos') and o['store'] != lo_o['store']]
            if oos:
                parts.append(f"و{('، '.join(oos))} مش متوفر حاليًا.")
        spec_bits = [f"رام {ar(p['ram'])} جيجا", f"تخزين {ar(p['storage'])} جيجا", f"شاشة {_d(p['screen'])}"]
        if p.get('camera'):
            cam = re.sub(r'[^0-9.]', '', str(p['camera']).split()[0]) or ''
            if cam:
                spec_bits.append(f"كاميرا {ar(float(cam))} ميجابكسل")
        spec_bits += [f"بطارية {ar(p['battery'])} مللي أمبير", f"وشبكة {p['network']}"]
        parts.append("المواصفات: " + '، '.join(spec_bits) + '.')
        peers = [q for q in phones if q['id'] != p['id'] and band_of(q['_lo']) == band]
        if peers:
            bat_hi = max(peers, key=lambda q: q['battery'])
            ram_hi = max(peers, key=lambda q: q['ram'])
            bits = []
            if bat_hi['battery'] > p['battery']:
                bits.append(f"بطاريته {ar(p['battery'])} مللي أمبير وأعلى بطارية في الفئة {ar(bat_hi['battery'])} عند {bat_hi['name_ar']}")
            else:
                bits.append(f"بطاريته {ar(p['battery'])} مللي أمبير، وهي الأعلى في الفئة")
            if ram_hi['ram'] > p['ram']:
                bits.append(f"الرام {ar(p['ram'])} جيجا مقابل {ar(ram_hi['ram'])} جيجا عند {ram_hi['name_ar']}")
            else:
                bits.append(f"الرام {ar(p['ram'])} جيجا وهو الأعلى رام في الفئة")
            parts.append(f"وبالمقارنة داخل فئة {band}: " + '، '.join(bits) + '.')
        op = p.get('opinions') or {}
        if op.get('rating') and op.get('count'):
            rating = _d(str(op['rating'])).replace('.', '٫')
            cnt = str(op['count']).replace(',', '')
            cnt = ar(int(cnt)) if cnt.isdigit() else _d(op['count'])
            parts.append(f"تقييمات {op.get('store','المتجر')}: {rating} من {cnt}.")
        if op.get('video', {}).get('channel'):
            parts.append(f"وفيه مراجعة عربية على يوتيوب من {op['video']['channel']}.")
        parts.append(f"الأسعار محدّثة بتاريخ {dtxt}، والصفحة بتتحدّث مع كل مراجعة أسعار.")
        text = ' '.join(parts)
        slug = slug_map.get(p['id'], f"{p['brand'].lower()}-{p['id']}")
        out[p['id']] = {'id': p['id'], 'slug': slug, 'name': name, 'band': band,
                        'lo': round(lo), 'text': text, 'words': len(text.split())}
    json.dump(out, open(os.path.join(HERE, 'texts.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(f"texts.json: {len(out)} نص")

if __name__ == '__main__':
    main()
