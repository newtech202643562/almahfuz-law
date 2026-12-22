# -*- coding: utf-8 -*-
"""Static site generator for the Al Mahfuz demo build."""
import os, html, shutil, json
import content as C

BASE = os.environ.get("BASE_URL", "https://almahfuz-law.vercel.app").rstrip("/")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")

e = lambda s: html.escape(s, quote=True)
# ------------------------------------------------------------------- icons
# One line set: 24x24, stroke 1.4, no fill. Inline SVG, no external library.
ICONS = {
    "scale": '<path d="M12 4v16M7.5 20h9M12 5.5 5 9M12 5.5 19 9M5 9l-2 5h4zM19 9l-2 5h4z"/>',
    "shield": '<path d="M12 3.2 19 6v5.6c0 4.6-3 7.8-7 9.4-4-1.6-7-4.8-7-9.4V6z"/><path d="M9 12l2.2 2.2L15.4 10"/>',
    "building": '<path d="M4 21V6.4L12 3l8 3.4V21"/><path d="M9 21v-5h6v5M8 9h1M15 9h1M8 12.5h1M15 12.5h1M2.5 21h19"/>',
    "bank": '<path d="M3 9.6 12 4l9 5.6"/><path d="M5.5 10v9M9.5 10v9M14.5 10v9M18.5 10v9M3 21h18"/>',
    "idcard": '<path d="M3 6.5h18v11H3z"/><path d="M8.6 17v-2.1a2.4 2.4 0 0 1 4.8 0V17"/><path d="M11 12.6a1.8 1.8 0 1 0 0-3.6 1.8 1.8 0 0 0 0 3.6"/><path d="M16 10h3M16 13h3"/>',
    "gov": '<path d="M12 3 4 7v2h16V7z"/><path d="M6.5 9.5V18M10.5 9.5V18M13.5 9.5V18M17.5 9.5V18M3 21h18"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "medical": '<path d="M8 3h8a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2"/><path d="M12 8v8M8 12h8"/>',
    "receipt": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    "globe": '<path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18"/><path d="M3.5 9h17M3.5 15h17"/><path d="M12 3c2.6 3 2.6 15 0 18M12 3c-2.6 3-2.6 15 0 18"/>',
    "gavel": '<path d="M14 3.2l6.8 6.8-3 3-6.8-6.8z"/><path d="M10.6 6.6 3.2 14l3 3 7.4-7.4"/><path d="M4 21h10"/>',
    "door": '<path d="M9.5 4H18a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H9.5"/><path d="M13 12H3.5M6.5 8.5 3 12l3.5 3.5"/>',
    "truck": '<path d="M3 7h10v9H3z"/><path d="M13 10h4l4 3.6V16h-8"/><path d="M7 19.6a1.7 1.7 0 1 0 0-3.4 1.7 1.7 0 0 0 0 3.4M17.5 19.6a1.7 1.7 0 1 0 0-3.4 1.7 1.7 0 0 0 0 3.4"/>',
    "layers": '<path d="M12 3 3 8l9 5 9-5z"/><path d="M3 13l9 5 9-5"/>',
    "users": '<path d="M8.2 11.2a3 3 0 1 0 0-6 3 3 0 0 0 0 6"/><path d="M2.5 20c0-3.3 2.6-5.5 5.7-5.5s5.7 2.2 5.7 5.5"/><path d="M16 11.2a3 3 0 1 0 0-6"/><path d="M17.6 14.8c2.4.6 4 2.5 4 5.2"/>',
    "pin": '<path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11"/><path d="M12 12.3a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5"/>',
    "phone": '<path d="M21.5 16.8v2.7a1.9 1.9 0 0 1-2.1 1.9 18.6 18.6 0 0 1-8.1-2.9 18.3 18.3 0 0 1-5.6-5.6A18.6 18.6 0 0 1 2.8 4.7 1.9 1.9 0 0 1 4.7 2.6h2.7a1.9 1.9 0 0 1 1.9 1.6c.1.9.4 1.8.7 2.6a1.9 1.9 0 0 1-.4 2L8.4 10a15 15 0 0 0 5.6 5.6l1.2-1.2a1.9 1.9 0 0 1 2-.4c.8.3 1.7.6 2.6.7a1.9 1.9 0 0 1 1.7 2.1z"/>',
    "mail": '<path d="M3 6h18v12H3z"/><path d="M3.4 6.6 12 12.8l8.6-6.2"/>',
    "message": '<path d="M4 5h16v11H9.5L4 20z"/><path d="M8 9.5h8M8 12.5h5"/>',
    "search": '<path d="M11 4.2a7 7 0 1 0 0 14 7 7 0 0 0 0-14"/><path d="M16.2 16.2 20.5 20.5"/>',
    "plan": '<path d="M5 4h9l5 5v11H5z"/><path d="M14 4v5h5M9 13h6M9 16.5h4"/>',
    "check": '<path d="M4 12.5l5 5L20 6.5"/>',
}


def icon(name, cls="ic"):
    size = 18 if "ic-sm" in cls else 24
    return (
        '<svg class="%s" width="%d" height="%d" viewBox="0 0 24 24" '
        'focusable="false" aria-hidden="true">%s</svg>' % (cls, size, size, ICONS[name])
    )


ORDER = [k for k, *_ in C.NAV]

# runs before the stylesheet paints: no flash when the saved theme is dark
THEME_BOOT = (
    '<script>(function(){var t;try{t=localStorage.getItem("alm-theme")}catch(e){}'
    'if(t!=="dark"&&t!=="light"){t=(window.matchMedia&&window.matchMedia'
    '("(prefers-color-scheme: dark)").matches)?"dark":"light";}'
    'document.documentElement.setAttribute("data-theme",t);})();</script>'
)


def other_lang(lang):
    return "en" if lang == "ar" else "ar"


def url_for(lang, key):
    return C.URLS[lang][key]


# ------------------------------------------------------------------ pieces
def demo_bar(lang):
    u = C.UI[lang]
    return f"""<div class="demo-bar" role="note">
  <img class="demo-mark" src="/assets/img/icon-192.png" alt="" width="22" height="22" aria-hidden="true">
  <span class="demo-tag">{e(u['demo_badge'])}</span>
  <span class="demo-text">{e(u['demo_text'])}</span>
  <a class="demo-link" href="{C.SITE['origin']}" target="_blank" rel="noopener">{e(u['demo_link'])} <span dir="ltr">({C.SITE['domain']})</span></a>
</div>"""


def header(lang, active):
    u = C.UI[lang]
    items = []
    for key, _, ar, en in C.NAV:
        label = ar if lang == "ar" else en
        cur = ' aria-current="page"' if key == active else ""
        items.append(f'<li><a href="{url_for(lang, key)}"{cur}>{e(label)}</a></li>')
    nav = "\n        ".join(items)
    tel = C.CONTACT["tel"][C.CONTACT["mobiles"][0]]
    return f"""<header class="site-header" id="top">
  <div class="container header-inner">
    <a class="brand" href="{url_for(lang, 'home')}" aria-label="{e(C.SITE['full_ar'] if lang == 'ar' else C.SITE['full_en'])}">
      <img src="/assets/img/logo-horizontal.png" alt="{e(C.SITE['full_ar'] if lang == 'ar' else C.SITE['full_en'])}" width="213" height="66" decoding="async">
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="primary-nav" aria-label="{e(u['menu'])}">
      <span></span><span></span><span></span>
    </button>
    <nav class="primary-nav" id="primary-nav" aria-label="{e(u['menu'])}">
      <ul>
        {nav}
      </ul>
    </nav>
    <div class="header-actions">
      <button class="theme-toggle" type="button" data-theme-toggle aria-pressed="false" aria-label="{e(u['theme_toggle'])}" title="{e(u['theme_toggle'])}">
        <svg class="ic-moon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M20.4 14.6A8.6 8.6 0 0 1 9.4 3.6a8.6 8.6 0 1 0 11 11z"/></svg>
        <svg class="ic-sun" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4.1"/><path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.4 5.4l1.6 1.6M17 17l1.6 1.6M18.6 5.4L17 7M7 17l-1.6 1.6"/></svg>
      </button>
      <a class="lang-switch" href="{url_for(other_lang(lang), active)}" hreflang="{u['lang_attr']}" lang="{u['lang_attr']}">{e(u['lang_switch'])}</a>
      <a class="btn btn-gold btn-sm header-call" href="tel:{tel}">{e(u['call'])}</a>
    </div>
  </div>
</header>"""


def footer(lang):
    u = C.UI[lang]
    x = C.EXTRA[lang]
    links = "".join(
        f'<li><a href="{url_for(lang, k)}">{e((ar if lang == "ar" else en))}</a></li>'
        for k, _, ar, en in C.NAV
    )
    svc = "".join(
        f'<li><a href="{url_for(lang, "services")}#{s["id"]}">{e(s[lang])}</a></li>'
        for s in C.ADVISORY[:6]
    )
    tel1 = C.CONTACT["tel"][C.CONTACT["mobiles"][0]]
    tel2 = C.CONTACT["tel"][C.CONTACT["landlines"][0]]
    em = C.CONTACT["emails"][0]
    addr = C.CONTACT["addr_ar"] if lang == "ar" else C.CONTACT["addr_en"]
    year = 2026
    return f"""<footer class="site-footer">
  <div class="container footer-top">
    <div class="footer-brand">
      <img src="/assets/img/logo-horizontal.png" alt="{e(C.SITE['full_ar'] if lang == 'ar' else C.SITE['full_en'])}" width="196" height="61" loading="lazy" decoding="async">
      <p class="footer-blurb">{e(u['footer_about'])}</p>
    </div>
    <div class="footer-contact">
      <a class="footer-btn footer-btn-gold" href="tel:{tel1}">
        {icon("phone", "ic ic-sm")}
        <span class="footer-btn-text">
          <span class="footer-btn-label">{e(u['sticky_call'])}</span>
          <span class="footer-btn-val" dir="ltr">{e(C.CONTACT['mobiles'][0])}</span>
        </span>
      </a>
      <a class="footer-btn" href="https://wa.me/{C.CONTACT['whatsapp']}" target="_blank" rel="noopener">
        {icon("message", "ic ic-sm")}
        <span class="footer-btn-text">
          <span class="footer-btn-label">{e(u['sticky_wa'])}</span>
          <span class="footer-btn-val" dir="ltr">{e(C.CONTACT['mobiles'][0])}</span>
        </span>
      </a>
      <a class="footer-btn" href="mailto:{em}">
        {icon("mail", "ic ic-sm")}
        <span class="footer-btn-text">
          <span class="footer-btn-label">{e(x['email_h'])}</span>
          <span class="footer-btn-val" dir="ltr">{e(em)}</span>
        </span>
      </a>
      <a class="footer-btn" href="tel:{tel2}">
        {icon("phone", "ic ic-sm")}
        <span class="footer-btn-text">
          <span class="footer-btn-label">{e(x['office_h'])}</span>
          <span class="footer-btn-val" dir="ltr">{e(C.CONTACT['landlines'][0])}</span>
        </span>
      </a>
    </div>
  </div>
  <div class="container footer-cols">
    <details class="footer-acc">
      <summary>{e(u['footer_links'])}</summary>
      <ul class="footer-list">{links}</ul>
    </details>
    <details class="footer-acc">
      <summary>{e(u['footer_services'])}</summary>
      <ul class="footer-list">{svc}</ul>
    </details>
    <div class="footer-place">
      <h3>{e(x['addr_h'])}</h3>
      <p class="footer-addr">{icon("pin", "ic ic-sm")}<span>{e(addr)}</span></p>
      <p class="footer-note">{e(x['footer_place_note'])}</p>
    </div>
  </div>
  <div class="container footer-bottom">
    <p>&copy; {year} {e(C.SITE['full_ar'] if lang == 'ar' else C.SITE['full_en'])}</p>
    <p>{e(u['footer_rights'])}</p>
    <p class="footer-demo">{e(u['footer_demo_note'])} <a href="{C.SITE['origin']}" target="_blank" rel="noopener" dir="ltr">{C.SITE['domain']}</a></p>
  </div>
</footer>
<div class="call-bar" aria-hidden="false">
  <a class="call-bar-btn call-bar-tel" href="tel:{tel1}">
    {icon("phone", "ic ic-sm")}
    {e(u['sticky_call'])}
  </a>
  <a class="call-bar-btn call-bar-wa" href="https://wa.me/{C.CONTACT['whatsapp']}" target="_blank" rel="noopener">
    {icon("message", "ic ic-sm")}
    {e(u['sticky_wa'])}
  </a>
</div>"""


def head(lang, key, page):
    u = C.UI[lang]
    p = C.PAGES[key][lang]
    ar_url = BASE + C.URLS["ar"][key]
    en_url = BASE + C.URLS["en"][key]
    loc = "ar_SA" if lang == "ar" else "en_US"
    ld = legal_service_json(lang)
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])}</title>
<meta name="description" content="{e(p['desc'])}">
<meta name="theme-color" content="#0F1925">
<!-- demo build only: remove this line when the design goes live on the real domain -->
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{BASE}{C.URLS[lang][key]}">
<link rel="alternate" hreflang="ar" href="{ar_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{ar_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(C.SITE['full_ar'] if lang == 'ar' else C.SITE['full_en'])}">
<meta property="og:title" content="{e(p['title'])}">
<meta property="og:description" content="{e(p['desc'])}">
<meta property="og:url" content="{BASE}{C.URLS[lang][key]}">
<meta property="og:image" content="{BASE}/assets/img/og-1200x630.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{loc}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(p['title'])}">
<meta name="twitter:description" content="{e(p['desc'])}">
<meta name="twitter:image" content="{BASE}/assets/img/og-1200x630.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/assets/img/icon-512.png" sizes="any">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{e(C.SITE['name_ar'] if lang == 'ar' else C.SITE['name_en'])}">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="preload" href="/assets/fonts/tajawal-{'400' if True else ''}-ar.woff2" as="font" type="font/woff2" crossorigin>
{THEME_BOOT}
<link rel="stylesheet" href="/assets/css/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>"""


def legal_service_json(lang):
    c = C.CONTACT
    return {
        "@context": "https://schema.org",
        "@type": "LegalService",
        "@id": BASE + "/#organization",
        "name": C.SITE["full_ar"] if lang == "ar" else C.SITE["full_en"],
        "alternateName": C.SITE["full_en"] if lang == "ar" else C.SITE["full_ar"],
        "description": C.PAGES["about"][lang]["body"][0][:300],
        "url": BASE + C.URLS[lang]["home"],
        "logo": BASE + "/assets/img/icon-512.png",
        "image": BASE + "/assets/img/og.jpg",
        "telephone": [c["tel"][n] for n in c["mobiles"] + c["landlines"]],
        "email": c["emails"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "3246 Prince Mohammed Bin Abdulaziz Branch Road",
            "addressLocality": "Jeddah",
            "addressRegion": "Makkah Province",
            "postalCode": "3246",
            "addressCountry": "SA",
        },
        "areaServed": {"@type": "Country", "name": "Saudi Arabia"},
        "address_locality_note": "Al-Faisaliah District",
        "knowsLanguage": ["ar", "en"],
        "openingHoursSpecification": [],
        "sameAs": [C.SITE["origin"]],
    }


def assistant(lang):
    u = C.UI[lang]
    c = C.CONTACT
    return f"""<div class="assistant" id="assistant" data-phone="{c['tel'][c['mobiles'][0]]}" data-phone-display="{c['mobiles'][0]}" data-phone2="{c['tel'][c['landlines'][0]]}" data-phone2-display="{c['landlines'][0]}" data-wa="{c['whatsapp']}" data-email="{c['emails'][0]}">
  <button class="assistant-fab" id="assistant-fab" type="button" aria-expanded="false" aria-controls="assistant-panel" aria-label="{e(u['assistant_label'])}">
    {icon("scale")}
    <span class="fab-label">{e(u['assistant_label'])}</span>
  </button>
  <section class="assistant-panel" id="assistant-panel" hidden aria-label="{e(u['assistant_title'])}">
    <header class="assistant-head">
      <div class="assistant-title">
        <span class="assistant-mark">{icon("scale", "ic ic-sm")}</span>
        <div>
          <h2>{e(u['assistant_title'])}</h2>
          <p>{e(u['assistant_sub'])}</p>
        </div>
      </div>
      <button class="assistant-close" id="assistant-close" type="button" aria-label="{e(u['assistant_close'])}">&times;</button>
    </header>
    <div class="assistant-log" id="assistant-log" aria-live="polite"></div>
    <div class="assistant-options" id="assistant-options"></div>
  </section>
</div>"""


def tabbar(lang, active):
    u = C.UI[lang]
    items = [
        ("home", "home", '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/>', C.NAV[0][2], C.NAV[0][3]),
        ("services", "services", '<path d="M4 7h16M4 12h16M4 17h10"/>', C.NAV[2][2], C.NAV[2][3]),
        ("encyclopedia", "encyclopedia", '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v18H6.5A2.5 2.5 0 0 1 4 18.5z"/><path d="M8 3v18"/>', C.NAV[4][2], C.NAV[4][3]),
        ("contact", "contact", '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>', C.NAV[5][2], C.NAV[5][3]),
    ]
    out = []
    for key, icon, svg, ar, en in items:
        label = ar if lang == "ar" else en
        cur = ' aria-current="page"' if key == active else ""
        out.append(
            f'<a class="tab" href="{url_for(lang, key)}"{cur}><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{svg}</svg><span>{e(label)}</span></a>'
        )
    out.append(
        f'<button class="tab" type="button" id="tab-assistant"><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS["scale"]}</svg><span>{e(u["assistant_label"])}</span></button>'
    )
    chip_label = "ثبّت الموقع على شاشتك" if lang == "ar" else "Add this site to your screen"
    install = "تثبيت" if lang == "ar" else "Install"
    dismiss = "لاحقًا" if lang == "ar" else "Later"
    return (
        '<nav class="tabbar" aria-label="' + e(u["menu"]) + '">' + "".join(out) + "</nav>"
        + f'<div class="install-chip" id="install-chip"><span>{chip_label}</span>'
        + f'<button type="button">{install}</button><button type="button" class="dismiss">{dismiss}</button></div>'
    )


def offline_page(lang):
    ar = lang == "ar"
    title = "لا يوجد اتصال" if ar else "You are offline"
    body_txt = (
        "الصفحة غير متاحة بدون اتصال. الصفحات التي زرتها قبل كده متاحة من الذاكرة المؤقتة."
        if ar
        else "This page is not available offline. Pages you visited before are available from the cache."
    )
    home = "العودة للرئيسية" if ar else "Back to home"
    html = f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if ar else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | {C.SITE['full_ar'] if ar else C.SITE['full_en']}</title>
<meta name="robots" content="noindex">
{THEME_BOOT}
<link rel="stylesheet" href="/assets/css/style.css">
</head>
<body class="page-offline">
<main class="container offline-wrap">
  <div>
    <img src="/assets/img/logo-horizontal.png" alt="{e(C.SITE['full_ar'] if ar else C.SITE['full_en'])}" width="213" height="66" style="margin:0 auto 28px">
    <h1>{title}</h1>
    <p>{body_txt}</p>
    <p><a class="btn btn-gold" href="{url_for(lang, 'home')}">{home}</a></p>
  </div>
</main>
</body>
</html>
"""
    return html


def shell(lang, key, body):
    return f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}" class="theme-red">
<head>
{head(lang, key, C.PAGES[key][lang])}
</head>
<body class="page-{key}">
<a class="skip-link" href="#main">{e(C.UI[lang]['skip'])}</a>
{demo_bar(lang)}
{header(lang, key)}
<main id="main">
{body}
</main>
{footer(lang)}
{assistant(lang)}
{tabbar(lang, key)}
<script src="/assets/js/main.js" defer></script>
<script src="/assets/js/assistant.js" defer></script>
</body>
</html>
"""


def page_hero(lang, key, with_image=""):
    p = C.PAGES[key][lang]
    img = ""
    if with_image:
        img = f"""<img class="hero-bg" src="/assets/img/{with_image}.webp" alt="" width="1600" height="1000" fetchpriority="high" decoding="async">"""
    return f"""<section class="hero {'hero-inner-page' if not with_image else 'hero-home'}">
  {img}
  <div class="container hero-content">
    <p class="eyebrow">{e(p['eyebrow'])}</p>
    <h1>{e(p['h1'])}</h1>
    <p class="lead">{e(p['lead'])}</p>
  </div>
</section>"""


def cta_band(lang):
    p = C.PAGES["home"][lang]
    u = C.UI[lang]
    tel = C.CONTACT["tel"][C.CONTACT["mobiles"][0]]
    return f"""<section class="cta-band">
  <div class="container cta-inner">
    <div>
      <h2>{e(p['cta_h2'])}</h2>
      <p>{e(p['cta_p'])}</p>
    </div>
    <div class="cta-actions">
      <a class="btn btn-gold" href="tel:{tel}">{e(p['cta_call'])}</a>
      <a class="btn btn-ghost" href="https://wa.me/{C.CONTACT['whatsapp']}" target="_blank" rel="noopener">{e(p['cta_wa'])}</a>
    </div>
  </div>
</section>"""


# ------------------------------------------------------------------ pages
def doctor_section(lang):
    d = C.DOCTOR[lang]
    photo = C.DOCTOR["photo"]
    media = (f'<img src="{photo}" alt="{e(d["name"])}" width="700" height="875" '
             f'loading="lazy" decoding="async">')
    return f"""<section class="section doctor" aria-labelledby="doctor-h">
  <div class="container doctor-grid">
    <div class="doctor-text">
      <p class="eyebrow">{e(d['eyebrow'])}</p>
      <h2 id="doctor-h">{e(d['name'])}</h2>
      <p class="doctor-role">{e(d['role'])}</p>
      <p class="doctor-short">{e(d['short'])}</p>
      <a class="text-link" href="{url_for(lang, 'founder')}">{e(d['more'])} <span aria-hidden="true">{'←' if lang == 'ar' else '→'}</span></a>
    </div>
    <figure class="doctor-photo">{media}</figure>
  </div>
</section>"""


def build_founder(lang):
    d = C.DOCTOR[lang]
    photo = C.DOCTOR["photo"]
    edu = "".join(
        f'<li><span class="cv-year">{e(y)}</span><span class="cv-degree">{e(deg)}</span>'
        f'<span class="cv-place">{e(place)}</span></li>'
        for y, deg, place in d["education"]
    )
    roles = "".join(
        f'<li>{icon("check", "ic ic-sm")}<span>{e(x)}</span></li>' for x in d["exp_roles"]
    )
    quals = "".join(
        f'<li>{icon("check", "ic ic-sm")}<span>{e(x)}</span></li>' for x in d["exp_skills"]
    )
    body = f"""{page_hero(lang, 'founder')}
<section class="section">
  <div class="container founder-grid">
    <div class="founder-cv">
      <h2>{e(d['name'])}</h2>
      <p class="doctor-role">{e(d['role'])}</p>
      <h3 class="cv-h">{e(d['edu_h'])}</h3>
      <ol class="cv-timeline">{edu}</ol>
      <h3 class="cv-h">{e(d['exp_full_h'])}</h3>
      <ul class="cv-list">{roles}</ul>
      <h3 class="cv-h">{e(d['qual_h'])}</h3>
      <ul class="cv-list">{quals}</ul>
      <blockquote class="doctor-quote"><p>{e(d['quote'])}</p><cite>{e(d['quote_by'])}</cite></blockquote>
    </div>
    <figure class="doctor-photo founder-photo"><img src="{photo}" alt="{e(d['name'])}" width="700" height="875" loading="eager" decoding="async"></figure>
  </div>
</section>
{cta_band(lang)}"""
    return shell(lang, "founder", body)


def partners_strip(lang):
    u = C.UI[lang]
    idx = 0 if lang == "ar" else 1
    logos = "".join(
        f'<img src="/assets/img/clients/{row[0]}" alt="{e(row[idx + 1])}" '
        f'width="{row[3]}" height="{row[4]}" loading="lazy" decoding="async">'
        for row in C.PARTNERS
    )
    return f"""<section class="partners" aria-label="{e(u['partners_label'])}">
  <div class="container partners-inner">
    <p class="partners-label">{e(u['partners_label'])}</p>
    <div class="partners-viewport">
      <div class="partners-track">{logos}{logos}</div>
    </div>
  </div>
</section>"""


def build_home(lang):
    p = C.PAGES["home"][lang]
    lit = C.LITIGATION[lang]
    lit_cards = "".join(
        f"""<article class="card lit-card">
          <h3>{e(x['title'])}</h3>
          <p>{e(x['body'])}</p>
        </article>""" for x in lit
    )
    adv_cards = "".join(
        f"""<a class="card svc-card" href="{url_for(lang, 'services')}#{s['id']}">
          <span class="svc-ic">{icon(C.EXTRA[lang]['svc_icons'].get(s['id'], 'doc'))}</span>
          <h3>{e(s[lang])}</h3>
          <span class="svc-more">{'التفاصيل' if lang == 'ar' else 'Details'} <span aria-hidden="true">{'←' if lang == 'ar' else '→'}</span></span>
        </a>""" for i, s in enumerate(C.ADVISORY[:6], 1)
    )
    client_names = "".join(
        f'<li>{e(c[0] if lang == "ar" else c[1])}</li>' for c in C.CLIENTS[:8]
    )
    x = C.EXTRA[lang]
    steps_html = "".join(
        '<article class="step">' + icon(ic) + '<h3>' + e(t) + '</h3><p>' + e(d) + '</p></article>'
        for t, d, ic in x['steps']
    )
    body = f"""{page_hero(lang, 'home', 'hero-scale')}
{doctor_section(lang)}
<section class="section">
  <div class="container split">
    <div class="split-text">
      <p class="eyebrow">{e(p['intro_eyebrow'])}</p>
      <h2>{e(p['intro_h2'])}</h2>
      <p>{e(p['intro_p'])}</p>
      <a class="text-link" href="{url_for(lang, 'about')}">{e(p['intro_link'])} <span aria-hidden="true">{'←' if lang == 'ar' else '→'}</span></a>
    </div>
    <div class="split-media">
      <img src="/assets/img/about.webp" alt="" width="900" height="1120" loading="lazy" decoding="async">
    </div>
  </div>
</section>
<section class="section section-muted" id="services">
  <div class="container">
    <div class="section-head">
      <p class="eyebrow">{e(p['svc_eyebrow'])}</p>
      <h2>{e(p['svc_h2'])}</h2>
      <p class="section-lead">{e(p['svc_lead'])}</p>
    </div>
    <h3 class="group-title">{e(p['lit_h3'])}</h3>
    <div class="grid grid-2">{lit_cards}</div>
    <h3 class="group-title">{e(p['adv_h3'])}</h3>
    <p class="section-lead">{e(p['adv_lead'])}</p>
    <div class="grid grid-3 svc-grid">{adv_cards}</div>
    <p class="center"><a class="btn btn-outline" href="{url_for(lang, 'services')}">{e(p['svc_link'])}</a></p>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="section-head">
      <p class="eyebrow">{e(p['why_eyebrow'])}</p>
      <h2>{e(p['why_h2'])}</h2>
    </div>
    <div class="grid grid-2 pillars">
      {"".join(f'<article class="pillar"><h3>{e(t)}</h3><p>{e(d)}</p></article>' for t, d in C.PAGES['about'][lang]['pillars'])}
    </div>
  </div>
</section>
<section class="section section-muted">
  <div class="container">
    <div class="section-head">
      <p class="eyebrow">{e(x['steps_eyebrow'])}</p>
      <h2>{e(x['steps_h2'])}</h2>
      <p class="section-lead">{e(x['steps_lead'])}</p>
    </div>
    <div class="steps">{steps_html}</div>
  </div>
</section>
<section class="section quote-block">
  <div class="container quote-inner">
    <span class="quote-rule" aria-hidden="true"></span>
    <div>
      <p class="eyebrow">{e(x['quote_eyebrow'])}</p>
      <p class="quote-text">{e(x['quote_text'])}</p>
      <p class="quote-by">{e(x['quote_by'])}</p>
    </div>
  </div>
</section>
<section class="section section-navy clients-strip">
  <div class="container">
    <div class="section-head">
      <p class="eyebrow">{e(p['clients_eyebrow'])}</p>
      <h2>{e(p['clients_h2'])}</h2>
      <p class="section-lead">{e(p['clients_p'])}</p>
    </div>
    <ul class="client-list">{client_names}</ul>
    <p class="center"><a class="text-link light" href="{url_for(lang, 'clients')}">{e(p['clients_link'])} <span aria-hidden="true">{'←' if lang == 'ar' else '→'}</span></a></p>
  </div>
</section>
{partners_strip(lang)}
{cta_band(lang)}"""
    return shell(lang, "home", body)


def build_about(lang):
    p = C.PAGES["about"][lang]
    paras = "".join(f"<p>{e(x)}</p>" for x in p["body"])
    pillars = "".join(
        f"""<article class="pillar">
          <h3>{e(t)}</h3>
          <p>{e(d)}</p>
        </article>""" for t, d in p["pillars"]
    )
    scope = "".join(f'<li>{e(x)}</li>' for x in p["scope_items"])
    body = f"""{page_hero(lang, 'about')}
<section class="section">
  <div class="container split split-reverse">
    <div class="split-text prose">
      {paras}
    </div>
    <div class="split-media">
      <img src="/assets/img/services.webp" alt="" width="1000" height="660" loading="lazy" decoding="async">
    </div>
  </div>
</section>
<section class="section section-muted">
  <div class="container">
    <div class="section-head">
      <p class="eyebrow">{e(p['pillars_eyebrow'])}</p>
      <h2>{e(p['pillars_h2'])}</h2>
    </div>
    <div class="grid grid-2 pillars">{pillars}</div>
  </div>
</section>
<section class="section">
  <div class="container split">
    <div class="split-text">
      <p class="eyebrow">{e(p['scope_eyebrow'])}</p>
      <h2>{e(p['scope_h2'])}</h2>
      <ul class="tag-list">{scope}</ul>
      <p class="muted-note">{e(p['scope_p'])}</p>
    </div>
    <div class="split-media">
      <img src="/assets/img/band.webp" alt="" width="700" height="1100" loading="lazy" decoding="async">
    </div>
  </div>
</section>
{cta_band(lang)}"""
    return shell(lang, "about", body)


def build_services(lang):
    p = C.PAGES["services"][lang]
    lit_cards = "".join(
        f"""<article class="card lit-card" id="{x['id']}">
          <span class="svc-ic">{icon('scale' if x['id'] == 'against' else 'shield')}</span>
          <h3>{e(x['title'])}</h3>
          <p>{e(x['body'])}</p>
        </article>""" for x in C.LITIGATION[lang]
    )
    toc = "".join(
        f'<li><a href="#{s["id"]}">{e(s[lang])}</a></li>' for s in C.ADVISORY
    )
    cards = []
    for i, s in enumerate(C.ADVISORY, 1):
        lead = s.get(f"{lang}_lead") or ""
        items = s.get(f"{lang}_items") or []
        lis = "".join(f"<li>{e(x)}</li>" for x in items)
        lead_html = f'<p class="svc-lead">{e(lead)}</p>' if lead else ""
        list_html = f'<ul class="bullet-list">{lis}</ul>' if items else ""
        cards.append(f"""<article class="card adv-card" id="{s['id']}">
          <span class="svc-ic">{icon(C.EXTRA[lang]['svc_icons'].get(s['id'], 'doc'))}</span>
          <header class="adv-head">
            <h3>{e(s[lang])}</h3>
          </header>
          {lead_html}
          {list_html}
        </article>""")
    body = f"""{page_hero(lang, 'services')}
<section class="section">
  <div class="container">
    <div class="toc">
      <p class="eyebrow">{e(p['toc'])}</p>
      <ul class="tag-list toc-list">{toc}</ul>
    </div>
    <h2 class="group-title">{e(p['lit_h2'])}</h2>
    <p class="section-lead">{e(p['lit_lead'])}</p>
    <div class="grid grid-2">{lit_cards}</div>
  </div>
</section>
<section class="section section-muted">
  <div class="container">
    <h2 class="group-title">{e(p['adv_h2'])}</h2>
    <p class="section-lead">{e(p['adv_lead'])}</p>
    <div class="grid grid-2 adv-grid">
      {"".join(cards)}
    </div>
  </div>
</section>
{cta_band(lang)}"""
    return shell(lang, "services", body)


def build_clients(lang):
    p = C.PAGES["clients"][lang]
    items = "".join(
        f'<li><span class="client-mark" aria-hidden="true"></span>{e(c[0] if lang == "ar" else c[1])}</li>'
        for c in C.CLIENTS
    )
    body = f"""{page_hero(lang, 'clients')}
<section class="section">
  <div class="container">
    <ul class="client-grid">{items}</ul>
    <p class="muted-note center">{e(p['note'])}</p>
  </div>
</section>
{cta_band(lang)}"""
    return shell(lang, "clients", body)


def build_contact(lang):
    p = C.PAGES["contact"][lang]
    mob = "".join(
        f'<li class="meta-item">{icon("phone")}<div class="meta-body"><span class="meta-label">{e(p["mobile_label"])}</span><a href="tel:{C.CONTACT["tel"][n]}" dir="ltr">{e(n)}</a></div></li>'
        for n in C.CONTACT["mobiles"]
    )
    land = "".join(
        f'<li class="meta-item">{icon("phone")}<div class="meta-body"><span class="meta-label">{e(p["landline_label"])}</span><a href="tel:{C.CONTACT["tel"][n]}" dir="ltr">{e(n)}</a></div></li>'
        for n in C.CONTACT["landlines"]
    )
    mails = "".join(
        f'<li class="meta-item">{icon("mail")}<div class="meta-body"><a href="mailto:{m}" dir="ltr">{e(m)}</a></div></li>' for m in C.CONTACT["emails"]
    )
    addr = C.CONTACT["addr_ar"] if lang == "ar" else C.CONTACT["addr_en"]
    map_src = f"https://www.google.com/maps?q={C.CONTACT['map_q']}&hl={lang}&z=15&output=embed"
    body = f"""{page_hero(lang, 'contact')}
<section class="section">
  <div class="container contact-grid">
    <div class="contact-info">
      <div class="info-block">
        <h2>{e(p['phones_h'])}</h2>
        <ul class="contact-list">{mob}{land}</ul>
      </div>
      <div class="info-block">
        <h2>{e(p['emails_h'])}</h2>
        <ul class="contact-list">{mails}</ul>
      </div>
      <div class="info-block">
        <h2>{e(p['addr_h'])}</h2>
        <p>{e(addr)}</p>
      </div>
      <div class="info-block">
        <h2>{e(p['wa_note'])}</h2>
        <a class="btn btn-outline" href="https://wa.me/{C.CONTACT['whatsapp']}" target="_blank" rel="noopener">{e(p['f_wa'])}</a>
      </div>
    </div>
    <div class="contact-form-wrap">
      <h2>{e(p['form_h'])}</h2>
      <p class="form-ok" id="form-ok" role="status" hidden><span id="form-ok-mail">{e(p['form_ok'])}</span><span id="form-ok-wa" hidden>{e(p['form_ok_wa'])}</span></p>
      <form class="contact-form" id="contact-form" novalidate data-email="{C.CONTACT['emails'][0]}" data-wa="{C.CONTACT['whatsapp']}">
        <div class="field">
          <label for="f-name">{e(p['f_name'])} *</label>
          <input id="f-name" name="name" type="text" required autocomplete="name">
        </div>
        <div class="field-row">
          <div class="field">
            <label for="f-phone">{e(p['f_phone'])}</label>
            <input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel">
          </div>
          <div class="field">
            <label for="f-email">{e(p['f_email'])}</label>
            <input id="f-email" name="email" type="email" autocomplete="email">
          </div>
        </div>
        <div class="field">
          <label for="f-subject">{e(p['f_subject'])}</label>
          <input id="f-subject" name="subject" type="text">
        </div>
        <div class="field">
          <label for="f-message">{e(p['f_message'])} *</label>
          <textarea id="f-message" name="message" rows="6" required></textarea>
        </div>
        <p class="form-note">{e(p['form_note'])}</p>
        <div class="form-actions">
          <button class="btn btn-gold" type="submit">{e(p['f_send'])}</button>
          <button class="btn btn-outline" type="button" id="send-wa">{e(p['f_wa'])}</button>
        </div>
        <p class="form-error" id="form-error" role="alert" hidden>{e(p['form_missing'])}</p>
      </form>
    </div>
  </div>
</section>
<section class="section section-muted">
  <div class="container">
    <h2 class="map-title">{e(p['map_h'])}</h2>
    <div class="map-wrap" id="map-wrap">
      <div class="map-fallback">
        <span class="map-pin">{icon("pin", "ic")}</span>
        <p>{e(addr)}</p>
        <div class="map-fallback-actions">
          <button class="btn btn-gold" type="button" id="map-load" data-map-src="{map_src}">{e(C.EXTRA[lang]['show_map'])}</button>
          <a class="map-link" href="https://www.google.com/maps/search/?api=1&amp;query={C.CONTACT['map_q']}" target="_blank" rel="noopener">{e(C.EXTRA[lang]['open_maps'])}</a>
        </div>
      </div>
      <iframe id="map-frame" title="{e(p['map_h'])}" width="1200" height="420" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
    </div>
  </div>
</section>"""
    return shell(lang, "contact", body)



def build_encyclopedia(lang):
    p = C.PAGES["encyclopedia"][lang]
    with open(os.path.join(OUT, "assets/data/kb.json"), encoding="utf-8") as f:
        kb = json.load(f)
    cards = []
    for law in kb["encyclopedia"]:
        topics = "".join(f"<li>{e(x)}</li>" for x in law[f"{lang}_topics"])
        cards.append(f"""<article class="enc-card" id="{law['id']}">
          <h2>{e(law[lang])}</h2>
          <p>{e(law[f'{lang}_def'])}</p>
          <h3>{e(p['topics_h'])}</h3>
          <ul class="enc-topics">{topics}</ul>
          <a class="enc-link" href="https://laws.boe.gov.sa/" target="_blank" rel="noopener">{e(p['law_link'])}</a>
        </article>""")
    body = f"""{page_hero(lang, 'encyclopedia')}
<section class="section">
  <div class="container">
    <div class="enc-grid">
      {''.join(cards)}
    </div>
    <p class="muted-note" style="margin-top:26px">{e(kb['encyclopedia_note'][lang])}</p>
  </div>
</section>
<section class="section section-navy">
  <div class="container cta-inner">
    <div>
      <h2>{e(p['ask_h2'])}</h2>
      <p>{e(p['ask_p'])}</p>
    </div>
    <div class="cta-actions">
      <button class="btn btn-gold" type="button" onclick="document.getElementById('assistant-fab').click()">{e(p['ask_btn'])}</button>
      <a class="btn btn-ghost" href="{url_for(lang, 'contact')}">{e(C.UI[lang]['call'])}</a>
    </div>
  </div>
</section>"""
    return shell(lang, "encyclopedia", body)


BUILDERS = {
    "home": build_home,
    "about": build_about,
    "services": build_services,
    "clients": build_clients,
    "encyclopedia": build_encyclopedia,
    "contact": build_contact,
    "founder": build_founder,
}


def write_file(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)



SW_JS = """/* Al Mahfuz demo - offline shell */
const CACHE = "almahfuz-v2";
const CORE = [
  "/", "/en/", "/offline/", "/en/offline/",
  "/assets/css/style.css", "/assets/js/main.js", "/assets/js/assistant.js",
  "/assets/data/kb.json", "/assets/img/logo-light.png", "/assets/img/logo-dark.png",
  "/assets/img/icon-192.png"
];
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(req, copy));
          return res;
        })
        .catch(() => caches.match(req).then((hit) => hit || caches.match("/offline/")))
    );
    return;
  }
  e.respondWith(
    caches.match(req).then((hit) => {
      if (hit) return hit;
      return fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy));
        return res;
      });
    })
  );
});
"""


def main():
    for lang in ("ar", "en"):
        for key in ORDER + ["founder"]:
            html_text = BUILDERS[key](lang)
            rel = C.URLS[lang][key].strip("/")
            path = os.path.join(OUT, rel, "index.html") if rel else os.path.join(OUT, "index.html")
            write_file(path, html_text)
            print("wrote", path)

    # sitemap + robots
    urls = []
    for key in ORDER:
        urls.append(f"<url><loc>{BASE}{C.URLS['ar'][key]}</loc><xhtml:link rel=\"alternate\" hreflang=\"ar\" href=\"{BASE}{C.URLS['ar'][key]}\"/><xhtml:link rel=\"alternate\" hreflang=\"en\" href=\"{BASE}{C.URLS['en'][key]}\"/></url>")
        urls.append(f"<url><loc>{BASE}{C.URLS['en'][key]}</loc><xhtml:link rel=\"alternate\" hreflang=\"ar\" href=\"{BASE}{C.URLS['ar'][key]}\"/><xhtml:link rel=\"alternate\" hreflang=\"en\" href=\"{BASE}{C.URLS['en'][key]}\"/></url>")
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n"
    write_file(os.path.join(OUT, "sitemap.xml"), sitemap)
    write_file(os.path.join(OUT, "robots.txt"), "User-agent: *\nDisallow: /\n# demo build: remove this file (or allow crawling) when the design goes live\n")

    # PWA: manifest, service worker, offline pages
    manifest = {
        "name": C.SITE["full_ar"],
        "short_name": C.SITE["name_ar"],
        "description": C.PAGES["home"]["ar"]["desc"],
        "lang": "ar",
        "dir": "rtl",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": "#ffffff",
        "theme_color": "#0F1925",
        "icons": [
            {"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "/assets/img/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    write_file(os.path.join(OUT, "manifest.webmanifest"), json.dumps(manifest, ensure_ascii=False, indent=2))
    write_file(os.path.join(OUT, "sw.js"), SW_JS)
    write_file(os.path.join(OUT, "offline", "index.html"), offline_page("ar"))
    write_file(os.path.join(OUT, "en", "offline", "index.html"), offline_page("en"))

    # vercel config
    write_file(os.path.join(OUT, "vercel.json"), json.dumps({
        "cleanUrls": True,
        "trailingSlash": True,
        "headers": [
            {"source": "/assets/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]},
        ],
    }, indent=2))
    print("done")


if __name__ == "__main__":
    main()
