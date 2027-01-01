# -*- coding: utf-8 -*-
import json, os, re, html

import os, sys
REPO = os.environ.get('QARENLY_REPO') or os.getcwd()
SRC_PATH = os.environ.get('QARENLY_SRC') or os.path.join(REPO, 'index.html')
OUT = os.environ.get('QARENLY_OUT') or REPO
BASE = os.environ.get('QARENLY_BASE') or 'https://ma443604-droid.github.io/qarenly'
if not os.path.isfile(SRC_PATH):
    sys.exit(f"مش لاقي index.html في: {SRC_PATH}\nشغّل الأمر من جذر المستودع أو حدد QARENLY_SRC")
SRC = open(SRC_PATH, encoding='utf-8').read()
_i = SRC.index('const DATA='); _j = SRC.index('const fmt=', _i)
DATA = json.loads(SRC[_i+len('const DATA='):_j].rstrip().rstrip(';'))
SITE = 'قارِنلي'
UPD = DATA['updated']
print(f"قارِنلي — توليد الصفحات | بيانات {UPD} | {len(DATA['phones'])} موبايل | {len(DATA['cars'])} عربية")

AR_D = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def ar(n):
    n = int(round(float(n)))
    s = f'{n:,}'.replace(',', '٬')
    return s.translate(AR_D)
def lat(n):
    return f'{int(round(float(n))):,}'
MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def ardate(d):
    y, m, dd = d.split('-')
    return f'{int(dd)} {MONTHS[int(m)-1]} {y}'.translate(AR_D).replace(' ٢٠', ' ٢٠')
def esc(s): return html.escape(str(s), quote=True)

SLUG = {'a56':'samsung-galaxy-a56-5g','a36':'samsung-galaxy-a36-5g','a26':'samsung-galaxy-a26-5g',
'a17':'samsung-galaxy-a17-5g','s25fe':'samsung-galaxy-s25-fe','m55':'samsung-galaxy-m55-5g',
'rn15p':'xiaomi-redmi-note-15-pro','rn14':'xiaomi-redmi-note-14','r15c':'xiaomi-redmi-15c',
'c85':'realme-c85','c75':'realme-c75','n60':'realme-note-60','reno13':'oppo-reno-13-5g',
'reno14':'oppo-reno-14-5g','x6c':'honor-x6c','hot60i':'infinix-hot-60i','n50s':'infinix-note-50s-5g',
'ip16':'iphone-16','ip15':'iphone-15','ip17':'iphone-17',
'ra5':'xiaomi-redmi-a5','rn14p':'xiaomi-redmi-note-14-pro','rn15':'xiaomi-redmi-note-15-5g','x7d':'honor-x7d','a16':'samsung-galaxy-a16','a17g':'samsung-galaxy-a17-4g','ip16p':'iphone-16-pro','ip17p':'iphone-17-pro','s25u':'samsung-galaxy-s25-ultra','r14c':'xiaomi-redmi-14c','ip16e':'iphone-16e','rn15pp':'xiaomi-redmi-note-15-pro-plus-5g','ip16pl':'iphone-16-plus','a55':'samsung-galaxy-a55-5g'}

PHONES = DATA['phones']; CARS = DATA['cars']
STORES = sorted({o['store'] for p in PHONES for o in p['offers']})
STORES_TXT = ' و'.join(STORES)
for p in PHONES:
    # العروض اللي عليها oos (Sold Out) مش بتدخل في نطاق السعر ولا «أرخص سعر»
    p['_has_live'] = any(not o.get('oos') for o in p['offers'])
    p['_live'] = [o for o in p['offers'] if not o.get('oos')] or p['offers']
    p['_lo'] = min(o['price'] for o in p['_live'])
    p['_hi'] = max(o['price'] for o in p['_live'])
    p['_cheap'] = min(p['_live'], key=lambda o: o['price'])
    p['_slug'] = SLUG.get(p['id'], f"{p['brand'].lower()}-{p['id']}")
for c in CARS:
    c['_lo'] = min(o['price'] for o in c['offers'])
    c['_hi'] = max(o['price'] for o in c['offers'])
    c['_cheap'] = min(c['offers'], key=lambda o: o['price'])
    c['_slug'] = c['id']

# ---------- سجل صفحات المقارنة (مصدر واحد للحقيقة) ----------
PAIRS = [('a17','rn14','سامسونج جالاكسي A17 5G ولا شاومي ريدمي نوت 14؟'),
         ('a17','rn15p','سامسونج A17 ولا شاومي ريدمي نوت 15 برو؟'),
         ('a56','rn15p','سامسونج A56 ولا شاومي ريدمي نوت 15 برو؟'),
         ('a36','a26','سامسونج A36 ولا سامسونج A26؟'),
         ('ip15','ip16','آيفون 15 ولا آيفون 16؟')]
BRAND_PAIRS = [('Xiaomi','Samsung','شاومي ولا سامسونج؟ أسعار موديلات الاتنين في مصر','xiaomi-vs-samsung'),
               ('Oppo','Samsung','سامسونج ولا أوبو؟ أسعار موديلات الاتنين في مصر','oppo-vs-samsung'),
               ('realme','Xiaomi','ريلمي ولا شاومي؟ أسعار موديلات الاتنين في مصر','realme-vs-xiaomi'),
               ('Apple','Samsung','آيفون ولا سامسونج؟ أسعار موديلات الاتنين في مصر','iphone-vs-samsung'),
               ('Honor','Xiaomi','هونر ولا شاومي؟ أسعار موديلات الاتنين في مصر','honor-vs-xiaomi'),
               ('Infinix','Xiaomi','إنفينكس ولا شاومي؟ أسعار موديلات الاتنين في مصر','infinix-vs-xiaomi'),
               ('Itel','Infinix','آيتل ولا إنفينكس؟ أرخص موبايلات الاتنين في مصر','itel-vs-infinix')]
_PBY = {p['id']: p for p in PHONES}
COMPARE_LINKS = []
for _x, _y, _h in PAIRS:
    if _x in _PBY and _y in _PBY:
        COMPARE_LINKS.append((f"{BASE}/compare/{_PBY[_x]['_slug']}-vs-{_PBY[_y]['_slug']}.html", _h, {_x, _y}, set()))
for _ba, _bb, _h, _sl in BRAND_PAIRS:
    COMPARE_LINKS.append((f"{BASE}/compare/{_sl}.html", _h, set(), {_ba, _bb}))

# ---------- الحدود السعرية ----------
BAND_DEFS = [('under-10000', 'تحت ١٠٠٠٠ جنيه', lambda x: x < 10000),
             ('10000-20000', 'من ١٠ لـ ٢٠ ألف', lambda x: 10000 <= x < 20000),
             ('20000-30000', 'من ٢٠ لـ ٣٠ ألف', lambda x: 20000 <= x < 30000),
             ('30000-50000', 'من ٣٠ لـ ٥٠ ألف', lambda x: 30000 <= x < 50000),
             ('over-50000', 'أكثر من ٥٠ ألف', lambda x: x >= 50000)]
def band_slug(x):
    for _s, _t, _f in BAND_DEFS:
        if _f(x): return _s
    return 'under-10000'

CSS = """
:root{--ink:#0d1b2a;--ink2:#22364d;--muted:#6b7c8f;--line:#e6e2dc;--paper:#f7f4ef;--accent:#ff6a3d;--accent2:#ffb703;--good:#0f9d58;--chip:#f1ede6;--r:16px}
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{font-family:'Cairo',system-ui,sans-serif;background:var(--paper);color:var(--ink);line-height:1.75;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.wrap{max-width:880px;margin:0 auto;padding:0 16px}
.top{background:#0d1b2a;color:#fff}
.top .wrap{display:flex;align-items:center;gap:10px;height:56px}
.mark{width:30px;height:30px;border-radius:9px;background:linear-gradient(135deg,var(--accent),var(--accent2));display:grid;place-items:center;color:#12203c;font-weight:900}
.brand{font-weight:900;font-size:18px}
.brand small{display:block;font-size:10px;color:#9fb3c8;letter-spacing:.4px}
.hero{padding:22px 0 18px;color:#fff;background:linear-gradient(160deg,#0d1b2a,#17304a)}
.hero h1{margin:0 0 8px;font-size:clamp(20px,5.4vw,29px);line-height:1.35;font-weight:900}
.hero p{margin:0;color:#c3d2e0;font-size:13.5px}
.crumb{font-size:12px;color:#9fb3c8;margin-bottom:8px}
.crumb a{color:#c9d8e6}
main{padding:18px 0 40px}
.card{background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:16px;margin:0 0 14px;box-shadow:0 2px 4px rgba(13,27,42,.04),0 12px 28px rgba(13,27,42,.06)}
h2{font-size:17px;margin:0 0 10px;font-weight:900}
h3{font-size:14px;margin:14px 0 6px}
p{margin:0 0 10px;font-size:14px}
.big{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline}
.price{font-size:30px;font-weight:900;color:#0d1b2a}
.price i{font-style:normal;font-size:13px;color:var(--muted);font-weight:700}
.pill{background:var(--chip);border-radius:999px;padding:4px 11px;font-size:12px;font-weight:700;color:var(--ink2)}
.pill.g{background:#e7f6ee;color:#0b6b3d}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{text-align:right;padding:9px 6px;border-bottom:1px solid var(--line);vertical-align:middle}
th{color:var(--muted);font-size:11.5px;font-weight:700}
td b{font-weight:800}
tr:last-child td{border-bottom:0}
.btn{display:inline-block;background:#0d1b2a;color:#fff;border-radius:12px;padding:11px 18px;font-weight:800;font-size:13.5px}
.btn.alt{background:var(--accent)}
.links{display:flex;flex-wrap:wrap;gap:8px}
.pcard{display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.pimg{width:150px;height:150px;object-fit:contain;background:#fbfaf8;border:1px solid var(--line);border-radius:14px;padding:8px}
.rel{display:flex;flex-direction:column;gap:2px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:9px 12px;min-width:170px;flex:1 1 170px}
.rel b{font-size:12.5px;font-weight:800;line-height:1.35}
.rel span{font-size:11.5px;color:var(--muted);font-weight:700}
.links a{background:#fff;border:1px solid var(--line);border-radius:11px;padding:8px 12px;font-size:12.5px;font-weight:700}
.links a:hover{border-color:var(--accent)}
.note{font-size:12px;color:var(--muted)}
.rev{display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:13px}
.st{background:#fff7e6;color:#8a5a00;border-radius:9px;padding:4px 10px;font-weight:900}
.iss{background:#fff1ec;border:1px solid #ffd9cc;border-radius:11px;padding:9px 11px;font-size:13px;margin-top:10px}
footer{background:#0d1b2a;color:#9fb3c8;padding:22px 0;font-size:12px;line-height:1.9}
footer a{color:#dbe6f0}
"""

_HERE = os.path.dirname(os.path.abspath(__file__))
TEXTS = {}
_tp = os.path.join(_HERE, 'texts.json')
if os.path.isfile(_tp):
    try:
        TEXTS = json.load(open(_tp, encoding='utf-8'))
    except Exception:
        TEXTS = {}

GENERATED = []

def page(path, title, desc, canonical, og_img, body, extra_head='', ld=''):
    os.makedirs(os.path.dirname(os.path.join(OUT, path)) or OUT, exist_ok=True)
    depth = path.count('/')
    rel = '../' * depth
    doc = f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE}">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
{f'<meta property="og:image" content="{esc(og_img)}">' if og_img else ''}
<meta name="twitter:card" content="summary_large_image">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}assets/p.css">
{extra_head}{f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ''}
<script src="{rel}assets/analytics.js" defer></script>
</head><body>
<div class="top"><div class="wrap"><a class="mark" href="{BASE}/">ق</a><a class="brand" href="{BASE}/">{SITE}<small>QARENLY · EGYPT</small></a></div></div>
{body}
<footer><div class="wrap">
<b style="color:#fff">قارِنلي</b> — أسعار الموبايلات من {STORES_TXT}، وأسعار العربيات من سعر الوكيل ومتوسط السوق (ContactCars). الأسعار بتتغير؛ السعر النهائي والضمان على صفحة المتجر. آخر تحديث: {ardate(UPD)}.<br>
<span style="display:block;margin-top:8px;color:#cfd8e3">الإفصاح: الموقع بيستخدم لينكات عمولة (Affiliate) — لو اشتريت من لينك على الموقع، ممكن نكسب عمولة من المتجر من غير أي زيادة في السعر اللي بتدفعه.</span>
<a href="{BASE}/">الموقع</a> · <a href="{BASE}/mobile/">كل الموبايلات</a> · <a href="{BASE}/cars/">كل العربيات</a>
</div></footer>
</body></html>"""
    open(os.path.join(OUT, path), 'w', encoding='utf-8').write(doc)
    GENERATED.append(path)

# ---------- phone pages ----------
def phone_page(p):
    name = p['name_ar']
    lo, hi = p['_lo'], p['_hi']
    spread = hi - lo
    stores = ' و'.join(sorted({o['store'] for o in p['offers']}))
    title = f"سعر ومواصفات {name} في مصر | {SITE}"
    scr = p['screen'].split('"')[0]
    desc = ((f"سعر {name} في مصر: من {lat(lo)} ج.م عند {p['_cheap']['store']}"
            + (f" لـ {lat(hi)} ج.م" if hi > lo else "")) if p['_has_live'] else
            f"سعر {name} في مصر: غير متوفر حاليًا في المتاجر اللي بنتابعها")
    desc += (f". رام {p['ram']}، تخزين {p['storage']}، بطارية {p['battery']}، شاشة {scr} بوصة"
            + (f" وتقييم {p['opinions']['rating']} من {p['opinions']['count']} مستخدم" if p.get('opinions') else "")
            + ". كل الأسعار بمصدرها وتاريخها.")
    _orows = []
    for o in sorted(p['offers'], key=lambda o: o['price']):
        _badge = ' <span class="note">(غير متوفر)</span>' if o.get('oos') else ''
        _sel = f' <span class="note">· {esc(o["seller"])}</span>' if o.get('seller') else ''
        _orows.append(f"<tr><td><b>{esc(o['store'])}</b>{_sel}{_badge}</td><td><b>{ar(o['price'])}</b> ج.م</td>"
                      f"<td class='note'>{ardate(o['date'])}</td>"
                      f"<td><a class='note' href='{esc(o['url'])}' target='_blank' rel='nofollow noopener'>المصدر ↗</a></td></tr>")
    offers = ''.join(_orows)
    specs = [('الرام', f"{p['ram']} جيجا"), ('التخزين', f"{p['storage']} جيجا"), ('المعالج', p['chip']),
             ('الشاشة', p['screen']), ('الكاميرا', p['camera']), ('البطارية', f"{p['battery']} مللي أمبير"),
             ('الشبكة', p['network']), ('الحالة', 'جديد' if p['condition'] == 'new' else 'مستعمل')]
    specrows = ''.join(f"<tr><th>{k}</th><td>{esc(v)}</td></tr>" for k, v in specs)
    rev = ''
    if p.get('opinions'):
        o = p['opinions']
        v = o.get('video')
        rev = f"""<div class="card"><h2>آراء الناس في {esc(name)}</h2>
<div class="rev"><span class="st">★ {o['rating']}</span><span>{esc(o['count'])} تقييم على {esc(o['store'])}</span>
<a class="pill" href="{esc(o['url'])}" target="_blank" rel="nofollow noopener">كل التقييمات ↗</a>
{f'<a class="pill" href="{esc(v["url"])}" target="_blank" rel="nofollow noopener">▶ مراجعة {esc(v["channel"])}</a>' if v else ''}</div>
{f'<div class="iss">⚠ أشهر شكوى في التقييمات: {esc(o["issues"][0])}</div>' if o.get('issues') else ''}
</div>"""
    same_brand = [q for q in PHONES if q['brand'] == p['brand'] and q['id'] != p['id']][:4]
    near = [q for q in PHONES if q['id'] != p['id'] and abs(q['_lo'] - lo) <= max(2500, lo * 0.15)][:5]
    rel = ''
    if same_brand or near:
        items = ''.join(f"<a class='rel' href='{BASE}/mobile/{q['_slug']}.html'><b>{esc(q['name_ar'])}</b><span>من {ar(q['_lo'])} ج.م</span></a>"
                        for q in (same_brand + near)[:6])
        rel = f"<div class='card'><h2>موبايلات تانية في نفس الحدود السعرية</h2><div class='links'>{items}</div></div>"
    _cmp = ''.join(f"<a href='{u}'>{esc(lbl)}</a>" for u, lbl, ids, brs in COMPARE_LINKS
                   if p['id'] in ids or p['brand'] in brs)
    cmp_card = (f"<div class='card'><h2>قارن {esc(name)} بموديل تاني</h2>"
                f"<p class='note'>مقارنات جاهزة بالأرقام: السعر في كل متجر، والمواصفات جنب بعض.</p>"
                f"<div class='links'>{_cmp}</div></div>") if _cmp else ''
    _bs = band_slug(lo)
    _bt = next(t for s_, t, f_ in BAND_DEFS if s_ == _bs)
    quick = (f"<div class='card'><h2>تصفح من هنا</h2><div class='links'>"
             f"<a href='{BASE}/mobile/brand/{p['brand'].lower()}.html'>كل موبايلات {esc(p['brand'])}</a>"
             f"<a href='{BASE}/mobile/{_bs}.html'>موبايلات {esc(_bt)}</a>"
             f"<a href='{BASE}/mobile/'>كل الموبايلات</a>"
             f"<a href='{BASE}/'>الرئيسية</a></div></div>")
    diff = f" الفارق بين أرخص وأغلى سعر <b>{ar(spread)} ج.م</b> — يعني تستاهل تقارن قبل ما تطلب." if spread > 0 else " دلوقتي سعر واحد متاح لينا؛ بنراجع أسعار المتاجر كل يوم."
    _tx = TEXTS.get(p['id'])
    lead = f'<div class="card"><h2>عن {esc(name)} بالأرقام</h2><p>{esc(_tx["text"])}</p></div>' if _tx else ''
    body = f"""<header class="hero"><div class="wrap">
<div class="crumb"><a href="{BASE}/">قارِنلي</a> › <a href="{BASE}/mobile/">موبايلات</a> › {esc(name)}</div>
<h1>سعر ومواصفات {esc(name)} في مصر</h1>
<p>أسعار {stores} بمصدرها وتاريخها · آخر تحديث {ardate(UPD)}</p></div></header>
<main class="wrap">
<div class="card">
<div class="pcard">
{f'<img class="pimg" src="{esc(p["img"])}" alt="{esc(name)}" width="150" height="150" loading="lazy">' if p.get('img') else ''}
<div class="big">{('<span class="price">' + ar(lo) + '<i> ج.م</i></span>' +
'<span class="pill g">أرخص متجر: ' + esc(p['_cheap']['store']) + '</span>' +
(f'<span class="pill">لحد {ar(hi)} ج.م</span>' if hi > lo else '')) if p['_has_live'] else
'<span class="price" style="font-size:26px">غير متوفر حاليًا</span><span class="pill">مش بنعرض سعر قديم كأنه الحالي</span>'}
<span class="pill">{esc(p['network'])}</span><span class="pill">{p['ram']} جيجا رام</span></div>
</div>
<p style="margin-top:12px">{('سعر ' + esc(name) + ' بيبدأ من <b>' + ar(lo) + ' ج.م</b> عند ' + esc(p['_cheap']['store']) + '، وده السعر اللي شفناه يوم ' + ardate(p['_cheap']['date']) + '. ') if p['_has_live'] else ('<b>' + esc(name) + ' مش متوفر حاليًا</b> في المتاجر اللي بنتابعها. آخر سعر شفناه كان ' + ar(lo) + ' ج.م عند ' + esc(p['_cheap']['store']) + ' يوم ' + ardate(p['_cheap']['date']) + ' — بنعرضه كمعلومة تاريخية مش كسعر حالي. ')}{diff}</p>
<h2>الأسعار في المتاجر</h2>
<table><thead><tr><th>المتجر</th><th>السعر</th><th>تاريخ السعر</th><th></th></tr></thead><tbody>{offers}</tbody></table>
<p class="note">الأسعار بتتغير كل يوم. اضغط «المصدر» تشوف السعر الحالي على صفحة المتجر قبل ما تشتري.</p>
</div>
{lead}
<div class="card"><h2>مواصفات {esc(name)}</h2><table><tbody>{specrows}</tbody></table></div>
{rev}
{rel}
{cmp_card}
{quick}
<div class="card"><h2>قارن {esc(name)} بغيره</h2>
<p>افتح الموقع واختار لحد ٧ موبايلات وتشوف المواصفات والأسعار جنب بعض، وتصدّر المقارنة PDF.</p>
<a class="btn" href="{BASE}/#phones">افتح المقارنة</a></div>
</main>"""
    ld = {"@context": "https://schema.org", "@type": "Product",
          "name": name, "brand": {"@type": "Brand", "name": p['brand']},
          "sku": p['id'], "image": p.get('img'),
          "offers": {"@type": "AggregateOffer", "priceCurrency": "EGP", "lowPrice": lo, "highPrice": hi,
                     "offerCount": len(p['offers']),
                     "offers": [{"@type": "Offer", "price": o['price'], "priceCurrency": "EGP",
                                 "availability": "https://schema.org/OutOfStock" if o.get("oos") else "https://schema.org/InStock",
                                 "seller": {"@type": "Organization", "name": o['store']},
                                 "url": o['url'], "priceValidUntil": o['date']} for o in p['offers']]}}
    if p.get('opinions'):
        c = int(str(p['opinions']['count']).replace(',', '') or 0)
        if c > 0:
            ld["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": p['opinions']['rating'],
                                     "reviewCount": c, "bestRating": 5}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "قارِنلي", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "موبايلات", "item": BASE + "/mobile/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": f"{BASE}/mobile/{p['_slug']}.html"}]}
    page(f"mobile/{p['_slug']}.html", title, desc, f"{BASE}/mobile/{p['_slug']}.html", p.get('img'), body,
         ld=[ld, bc] if False else '', extra_head='')
    # write both LD blocks properly
    fp = os.path.join(OUT, f"mobile/{p['_slug']}.html")
    s = open(fp, encoding='utf-8').read()
    s = s.replace('</head>', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n<script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>\n</head>')
    open(fp, 'w', encoding='utf-8').write(s)
    return f"{BASE}/mobile/{p['_slug']}.html"

urls = []
for p in PHONES:
    urls.append(phone_page(p))
