import os
_HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_HERE, 'build2.py')).read())
urls = sorted(set(urls))

def price_rows(p):
    return ''.join(f"<tr><td>{esc(o['store'])}</td><td><b>{ar(o['price'])}</b> ج.م</td><td class='note'>{ardate(o['date'])}</td>"
                   f"<td><a class='note' href='{esc(o['url'])}' target='_blank' rel='nofollow noopener'>المصدر ↗</a></td></tr>"
                   for o in sorted(p['offers'], key=lambda o: o['price']))

def cmp_pair(a, b, h1, slug_hint=''):
    slug = slug_hint or f"{a['_slug']}-vs-{b['_slug']}"
    canon = f"{BASE}/compare/{slug}.html"
    diff = b['_lo'] - a['_lo']; cheap, dear = (a, b) if diff > 0 else (b, a); ad = abs(diff)
    title = f"{h1} | {SITE}"
    desc = (f"الفرق بين {a['name_ar']} و{b['name_ar']} في مصر: {cheap['name_ar']} أرخص بـ {lat(ad)} ج.م. "
            f"سعر كل متجر والمواصفات جنب بعض، وكل سعر بتاريخه.")
    facts = []
    if ad: facts.append(f"{esc(cheap['name_ar'])} أرخص بـ <b>{ar(ad)} ج.م</b> ({ar(cheap['_lo'])} ج.م مقابل {ar(dear['_lo'])} ج.م عند أرخص متجر).")
    if a['battery'] != b['battery']:
        big, small = (a, b) if a['battery'] > b['battery'] else (b, a)
        facts.append(f"بطارية {esc(big['name_ar'])} أكبر بـ <b>{ar(big['battery']-small['battery'])} مللي أمبير</b> ({ar(big['battery'])} مقابل {ar(small['battery'])}).")
    if a['ram'] != b['ram'] or a['storage'] != b['storage']:
        facts.append(f"الرام والتخزين: {esc(a['name_ar'])} {a['ram']} جيجا رام / {a['storage']} جيجا، مقابل {b['ram']} جيجا رام / {b['storage']} جيجا.")
    if a['screen'] != b['screen']:
        facts.append(f"الشاشة: {esc(a['screen'])} مقابل {esc(b['screen'])}.")
    if a['network'] != b['network']:
        facts.append(f"الشبكة: {esc(a['name_ar'].replace(' 5G',''))} {a['network']}، و{esc(b['name_ar'].replace(' 5G',''))} {b['network']}.")
    if a.get('opinions') and b.get('opinions'):
        ra, rb = a['opinions'], b['opinions']
        hi_p, hi_r = (a, ra) if ra['rating'] >= rb['rating'] else (b, rb)
        facts.append(f"تقييم المستخدمين: {esc(a['name_ar'])} ★ {ra['rating']} من {ra['count']} تقييم، و{esc(b['name_ar'])} ★ {rb['rating']} من {rb['count']} — الأعلى {esc(hi_p['name_ar'])}.")
    frows = [('أرخص سعر', f"{ar(a['_lo'])} ج.م", f"{ar(b['_lo'])} ج.م"),
             ('الرام', f"{a['ram']} جيجا", f"{b['ram']} جيجا"), ('التخزين', f"{a['storage']} جيجا", f"{b['storage']} جيجا"),
             ('المعالج', a['chip'], b['chip']), ('الشاشة', a['screen'], b['screen']), ('الكاميرا', a['camera'], b['camera']),
             ('البطارية', f"{a['battery']} مللي أمبير", f"{b['battery']} مللي أمبير"), ('الشبكة', a['network'], b['network']),
             ('تقييم المتجر', f"★ {a['opinions']['rating']} ({a['opinions']['count']})" if a.get('opinions') else '—',
              f"★ {b['opinions']['rating']} ({b['opinions']['count']})" if b.get('opinions') else '—')]
    body = f"""<header class="hero"><div class="wrap">
<div class="crumb"><a href="{BASE}/">قارِنلي</a> › <a href="{BASE}/mobile/">موبايلات</a> › مقارنة</div>
<h1>{esc(h1)}</h1><p>فرق السعر {ar(ad)} ج.م · آخر تحديث {ardate(UPD)}</p></div></header>
<main class="wrap">
<div class="card"><h2>الأرقام بسرعة</h2><ul style="margin:0;padding-inline-start:18px">{''.join(f'<li style="margin-bottom:6px">{x}</li>' for x in facts)}</ul></div>
<div class="card"><h2>السعر في كل متجر</h2>
<h3 style="margin-top:0"><a href="{BASE}/mobile/{a['_slug']}.html">{esc(a['name_ar'])}</a></h3>
<table><tbody>{price_rows(a)}</tbody></table>
<h3><a href="{BASE}/mobile/{b['_slug']}.html">{esc(b['name_ar'])}</a></h3>
<table><tbody>{price_rows(b)}</tbody></table>
<p class="note">الأسعار بتتغير؛ اضغط «المصدر» تشوف السعر الحالي.</p></div>
<div class="card"><h2>المواصفات جنب بعض</h2>
<table><thead><tr><th></th><th>{esc(a['name_ar'])}</th><th>{esc(b['name_ar'])}</th></tr></thead>
<tbody>{''.join(f"<tr><th>{k}</th><td>{esc(x)}</td><td>{esc(y)}</td></tr>" for k,x,y in frows)}</tbody></table></div>
<div class="card"><h2>قبل ما تقرر</h2><p>الفرق في السعر مش دايمًا معناه فرق في الاستخدام. شوف اللي بتستخدمه فعلاً (كاميرا، ألعاب، بطارية) وقارنه بالأرقام اللي فوق، واتأكد من الضمان وطريقة الشحن من المتجر.</p>
<div class="links"><a href="{BASE}/mobile/{a['_slug']}.html">سعر {esc(a['name_ar'])}</a><a href="{BASE}/mobile/{b['_slug']}.html">سعر {esc(b['name_ar'])}</a><a href="{BASE}/#phones">قارنهم في الموقع</a></div></div></main>"""
    page(f"compare/{slug}.html", title, desc, canon, None, body)
    add_ld(f"compare/{slug}.html", [{"@context":"https://schema.org","@type":"Article","headline":h1,"inLanguage":"ar",
        "dateModified":UPD,"author":{"@type":"Organization","name":SITE},
        "publisher":{"@type":"Organization","name":SITE}},
        bc([("قارِنلي",BASE+"/"),("موبايلات",BASE+"/mobile/"),(h1,canon)])])
    urls.append(canon)

P = {p['id']: p for p in PHONES}
PAIRS = [('a17','rn14','سامسونج جالاكسي A17 5G ولا شاومي ريدمي نوت 14؟'),
         ('a17','rn15p','سامسونج A17 ولا شاومي ريدمي نوت 15 برو؟'),
         ('a56','rn15p','سامسونج A56 ولا شاومي ريدمي نوت 15 برو؟'),
         ('a36','a26','سامسونج A36 ولا سامسونج A26؟'),
         ('ip15','ip16','آيفون 15 ولا آيفون 16؟')]
for x,y,h in PAIRS:
    if x in P and y in P: cmp_pair(P[x], P[y], h)

def brand_cmp(ba, bb, h1, slug):
    canon = f"{BASE}/compare/{slug}.html"
    A = sorted([p for p in PHONES if p['brand']==ba], key=lambda p:p['_lo'])
    B = sorted([p for p in PHONES if p['brand']==bb], key=lambda p:p['_lo'])
    title = f"{h1} | {SITE}"
    desc = (f"مقارنة {ba} و{bb} في مصر: {len(A)} موديل {ba} من {lat(A[0]['_lo'])} ج.م، و{len(B)} موديل {bb} من {lat(B[0]['_lo'])} ج.م، بأسعار المتاجر وتاريخها.")
    body = f"""<header class="hero"><div class="wrap">
<div class="crumb"><a href="{BASE}/">قارِنلي</a> › <a href="{BASE}/mobile/">موبايلات</a> › مقارنة ماركات</div>
<h1>{esc(h1)}</h1><p>أسعار كل موديلات الاتنين · آخر تحديث {ardate(UPD)}</p></div></header>
<main class="wrap">
<div class="card"><p>عندنا دلوقتي <b>{len(A)} موديل {ba}</b> و<b>{len(B)} موديل {bb}</b>. أرخص {ba} بـ <b>{ar(A[0]['_lo'])} ج.م</b> ({esc(A[0]['name_ar'])})، وأرخص {bb} بـ <b>{ar(B[0]['_lo'])} ج.م</b> ({esc(B[0]['name_ar'])}).</p></div>
<div class="card"><h2>موديلات {ba}</h2><table><tbody>{''.join(rows_phone(p) for p in A)}</tbody></table></div>
<div class="card"><h2>موديلات {bb}</h2><table><tbody>{''.join(rows_phone(p) for p in B)}</tbody></table></div>
<div class="card"><h2>إزاي تختار بينهم</h2><p>قارن موديلين في نفس السعر من الاتنين بدل ما تقارن الماركات نفسها — الفرق الحقيقي بيبقى في الموديل مش في الاسم. عندك في الموقع مقارنة لحد ٧ موبايلات جنب بعض وتصدير PDF.</p>
<div class="links"><a href="{BASE}/mobile/brand/{ba.lower()}.html">كل {ba}</a><a href="{BASE}/mobile/brand/{bb.lower()}.html">كل {bb}</a><a href="{BASE}/#phones">قارن في الموقع</a></div></div></main>"""
    page(f"compare/{slug}.html", title, desc, canon, None, body)
    add_ld(f"compare/{slug}.html", [{"@context":"https://schema.org","@type":"Article","headline":h1,"inLanguage":"ar","dateModified":UPD,
        "author":{"@type":"Organization","name":SITE}}])
    urls.append(canon)

brand_cmp('Xiaomi','Samsung','شاومي ولا سامسونج؟ أسعار موديلات الاتنين في مصر','xiaomi-vs-samsung')
brand_cmp('Oppo','Samsung','سامسونج ولا أوبو؟ أسعار موديلات الاتنين في مصر','oppo-vs-samsung')
brand_cmp('realme','Xiaomi','ريلمي ولا شاومي؟ أسعار موديلات الاتنين في مصر','realme-vs-xiaomi')

# ---------- assets ----------
ANALYTICS_JS = """/* Qarenly analytics loader.
   Fill QARENLY_GA_ID with the GA4 measurement ID (G-XXXXXXX), or replace this file's
   content with the GoatCounter snippet. Empty ID = no tracking, no requests. */
window.QARENLY_GA_ID = "";
(function () {
  var id = window.QARENLY_GA_ID;
  if (!id) return;
  var s = document.createElement('script');
  s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;
  gtag('js', new Date());
  gtag('config', id);
})();
"""
os.makedirs(f"{OUT}/assets", exist_ok=True)
open(f"{OUT}/assets/p.css", 'w', encoding='utf-8').write(CSS)
if not os.path.isfile(f"{OUT}/assets/analytics.js"):
    open(f"{OUT}/assets/analytics.js", 'w', encoding='utf-8').write(ANALYTICS_JS)
else:
    print("assets/analytics.js موجود بالفعل — سيبته زي ما هو")


# ---------- stale page cleanup ----------
MANIFEST = os.path.join(OUT, '.seo-pages.json')
old = []
if os.path.isfile(MANIFEST):
    try: old = json.load(open(MANIFEST, encoding='utf-8'))
    except Exception: old = []
new = sorted(set(GENERATED))
removed = [p for p in old if p not in new]
for p in removed:
    fp = os.path.join(OUT, p)
    if os.path.isfile(fp):
        os.remove(fp); print(f"شلت صفحة قديمة: {p}")
json.dump(new, open(MANIFEST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# sitemap
sm = ['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in [f"{BASE}/"] + sorted(set(urls)):
    pri = '1.0' if u == f"{BASE}/" else ('0.8' if '/mobile/' in u or '/cars/' in u else '0.7')
    sm.append(f"<url><loc>{u}</loc><lastmod>{UPD}</lastmod><changefreq>daily</changefreq><priority>{pri}</priority></url>")
sm.append('</urlset>')
open(f"{OUT}/sitemap.xml",'w',encoding='utf-8').write('\n'.join(sm))
print('TOTAL URLS', len(set(urls))+1)
