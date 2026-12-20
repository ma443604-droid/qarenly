import os
_HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_HERE, 'gen.py')).read())
urls = [f"{BASE}/mobile/{p['_slug']}.html" for p in PHONES]

def rows_phone(p, extra=''):
    return (f"<tr><td><a href='{BASE}/mobile/{p['_slug']}.html'><b>{esc(p['name_ar'])}</b></a>"
            f"<div class='note'>{p['ram']} رام · {p['storage']} جيجا · {p['network']}</div></td>"
            f"<td><b>{ar(p['_lo'])}</b> ج.م<div class='note'>أرخص: {esc(p['_cheap']['store'])}</div></td>"
            f"<td><a class='note' href='{BASE}/mobile/{p['_slug']}.html'>التفاصيل ›</a></td></tr>")

# ---------- price bands ----------
BANDS = [('under-10000','تحت ١٠٠٠٠ جنيه','أفضل موبايل تحت 10000 جنيه في مصر 2026 | '+SITE,lambda x:x<10000,'موبايلات تحت ١٠ آلاف جنيه'),
 ('10000-20000','من ١٠ لـ ٢٠ ألف','أفضل موبايل من 10000 لـ 20000 جنيه في مصر 2026 | '+SITE,lambda x:10000<=x<20000,'موبايلات من ١٠ لـ ٢٠ ألف جنيه'),
 ('20000-30000','من ٢٠ لـ ٣٠ ألف','أفضل موبايل من 20000 لـ 30000 جنيه في مصر 2026 | '+SITE,lambda x:20000<=x<30000,'موبايلات من ٢٠ لـ ٣٠ ألف جنيه'),
 ('30000-50000','من ٣٠ لـ ٥٠ ألف','أفضل موبايل من 30000 لـ 50000 جنيه في مصر 2026 | '+SITE,lambda x:30000<=x<50000,'موبايلات من ٣٠ لـ ٥٠ ألف جنيه'),
 ('over-50000','أكثر من ٥٠ ألف','أفضل موبايل فوق 50000 جنيه في مصر 2026 | '+SITE,lambda x:x>=50000,'موبايلات فوق ٥٠ ألف جنيه')]

def add_ld(path, blocks):
    fp = os.path.join(OUT, path); s = open(fp, encoding='utf-8').read()
    inj = ''.join(f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>\n' for b in blocks)
    open(fp, 'w', encoding='utf-8').write(s.replace('</head>', inj + '</head>'))

def bc(items):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":k+1,"name":n,"item":u} for k,(n,u) in enumerate(items)]}

for slug, short, title, pred, h1 in BANDS:
    items = sorted([p for p in PHONES if pred(p['_lo'])], key=lambda p: p['_lo'])
    canon = f"{BASE}/mobile/{slug}.html"
    desc = (f"{len(items)} موبايل {short} بأسعار المتاجر في مصر: من {items[0]['name_ar']} بـ {lat(items[0]['_lo'])} ج.م"
            f" لـ {items[-1]['name_ar']} بـ {lat(items[-1]['_lo'])} ج.م. سعر كل متجر بتاريخه.") if items else \
           f"موبايلات {short} في مصر بأسعار المتاجر ومصدر كل سعر."
    body = f"""<header class="hero"><div class="wrap">
<div class="crumb"><a href="{BASE}/">قارِنلي</a> › <a href="{BASE}/mobile/">موبايلات</a> › {short}</div>
<h1>{esc(h1)} في مصر</h1><p>{len(items)} موبايل بأسعار المتاجر · آخر تحديث {ardate(UPD)}</p></div></header>
<main class="wrap">
<div class="card"><p>دلوقتي عندنا <b>{len(items)} موبايل</b> {short}، وكل سعر مربوط بمصدره وتاريخه من {STORES_TXT}. الأرخص في الحدود دي <b>{esc(items[0]['name_ar'])}</b> بـ <b>{ar(items[0]['_lo'])} ج.م</b>.</p>
<table><thead><tr><th>الموبايل</th><th>أرخص سعر</th><th></th></tr></thead><tbody>{''.join(rows_phone(p) for p in items)}</tbody></table>
<p class="note">الأسعار بتتغير يوميًا — دوس على اسم الموبايل تشوف كل المتاجر وتاريخ كل سعر.</p></div>
<div class="card"><h2>حدود سعرية تانية</h2><div class="links">{''.join(f"<a href='{BASE}/mobile/{s}.html'>{h}</a>" for s,sh,t,pr,h in BANDS if s!=slug)}<a href="{BASE}/mobile/">كل الموبايلات</a></div></div>
<div class="card"><h2>إزاي تختار في الحدود السعرية دي؟</h2>
<p>في الفئة دي الفرق الحقيقي بيبان في البطارية والرام، وشاشة AMOLED مش موجودة في كل الموديلات. بعض المتاجر بتدي ضمان محلي وبعضها استيراد، فقارن السعر بين متجرين على الأقل وشوف تاريخ السعر قبل ما تشتري.</p>
<a class="btn" href="{BASE}/#phones">قارن الموبايلات جنب بعض</a></div></main>"""
    page(f"mobile/{slug}.html", title, desc, canon, None, body)
    add_ld(f"mobile/{slug}.html", [{"@context":"https://schema.org","@type":"ItemList","name":h1,
        "itemListElement":[{"@type":"ListItem","position":k+1,"name":p['name_ar'],"url":f"{BASE}/mobile/{p['_slug']}.html"} for k,p in enumerate(items)]},
        bc([("قارِنلي",BASE+"/"),("موبايلات",BASE+"/mobile/"),(short,canon)])])
    urls.append(canon)

# ---------- all phones ----------
brands = sorted({p['brand'] for p in PHONES})
groups = ''
for b in brands:
    ps = sorted([p for p in PHONES if p['brand']==b], key=lambda p:p['_lo'])
    groups += f"<h3><a href='{BASE}/mobile/brand/{b.lower()}.html'>{b}</a></h3><table><tbody>{''.join(rows_phone(p) for p in ps)}</tbody></table>"
lo_all = min(p['_lo'] for p in PHONES)
page("mobile/index.html", f"أسعار الموبايلات في مصر 2026 — {len(PHONES)} موبايل بسعر كل متجر | {SITE}",
 f"أسعار {len(PHONES)} موبايل في مصر من {len(brands)} ماركة، من {lat(lo_all)} ج.م، بسعر كل متجر ({STORES_TXT}) وتاريخه. قارن لحد ٧ موبايلات وتصدّر PDF.",
 f"{BASE}/mobile/", None,
 f"""<header class="hero"><div class="wrap"><div class="crumb"><a href="{BASE}/">قارِنلي</a> › موبايلات</div>
<h1>أسعار الموبايلات في مصر</h1><p>{len(PHONES)} موبايل · {len(brands)} ماركة · آخر تحديث {ardate(UPD)}</p></div></header>
<main class="wrap"><div class="card"><p>كل موبايل في القائمة سعره من متجر واحد على الأقل، والسعر مكتوب بتاريخه. أرخص موبايل عندنا دلوقتي بـ <b>{ar(lo_all)} ج.م</b>.</p>
<div class="links">{''.join(f"<a href='{BASE}/mobile/{s}.html'>{h}</a>" for s,sh,t,pr,h in BANDS)}</div></div>
<div class="card"><h2>كل الموبايلات بالماركة</h2>{groups}</div></main>""")
urls.append(f"{BASE}/mobile/")

# ---------- brand pages ----------
for b in brands:
    ps = sorted([p for p in PHONES if p['brand']==b], key=lambda p:p['_lo'])
    slug = b.lower(); canon = f"{BASE}/mobile/brand/{slug}.html"
    page(f"mobile/brand/{slug}.html", f"أسعار موبايلات {b} في مصر 2026 — {len(ps)} موديل | {SITE}",
      f"أسعار {len(ps)} موبايل {b} في مصر من {lat(ps[0]['_lo'])} ج.م، بسعر كل متجر وتاريخه، والمواصفات والتقييمات.",
      canon, None,
      f"""<header class="hero"><div class="wrap"><div class="crumb"><a href="{BASE}/">قارِنلي</a> › <a href="{BASE}/mobile/">موبايلات</a> › {b}</div>
<h1>أسعار موبايلات {b} في مصر</h1><p>{len(ps)} موديل · من {ar(ps[0]['_lo'])} ج.م · آخر تحديث {ardate(UPD)}</p></div></header>
<main class="wrap"><div class="card"><table><thead><tr><th>الموبايل</th><th>أرخص سعر</th><th></th></tr></thead><tbody>{''.join(rows_phone(p) for p in ps)}</tbody></table>
<p class="note">الأسعار من متاجر مصر بتاريخها. اضغط على الموديل تشوف كل المتاجر.</p></div>
<div class="card"><h2>ماركات تانية</h2><div class="links">{''.join(f"<a href='{BASE}/mobile/brand/{x.lower()}.html'>{x}</a>" for x in brands if x!=b)}</div></div></main>""")
    urls.append(canon)

# ---------- cars ----------
CB = [('under-800k','أقل من ٨٠٠ ألف','أرخص عربية جديدة في مصر 2026 — أقل من 800 ألف جنيه | '+SITE,lambda x:x<800000),
 ('800k-1.2m','من ٨٠٠ ألف لـ ١.٢ مليون','عربية جديدة من 800 ألف لـ 1.2 مليون جنيه في مصر 2026 | '+SITE,lambda x:800000<=x<1200000),
 ('1.2m-1.8m','من ١.٢ لـ ١.٨ مليون','عربية جديدة من 1.2 لـ 1.8 مليون جنيه في مصر 2026 | '+SITE,lambda x:1200000<=x<1800000),
 ('over-1.8m','أكثر من ١.٨ مليون','عربية جديدة فوق 1.8 مليون جنيه في مصر 2026 | '+SITE,lambda x:x>=1800000)]
def row_car(c):
    return (f"<tr><td><b>{esc(c['name_ar'])}</b><div class='note'>{esc(c['year'])} · {esc(c['transmission'])} · {esc(c['body'])} · {esc(c['fuel'])}</div></td>"
            f"<td><b>{ar(c['_lo'])}</b> ج.م<div class='note'>سعر الوكيل</div></td></tr>")
lo_c = min(c['_lo'] for c in CARS)
page("cars/index.html", f"أسعار العربيات الجديدة في مصر 2026 — {len(CARS)} موديل من سعر الوكيل | {SITE}",
 f"أسعار {len(CARS)} عربية جديدة في مصر 2026 من سعر الوكيل ومتوسط السوق، من {lat(lo_c)} جنيه. فلتر بالسعر والنوع واعرف الفرق بين سعر الوكيل والسوق.",
 f"{BASE}/cars/", None,
 f"""<header class="hero"><div class="wrap"><div class="crumb"><a href="{BASE}/">قارِنلي</a> › عربيات</div>
<h1>أسعار العربيات الجديدة في مصر</h1><p>{len(CARS)} موديل · سعر الوكيل ومتوسط السوق · آخر تحديث {ardate(UPD)}</p></div></header>
<main class="wrap"><div class="card"><p>أرخص عربية جديدة في القائمة بـ <b>{ar(lo_c)} جنيه</b>. سعر الوكيل هو السعر الرسمي المعلن، ومتوسط السوق بيعكس اللي الناس بتدفعه فعلاً.</p>
<div class="links">{''.join(f"<a href='{BASE}/cars/{s}.html'>{h}</a>" for s,h,t,pr in CB)}</div>
<table style="margin-top:12px"><thead><tr><th>الموديل</th><th>السعر</th></tr></thead><tbody>{''.join(row_car(c) for c in sorted(CARS,key=lambda c:c['_lo']))}</tbody></table>
<p class="note">الأسعار بتتغير مع قرارات الوكلاء والتخفيضات. اتأكد من الوكيل قبل الحجز.</p></div></main>""")
urls.append(f"{BASE}/cars/")
for slug, short, title, pred in CB:
    items = sorted([c for c in CARS if pred(c['_lo'])], key=lambda c:c['_lo'])
    canon = f"{BASE}/cars/{slug}.html"
    page(f"cars/{slug}.html", title,
      f"{len(items)} عربية جديدة {short} جنيه في مصر 2026 بأسعار الوكلاء: من {items[0]['name_ar']} بـ {lat(items[0]['_lo'])} جنيه.",
      canon, None,
      f"""<header class="hero"><div class="wrap"><div class="crumb"><a href="{BASE}/">قارِنلي</a> › <a href="{BASE}/cars/">عربيات</a> › {short}</div>
<h1>{esc(title.split('—')[0].strip().split('|')[0].strip())}</h1><p>{len(items)} موديل · سعر الوكيل · آخر تحديث {ardate(UPD)}</p></div></header>
<main class="wrap"><div class="card"><table><thead><tr><th>الموديل</th><th>السعر</th></tr></thead><tbody>{''.join(row_car(c) for c in items)}</tbody></table>
<p class="note">السعر المعلن من الوكيل؛ متوسط السوق ممكن يزيد في بعض الموديلات.</p></div>
<div class="card"><h2>حدود سعرية تانية</h2><div class="links">{''.join(f"<a href='{BASE}/cars/{s}.html'>{h}</a>" for s,h,t,pr in CB if s!=slug)}<a href="{BASE}/cars/">كل العربيات</a></div></div></main>""")
    urls.append(canon)

