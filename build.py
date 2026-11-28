#!/usr/bin/env python3
"""Usage: python3 build.py https://your-domain.lu   -> writes ./out (upload its contents to hosting)"""
import json, re, sys, shutil, pathlib, copy
from bs4 import BeautifulSoup
D = (sys.argv[1] if len(sys.argv) > 1 else "https://www.example.lu").rstrip("/")
R = pathlib.Path(__file__).parent; OUT = R / "out"
T = json.load(open(R / "i18n_orig.json"))
TPL = (R / "template.html").read_text()
T["fr"] = json.load(open(R / "fr.json"))
LANGS = ("lb", "en", "fr")
EN = T["en"]
O = {
 "lb": {"skip": "Zum Inhalt sprangen", "cta_book": "Rendez-vous reservéieren", "cta_book_salonkee": "Online op Salonkee reservéieren",
  "s_salonkee_note": "Präis op Salonkee", "s4_title": "Hoer + Baart", "float_title": "4.8 ★ op Google", "stat_reviews": "Google Avisen",
  "hl_3_desc": "Eis Clientë schätzen déi waarm Atmosphär a fair Präisser.",
  "about_p1": "Bei MK ART Coiffure et Barbier steet d’Qualitéit un éischter Stell. Mir huelen eis Zäit fir all Client.",
  "about_p2": "Egal ob e klassesche Business-Schnëtt, e präzise Skin Fade oder eng komplett Baartpfleeg: eist Team suergt dofir, datt Dir zefridde vum Salon heemgitt.",
  "meta_hours_val": "Dënschdeg – Samschdeg: 10:00 – 18:45", "cnt_hours_short": "Dënschdeg – Samschdeg: 10:00 – 18:45"},
 "en": {"float_title": "4.8 ★ on Google", "stat_reviews": "Google Reviews",
  "hl_3_desc": "Our clients love the warm atmosphere and fair prices.",
  "about_p1": "At MK ART Coiffure et Barbier, quality comes first. We take the time to look after every client.",
  "about_p2": "Whether you want a classic business cut, a sharp skin fade or full beard care, our team makes sure you leave happy."},
 "fr": {},
}
for l in O:
    for k in ("rev_2_text", "rev_3_text"): O[l][k] = EN[k]
U = {
 "lb": dict(home="MK ART Coiffure et Barbier – Startsäit", menu="Menü opmaachen", close="Menü zoumaachen", nav="Haaptnavigatioun", langs="Sprooch",
   alt="MK ART Coiffure et Barbier – Härecoiffure a Barbier op der Gare, Lëtzebuerg", map="Kaart lueden",
   mapnote="Mat engem Klick gëtt d’Google-Maps-Kaart vu Google gelueden.", place="Gare Lëtzebuerg", og="lb_LU"),
 "fr": dict(home="MK ART Coiffure et Barbier – Accueil", menu="Ouvrir le menu", close="Fermer le menu", nav="Navigation principale", langs="Langue",
   alt="MK ART Coiffure et Barbier – coiffeur et barbier pour hommes à la Gare de Luxembourg", map="Charger la carte",
   mapnote="Un clic charge la carte Google Maps depuis les serveurs de Google.", place="Gare Luxembourg", og="fr_FR"),
 "en": dict(home="MK ART Coiffure et Barbier – Home", menu="Open menu", close="Close menu", nav="Main navigation", langs="Language",
   alt="MK ART Coiffure et Barbier – men’s hairdresser and barber near Gare, Luxembourg", map="Load map",
   mapnote="Clicking loads the Google Maps map from Google.", place="Gare Luxembourg", og="en_US"),
}
IC = ['<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M8.1 8.1 20 20M8.1 15.9 20 4"/>',
      '<path d="M12 3l2 5 5 2-5 2-2 5-2-5-5-2 5-2z"/>',
      '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
      '<path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>']
PATH = {"lb": "/", "en": "/en/", "fr": "/fr/"}
def lhref(cur, l):
    if cur == l: return "index.html"
    return ("" if cur == "lb" else "../") + ("index.html" if l == "lb" else f"{l}/index.html")

def page(lang):
    d = {**T[lang], **O[lang]}; u = U[lang]; pre = "" if lang == "lb" else "../"
    d["seo_desc"] = d["seo_desc"].replace("136+", "136")
    s = BeautifulSoup(TPL, "html.parser"); b = s.body
    ld = json.loads(s.find("script", type="application/ld+json").string)
    # remove invented / unverified content
    for k in ("s5_title", "s6_title"): b.select_one(f'[data-i18n="{k}"]').find_parent("article").decompose()
    for e in b.select(".service-tabs,.service-duration,script"): e.decompose()
    b.select_one('[data-i18n="stat_salonkee"]').parent.decompose()
    for e in b.find_all(string=re.compile(r"^\s*136\+\s*$")): e.replace_with("136")
    b.select(".review-card")[0].decompose()
    for rc in b.select(".review-card"):
        rc.select_one(".avatar").string = "G"; rc.select_one(".review-author strong").string = "Google Review"
        rc.select_one(".review-author span").string = u["place"]
    for h in b.select(".highlight-card h2"): h.name = "h3"
    for i, e in enumerate(b.select(".highlight-icon")):
        e.clear(); e.append(BeautifulSoup(f'<svg viewBox="0 0 24 24" aria-hidden="true">{IC[i]}</svg>', "html.parser"))
    # translate to static HTML
    for el in b.select("[data-i18n]"):
        k = el["data-i18n"]; del el["data-i18n"]
        if k in d:
            el.clear(); el.append(BeautifulSoup(d[k], "html.parser") if k == "hero_subtitle" else d[k])
    if lang != "en":
        for q in b.select("blockquote"): q["lang"] = "en"
    tl = b.select_one(".topbar-left"); tl.clear()
    tl.append(BeautifulSoup(f'<span class="topbar-hours">{d["meta_hours_val"]}</span><span class="topbar-sep">•</span><span class="topbar-address">69a Rue Adolphe Fischer, 1520 Luxembourg</span>', "html.parser"))
    for btn in b.select('[data-lang-btn="en"]'):
        c = copy.copy(btn); c["data-lang-btn"] = "fr"; btn.insert_after(c)
    for btn in b.select("[data-lang-btn]"):
        l = btn["data-lang-btn"]; a = s.new_tag("a", href=lhref(lang, l)); a["class"] = btn.get("class", []); a["hreflang"] = l; a["lang"] = l
        a.string = l.upper()
        if l == lang: a["aria-current"] = "true"
        btn.replace_with(a)
    for sel, k in [(".brand", "home"), ("#menu-toggle", "menu"), ("#drawer-close", "close"), (".desktop-nav", "nav"), (".lang-switch", "langs")]:
        for e in b.select(sel): e["aria-label"] = u[k]
    dr = b.select_one("#mobile-drawer"); dr.attrs.pop("aria-hidden", None)
    img = b.select_one(".salon-img"); img.attrs = {"src": pre + "images/hero-salon.svg", "width": "800", "height": "600", "alt": u["alt"], "fetchpriority": "high", "decoding": "async", "class": ["salon-img"]}
    ifr = b.select_one(".map-wrapper iframe"); src = ifr["src"]; w = ifr.parent; w.clear()
    w.append(BeautifulSoup(f'<div><button type="button" class="btn btn-outline map-load" data-src="{src}" data-title="{u["home"]}">{u["map"]}</button><p class="map-note">{u["mapnote"]}</p></div>', "html.parser"))
    b.select_one("#copy-address-btn")["data-copied"] = d["cnt_copied"]
    for e in b.select(".section-header,.service-card,.review-card,.highlight-card,.about-card,.hours-box,.contact-card,.map-wrapper,.services-cta-banner"): e["class"] = e.get("class", []) + ["reveal"]
    # head
    url = D + PATH[lang]; img_abs = D + "/images/og-image.png"
    ld.update({"@type": "HairSalon", "@id": D + "/#salon", "url": url, "image": img_abs, "inLanguage": lang, "description": d["seo_desc"]})
    ld["address"]["addressLocality"] = "Luxembourg"
    for k in ("aggregateRating", "priceRange", "review"): ld.pop(k, None)
    ld["sameAs"] = ["https://salonkee.lu/salon/mk-art-luxembourg"]
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{D}{PATH[l]}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{D}/">'
    head = f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{d["seo_title"]}</title><meta name="description" content="{d["seo_desc"]}"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">{alts}<meta name="theme-color" content="#14110e">
<meta property="og:type" content="website"><meta property="og:site_name" content="MK ART Coiffure et Barbier"><meta property="og:title" content="{d["seo_title"]}"><meta property="og:description" content="{d["seo_desc"]}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img_abs}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="{u["og"]}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{img_abs}">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{pre}style.css">
<script>document.documentElement.classList.add("js")</script><script src="{pre}script.js" defer></script><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head>'''
    return head + str(b).replace("<body", "<body", 1) + "</html>"

if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(R / "assets", OUT)
css = (R / "base.css").read_text()
css = re.sub(r"(?m)^(\s*--font-serif):[^;]+;", r'\1: Georgia,"Iowan Old Style","Palatino Linotype",serif;', css)
css = re.sub(r"(?m)^(\s*--font-sans):[^;]+;", r'\1: system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;', css)
css = re.sub(r"\n\.(?:status-pill|status-dot|tab-btn|service-tabs|service-card\.is-hidden)[^{]*\{[^}]*\}", "", css).replace(".highlight-card h2", ".highlight-card h3")
(OUT / "style.css").write_text(css + (R / "extra.css").read_text())
(OUT / "index.html").write_text(page("lb")); 
for l in ("en", "fr"): (OUT / l).mkdir(); (OUT / l / "index.html").write_text(page(l))
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {D}/sitemap.xml\n")
urls = "".join(f'<url><loc>{D}{PATH[l]}</loc>' + "".join(f'<xhtml:link rel="alternate" hreflang="{m}" href="{D}{PATH[m]}"/>' for m in LANGS) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{D}/"/></url>' for l in LANGS)
(OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}</urlset>')
print("built ->", OUT, "domain:", D)
