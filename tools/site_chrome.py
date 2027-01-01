#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared navigation, footer, SEO helpers and page chrome for samuelmgray.com."""

from __future__ import annotations

import json
import re
from pathlib import Path

SITE = "https://www.samuelmgray.com"
AUTHOR = "Samuel M. Gray"
AMAZON_AUTHOR = "https://www.amazon.com/stores/Samuel-M.-Gray/author/B0GRPLHMPW"
CONTACT = "contact@samuelmgray.com"

NAV_ITEMS = [
    ("index.html", "Home"),
    ("start-here.html", "Start Here"),
    ("books.html", "The Library"),
    ("index.html#series", "Series"),
    ("index.html#free", "Read Free"),
    ("index.html#newsletter", "Newsletter"),
    ("index.html#contact", "Contact"),
]

FOOTER_NAV = [
    ("index.html", "Home"),
    ("start-here.html", "Start Here"),
    ("books.html", "The Library"),
    ("the-black-book.html", "The Black Book"),
    ("index.html#free", "Read Free"),
    ("index.html#newsletter", "Newsletter"),
    ("index.html#about", "About"),
    ("index.html#contact", "Contact"),
    ("links.html", "Links"),
    ("faq.html", "FAQ"),
    ("privacy.html", "Privacy"),
]


def amazon_url(asin, query=""):
    if not asin:
        return None
    url = f"https://www.amazon.com/dp/{asin}"
    q = (query or "").lstrip("?&")
    if q:
        url += ("&" if "?" in url else "?") + q
    return url


def nav_html(active=None, homepage=False):
    links = []
    for href, label in NAV_ITEMS:
        if homepage:
            if href == "index.html":
                href = "#hero"
            elif href.startswith("index.html#"):
                href = "#" + href.split("#", 1)[1]
        cls = ' class="active"' if active and (href == active or label == active) else ""
        extra = ' onclick="closeMenu()"' if homepage else ""
        links.append(f'      <a href="{href}"{cls}{extra}>{label}</a>')
    hamburger = (
        '<button class="hamburger" id="hamburger" onclick="toggleMenu()" aria-label="Menu">'
        "<span></span><span></span><span></span></button>"
    )
    nav_id = ' id="mainNav"' if homepage else ""
    return f'''  <nav class="nav"{nav_id}>
    <a href="{"#hero" if homepage else "index.html"}" class="nav-logo"><img src="assets/images/Logo/SMG_logo_transparent.png" alt="Samuel M. Gray" class="nav-logo-img" width="120" height="120"></a>
    <div class="nav-links" id="navLinks">
{chr(10).join(links)}
    </div>
    {hamburger}
  </nav>'''


def footer_html(amazon_author=AMAZON_AUTHOR):
    links = "\n".join(
        f'      <a href="{href}">{label}</a>' for href, label in FOOTER_NAV
    )
    return f'''  <footer class="footer">
    <p class="footer-name">{AUTHOR}</p>
    <nav class="footer-nav" aria-label="Footer">
{links}
    </nav>
    <p class="footer-social"><a href="{amazon_author}" target="_blank" rel="noopener">Amazon author page</a>
      · <a href="mailto:{CONTACT}">{CONTACT}</a></p>
    <p class="footer-copy">&copy; 2026 {AUTHOR}. All rights reserved.</p>
    <p class="footer-mature">This site contains mature content intended for readers 18 years and older.</p>
  </footer>'''


FOOTER_CSS = """
    .footer-nav{display:flex; flex-wrap:wrap; justify-content:center; gap:.55rem 1.15rem; margin:0 0 1rem}
    .footer-nav a{font-size:.68rem; letter-spacing:.16em; text-transform:uppercase; color:var(--mid-gray, var(--smoke, #888))}
    .footer-nav a:hover{color:var(--gold, #c9a961)}
    .footer-social{font-size:.78rem; color:var(--mid-gray, var(--smoke, #888)); margin:0 0 .6rem}
    .footer-social a{color:var(--gold, #c9a961)}
    .ku-btn,.buy-btn-ku{display:inline-block; margin-left:.5rem; padding:.45rem 1.1rem; font-size:.72rem;
      letter-spacing:.13em; text-transform:uppercase; border:1px solid var(--gold, #c9a961);
      color:var(--gold, #c9a961); background:transparent}
    .ku-btn:hover,.buy-btn-ku:hover{background:var(--gold, #c9a961); color:#0a0a0a}
"""

AGE_GATE = '''  <div class="age-gate" id="ageGate" role="dialog" aria-modal="true" aria-labelledby="ageGateTitle">
    <div class="age-gate-box">
      <h2 id="ageGateTitle">Age Verification</h2>
      <div class="divider-sm"></div>
      <p>This site contains mature content intended for adults only. By continuing, you confirm that you are at least 18 years of age.</p>
      <p class="age-dest" id="ageGateDest"></p>
      <div class="age-gate-buttons">
        <button class="btn-enter" type="button" onclick="enterSite()">I Am 18+</button>
        <button class="btn-leave" type="button" onclick="leaveSite()">Leave</button>
      </div>
    </div>
  </div>
'''

AGE_GATE_CSS = """
    .age-gate{position:fixed; inset:0; z-index:10000; background:rgba(10,10,10,.97);
      display:flex; align-items:center; justify-content:center; padding:2rem}
    .age-gate.hidden{opacity:0; visibility:hidden; pointer-events:none}
    .age-gate-box{max-width:430px; text-align:center}
    .age-gate-box h2{font-family:var(--display, var(--serif)); font-weight:500; margin:0 0 1rem}
    .age-gate-box p{color:var(--mid-gray, var(--smoke, #888)); margin:0 0 1.6rem}
    .age-gate-buttons{display:flex; gap:1rem; justify-content:center; flex-wrap:wrap}
    .age-gate-buttons button{font-family:var(--serif); letter-spacing:.14em; text-transform:uppercase;
      font-size:.72rem; padding:.7rem 1.2rem; background:transparent; border:1px solid var(--gold, #c9a961);
      color:var(--gold, #c9a961); cursor:pointer}
    .age-gate-buttons .btn-leave{border-color:rgba(232,228,218,.22); color:var(--mid-gray, #888)}
"""

AGE_GATE_JS = """
    function enterSite() {
      var g = document.getElementById('ageGate');
      if (g) g.classList.add('hidden');
      document.body.style.overflow = '';
      try {
        var days = (window.SMG && window.SMG.ageGateDays) || 30;
        localStorage.setItem('smgAgeOk', JSON.stringify({ until: Date.now() + days * 86400000 }));
      } catch (err) {
        try { sessionStorage.setItem('ageVerified', 'true'); } catch (e2) {}
      }
    }
    function leaveSite() { window.location.href = 'https://www.google.com'; }
    (function() {
      var g = document.getElementById('ageGate');
      if (!g) return;
      var ok = false;
      try {
        var raw = localStorage.getItem('smgAgeOk');
        if (raw) { var data = JSON.parse(raw); ok = data && data.until && Date.now() < data.until; }
      } catch (err) {
        try { ok = sessionStorage.getItem('ageVerified') === 'true'; } catch (e2) {}
      }
      if (ok) g.classList.add('hidden');
      else document.body.style.overflow = 'hidden';
    })();
"""

ANALYTICS = '''  <!-- Vercel Analytics: page views on every plan; custom events need Pro or Enterprise. -->
  <script defer src="/_vercel/insights/script.js"></script>
  <script src="assets/js/site.js"></script>
'''

NAV_CSS_SIMPLE = """
    .nav{position:sticky; top:0; z-index:1000; display:flex; align-items:center; justify-content:space-between;
      padding:1rem clamp(1.2rem,4vw,3rem); background:rgba(10,10,11,.94); border-bottom:1px solid rgba(201,168,76,.16)}
    .nav-logo-img,.logo{height:28px; width:auto; opacity:.9}
    .nav-links,.links{display:flex; gap:clamp(.9rem,2vw,1.7rem); flex-wrap:wrap}
    .nav-links a,.links a, nav a{font-size:.72rem; letter-spacing:.16em; text-transform:uppercase; color:var(--smoke, #7A756C)}
    .nav-links a:hover, .nav-links a.active{color:var(--gold, #C9A84C)}
    .hamburger{display:none; flex-direction:column; gap:5px; background:none; border:none; cursor:pointer; padding:4px}
    .hamburger span{width:22px; height:1px; background:var(--paper, #E8E4DA)}
    @media (max-width:768px){
      .nav-links{position:fixed; top:0; right:-280px; width:280px; height:100vh; background:#0a0a0a;
        flex-direction:column; padding:5rem 2rem 2rem; gap:1.5rem; transition:right .3s ease;
        border-left:1px solid rgba(160,136,96,.1)}
      .nav-links.open{right:0}
      .hamburger{display:flex}
    }
"""


def ensure_meta(html, page_url, title, description, image):
    """Fill missing SEO tags without rewriting existing unique copy."""
    if 'lang="' not in html[:200]:
        html = html.replace("<html>", '<html lang="en">', 1)
    html = re.sub(r'<html(?![^>]*lang=)', '<html lang="en"', html, count=1)

    def has(pattern):
        return re.search(pattern, html, re.I) is not None

    inserts = []
    if not has(r'<meta\s+name="description"'):
        inserts.append(f'  <meta name="description" content="{description}">')
    if not has(r'rel="canonical"'):
        inserts.append(f'  <link rel="canonical" href="{page_url}">')
    if not has(r'property="og:title"'):
        inserts.append(f'  <meta property="og:title" content="{title}">')
    if not has(r'property="og:description"'):
        inserts.append(f'  <meta property="og:description" content="{description}">')
    if not has(r'property="og:url"'):
        inserts.append(f'  <meta property="og:url" content="{page_url}">')
    if not has(r'property="og:image"'):
        inserts.append(f'  <meta property="og:image" content="{image}">')
    if not has(r'property="og:type"'):
        inserts.append('  <meta property="og:type" content="website">')
    if not has(r'name="twitter:card"'):
        inserts.append('  <meta name="twitter:card" content="summary_large_image">')
    if not has(r'name="twitter:title"'):
        inserts.append(f'  <meta name="twitter:title" content="{title}">')
    if not has(r'name="twitter:description"'):
        inserts.append(f'  <meta name="twitter:description" content="{description}">')
    if not has(r'name="twitter:image"'):
        inserts.append(f'  <meta name="twitter:image" content="{image}">')
    if not has(r'property="og:site_name"'):
        inserts.append('  <meta property="og:site_name" content="Samuel M. Gray">')
    if inserts:
        html = html.replace("</head>", "\n".join(inserts) + "\n</head>", 1)
    return html


def replace_nav(html, active=None, homepage=False):
    new = nav_html(active=active, homepage=homepage)
    html2, n = re.subn(
        r"[ \t]*<nav\b[^>]*>.*?</nav>",
        new,
        html,
        count=1,
        flags=re.DOTALL | re.IGNORECASE,
    )
    return html2 if n else html


def replace_footer(html, amazon_author=AMAZON_AUTHOR):
    new = footer_html(amazon_author)
    html2, n = re.subn(
        r"[ \t]*<footer\b[^>]*>.*?</footer>",
        new,
        html,
        count=1,
        flags=re.DOTALL | re.IGNORECASE,
    )
    if n:
        return html2
    return html.replace("</body>", new + "\n</body>", 1)


def inject_css(html, css):
    if css.strip() in html:
        return html
    if "</style>" in html:
        return html.replace("</style>", css + "\n  </style>", 1)
    return html.replace("</head>", f"  <style>{css}\n  </style>\n</head>", 1)


def ensure_analytics(html, prefix=""):
    html = re.sub(
        r"\s*<script>\s*window\.va = window\.va \|\| function \(\) \{ \(window\.vaq = window\.vaq \|\| \[\]\)\.push\(arguments\); \};\s*"
        r"document\.addEventListener\('click', function \(e\) \{\s*"
        r"var a = e\.target\.closest && e\.target\.closest\('a\[href\*=\"amazon.com\"\]'\);\s*"
        r"if \(!a\) return;\s*"
        r"try \{ window\.va\('event', \{ name: 'amazon_outbound', data: \{ href: a\.href \} \}\); \} catch \(err\) \{\}\s*"
        r"\}\);\s*</script>",
        "",
        html,
    )
    js = f'{prefix}assets/js/site.js'
    if "window.SMG =" not in html:
        html = html.replace("</body>", '  <script>window.SMG = {"ageGateDays": 30, "bookSlugs": []};</script>\n</body>', 1)
    if "/_vercel/insights/script.js" not in html:
        html = html.replace("</body>", '  <script defer src="/_vercel/insights/script.js"></script>\n</body>', 1)
    if js not in html and "assets/js/site.js" not in html:
        html = html.replace("</body>", f'  <script src="{js}"></script>\n</body>', 1)
    return html


def replace_age_gate(html):
    start = html.find('<div class="age-gate"')
    if start != -1:
        i = start
        depth = 0
        end = None
        while i < len(html):
            next_open = html.find("<div", i)
            next_close = html.find("</div>", i)
            if next_close == -1:
                break
            if next_open != -1 and next_open < next_close:
                depth += 1
                i = next_open + 4
            else:
                depth -= 1
                i = next_close + 6
                if depth == 0:
                    end = i
                    break
        if end:
            html = html[:start] + AGE_GATE.strip() + html[end:]
    elif 'id="ageGate"' not in html:
        html = html.replace("<body>", "<body>\n" + AGE_GATE, 1)
        html = inject_css(html, AGE_GATE_CSS)
    html = re.sub(
        r"function enterSite\(\) \{.*?\}\)\(\);\s*",
        AGE_GATE_JS.strip() + "\n",
        html,
        count=1,
        flags=re.DOTALL,
    )
    if "function enterSite" not in html:
        html = html.replace("</body>", "<script>" + AGE_GATE_JS + "</script>\n</body>", 1)
    return html


def rewrite_amazon_links(html, query):
    def repl(m):
        asin = m.group(1)
        return amazon_url(asin, query)

    return re.sub(
        r"https://www\.amazon\.com/dp/([A-Z0-9]+)(?:\?[^\"'\s]*)?",
        repl,
        html,
    )


def update_person_sameas(html, amazon_author):
    html = html.replace(
        "https://www.amazon.com/author/samuelmgray",
        amazon_author,
    )
    return html


def buy_buttons_for(book, query):
    url = amazon_url(book.get("asin"), query)
    if not url:
        return ""
    price = book.get("price", "")
    bits = [
        f'<a href="{url}" class="buy-btn" target="_blank" rel="noopener">Buy on Amazon'
        + (f" — {price}" if price else "")
        + "</a>"
    ]
    return "\n          ".join(bits)


def render_excerpt(html, book, query):
    """Replace or insert the opening excerpt from catalogue data."""
    paras = "\n".join(f"      <p>{_escape_excerpt(p)}</p>" for p in book["excerpt"])
    url = amazon_url(book.get("asin"), query) if book.get("asin") else None
    end_cta = (
        f'<a href="{url}" class="story-end-cta" target="_blank" rel="noopener">Continue Reading on Amazon &rarr;</a>'
        if url else ""
    )
    block = f'''  <!-- ===== TEASER ===== -->
  <div class="teaser-section">
    <h2 class="teaser-heading">Read the Opening</h2>
    <p class="teaser-note">A short excerpt from the beginning of the story.</p>
    <div class="teaser-body story-body">
{paras}
    </div>
    <div class="teaser-fade"></div>
    <div class="story-end">
      <p>The story is just getting started.</p>
      {end_cta}
      <a href="books.html" class="back-link">&larr; Explore All Works</a>
    </div>
  </div>'''
    if 'class="teaser-section"' in html:
        html = re.sub(
            r"(?:  <!-- ===== TEASER ===== -->\s*)?<div class=\"teaser-section\">.*?(?=\n  <!-- ===== RECOMMENDATIONS ===== -->|\n  <div class=\"book-recs\">)",
            block + "\n\n",
            html,
            count=1,
            flags=re.DOTALL,
        )
    elif '<div class="story-end">' in html:
        html = re.sub(
            r"  <div class=\"story-end\">.*?</div>\s*(?=<!-- ===== RECOMMENDATIONS ===== -->|<div class=\"book-recs\">)",
            block + "\n\n  ",
            html,
            count=1,
            flags=re.DOTALL,
        )
    return html


def _escape_excerpt(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("'", "&#8217;").replace("’", "&#8217;"))


def patch_book_page(html, book, query, amazon_author):
    html = rewrite_amazon_links(html, query)
    html = update_person_sameas(html, amazon_author)

    if book.get("readTime"):
        html = re.sub(
            r"\d+\s*(?:min|hr) read",
            f'{book["readTime"]} read',
            html,
        )

    if book.get("status") == "live" and book.get("asin"):
        url = amazon_url(book["asin"], query)
        price = book.get("price", "")
        html = re.sub(
            r'(<a href="https://www\.amazon\.com/dp/[^"]+" class="buy-btn"[^>]*>)(.*?)(</a>)',
            rf'\1Buy on Amazon — {price}\3',
            html,
            count=1,
        )
        html = re.sub(
            r'\s*<a href="https://www\.amazon\.com/dp/[^"]+" class="buy-btn-ku"[^>]*>Read free with Kindle Unlimited</a>',
            "",
            html,
        )
        enrolled = book.get("subscription", book.get("kindleUnlimited"))
        note = (
            '<p class="sub-note">Read free with Kindle Unlimited, now called Kindle+. '
            'Included with a Kindle+ subscription. Read in the Kindle app on your phone, or buy the ebook to keep.</p>'
        )
        if enrolled and "Included with a Kindle+ subscription" not in html:
            html = html.replace(
                f'Buy on Amazon — {price}</a>',
                f'Buy on Amazon — {price}</a>\n          {note}',
                1,
            )
        elif not enrolled:
            html = re.sub(r'\s*<p class="sub-note">Read free with Kindle Unlimited.*?</p>', "", html)

    # Book JSON-LD: ensure offers.url uses the central Amazon helper
    if book.get("asin"):
        url = amazon_url(book["asin"], query)
        html = re.sub(
            r'("url":\s*")https://www\.amazon\.com/dp/[A-Z0-9]+(")',
            rf'\1{url}\2',
            html,
        )

    if '"@type": "Book"' not in html and '"@type":"Book"' not in html:
        book_ld = {
            "@context": "https://schema.org",
            "@type": "Book",
            "name": book["title"],
            "author": {"@type": "Person", "name": AUTHOR, "url": SITE},
            "url": f"{SITE}/{book['slug']}.html",
            "image": f"{SITE}/assets/images/covers/web/{book['slug']}.jpg",
            "description": book.get("desc", ""),
            "bookFormat": "https://schema.org/EBook",
            "inLanguage": "en",
        }
        if book.get("series"):
            book_ld["isPartOf"] = {"@type": "BookSeries", "name": book["series"]["name"]}
        if book.get("status") == "free":
            book_ld["isAccessibleForFree"] = True
        elif book.get("asin"):
            book_ld["offers"] = {
                "@type": "Offer",
                "price": str(book.get("price", "")).replace("$", ""),
                "priceCurrency": "USD",
                "availability": "https://schema.org/InStock",
                "url": amazon_url(book["asin"], query),
            }
        html = html.replace(
            "</head>",
            '  <script type="application/ld+json">\n'
            + json.dumps(book_ld, indent=2, ensure_ascii=False)
            + "\n  </script>\n</head>",
            1,
        )

    if book.get("excerpt"):
        html = render_excerpt(html, book, query)

    page = f"{book['slug']}.html"
    title_m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    desc_m = re.search(r'<meta name="description" content="(.*?)"', html, re.I)
    title = title_m.group(1).strip() if title_m else f"{book['title']} by {AUTHOR}"
    desc = desc_m.group(1).strip() if desc_m else book.get("desc", "")
    image = f"{SITE}/assets/images/og/{book['slug']}-og.jpg"
    html = ensure_meta(html, f"{SITE}/{page}", title, desc, image)
    html = replace_nav(html, active="The Library")
    html = replace_footer(html, amazon_author)
    html = inject_css(html, FOOTER_CSS)
    html = ensure_analytics(html)
    if "function toggleMenu" not in html:
        html = html.replace(
            "</body>",
            "  <script>function toggleMenu(){document.getElementById('navLinks').classList.toggle('open');}</script>\n</body>",
            1,
        )
    return html


def patch_series_page(html, data, query, amazon_author):
    html = rewrite_amazon_links(html, query)
    html = html.replace(
        '<a href="index.html#newsletter" class="back-link">Get Launch Alerts for Books 2&ndash;5</a>',
        '<a href="black-book-2-the-game.html" class="back-link">Book 2: The Game</a>\n'
        '    <a href="black-book-3-the-exploration.html" class="back-link">Book 3: The Exploration</a>\n'
        '    <a href="black-book-4-the-contract.html" class="back-link">Book 4: The Contract</a>\n'
        '    <a href="black-book-5-queens-gambit.html" class="back-link">Book 5: Queen\'s Gambit</a>',
    )
    first = next(b for b in data["books"] if b["slug"] == "black-book-1-the-wildcat")
    url = amazon_url(first["asin"], query)
    if url and "Included with a Kindle+ subscription" not in html:
        html = html.replace(
            'Start the Series &mdash; $0.99 &rarr;</a>',
            'Start the Series &mdash; $0.99 &rarr;</a>\n'
            f'    <a href="{url}" class="story-end-cta" target="_blank" rel="noopener">Buy on Amazon &mdash; $0.99</a>\n'
            '    <p class="sub-note">Read free with Kindle Unlimited, now called Kindle+. Included with a Kindle+ subscription.</p>',
        )
    html = replace_nav(html, active="Series")
    html = replace_footer(html, amazon_author)
    html = inject_css(html, FOOTER_CSS)
    html = ensure_analytics(html)
    title_m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    desc_m = re.search(r'<meta name="description" content="(.*?)"', html, re.I)
    html = ensure_meta(
        html,
        f"{SITE}/the-black-book.html",
        title_m.group(1).strip() if title_m else "The Black Book",
        desc_m.group(1).strip() if desc_m else "",
        f"{SITE}/assets/images/og/the-black-book-og.jpg",
    )
    return html


def privacy_page(amazon_author=AMAZON_AUTHOR):
    title = "Privacy Policy — Samuel M. Gray"
    desc = "How samuelmgray.com collects and uses email addresses and confession submissions. Draft for review."
    url = f"{SITE}/privacy.html"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="author" content="{AUTHOR}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/assets/images/og/site-og.jpg">
  <meta property="og:site_name" content="{AUTHOR}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{SITE}/assets/images/og/site-og.jpg">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{url}">
  <link rel="icon" type="image/x-icon" href="assets/images/Logo/SMG_favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">
  <style>
    :root{{ --ink:#0A0A0B; --gold:#C9A84C; --smoke:#7A756C; --paper:#E8E4DA;
      --serif:'EB Garamond', Georgia, serif; --mid-gray:#888; }}
    *{{box-sizing:border-box}}
    body{{margin:0; background:var(--ink); color:var(--paper); font-family:var(--serif);
      font-size:18px; line-height:1.7}}
    a{{color:var(--gold); text-decoration:none}}
    .wrap{{max-width:720px; margin:0 auto; padding:7rem 1.4rem 3rem}}
    h1{{font-weight:500; font-size:2.2rem; margin:0 0 .6rem}}
    .draft{{border:1px solid rgba(201,168,76,.35); padding:.8rem 1rem; color:var(--gold);
      font-size:.9rem; margin:0 0 1.6rem}}
    h2{{font-weight:500; font-size:1.3rem; margin:2rem 0 .6rem}}
    p, li{{color:#CFC9BC}}
    {NAV_CSS_SIMPLE}
    {FOOTER_CSS}
    {AGE_GATE_CSS}
    .footer{{text-align:center; padding:3rem 1.4rem; border-top:1px solid rgba(201,168,76,.14); margin-top:3rem}}
    .footer-name{{letter-spacing:.2em; text-transform:uppercase; color:var(--gold); margin:0 0 1rem}}
    .footer-copy, .footer-mature{{color:var(--smoke); font-size:.8rem}}
  </style>
</head>
<body>
{AGE_GATE}
{nav_html(active=None)}
  <main class="wrap">
    <p class="draft">Draft privacy notice for the site owner to review before relying on it as a final policy.</p>
    <h1>Privacy</h1>
    <p>This notice explains what personal data samuelmgray.com collects, why, and how to ask for it to be deleted. The site is operated by the author Samuel M. Gray, who is based in the EU/EEA. Contact: <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>

    <h2>What is collected</h2>
    <ul>
      <li><strong>Newsletter.</strong> If you subscribe through the MailerLite form, MailerLite receives the email address you enter, and any other fields the form shows. MailerLite sends the newsletter and the exclusive subscriber novella.</li>
      <li><strong>Confessions.</strong> If you use the confessions form, the site sends the confession text and, if you choose to fill them in, a name and an email address. Those submissions are delivered through Formspree to the author. Confessions may be used as story ideas. Do not include information you do not want stored.</li>
      <li><strong>Age confirmation.</strong> After you confirm you are 18 or older, the browser stores a flag in <code>localStorage</code> for 30 days so the age gate does not repeat during that period. This stays on your device. If storage is blocked, you can still enter for the current page.</li>
      <li><strong>Campaign source.</strong> If you arrive with UTM parameters, the browser may keep those lowercase source values in <code>sessionStorage</code> for that visit so Amazon clicks can be counted by source. This is not an advertising cookie.</li>
      <li><strong>Hosting analytics.</strong> The site uses Vercel Web Analytics, which records aggregated page views without advertising cookies. Custom events for Amazon clicks, age-gate entries, free-story endings and newsletter submits are sent only if the Vercel plan includes custom events. Those events contain a book slug, placement, page path and campaign source. They do not contain email addresses, confession text or other form contents.</li>
    </ul>

    <h2>Why</h2>
    <p>Email addresses are used to send the newsletter you asked for. Confession submissions are used to read reader messages and, where suitable, to develop fiction. Analytics are used to understand which pages and Amazon links are used.</p>

    <h2>Processors</h2>
    <ul>
      <li>MailerLite (newsletter). See MailerLite’s own privacy documentation for how they process subscriber data.</li>
      <li>Formspree (confessions form delivery).</li>
      <li>Vercel (hosting and Web Analytics).</li>
    </ul>
    <p>Amazon processes any purchase or Kindle+ (formerly Kindle Unlimited) reading after you leave this site. This site does not receive your Amazon account details.</p>

    <h2>Legal basis</h2>
    <p>Newsletter signup is based on your consent. You can withdraw that consent at any time. Confession submissions are processed because you chose to send them. Analytics are used for the legitimate interest of running and improving the site.</p>

    <h2>How to unsubscribe or delete</h2>
    <p>Every newsletter email includes an unsubscribe link. You can also write to <a href="mailto:{CONTACT}">{CONTACT}</a> and ask to be removed from the list, or ask for a copy or deletion of personal data held about you, including a confession you sent with an email address. Requests are handled under EU/EEA data-protection rules.</p>

    <h2>Retention</h2>
    <p>Newsletter data is kept while you remain subscribed. Confession messages are kept only as long as needed to read them and to handle any follow-up you asked for.</p>

    <h2>Contact</h2>
    <p>{AUTHOR}<br><a href="mailto:{CONTACT}">{CONTACT}</a></p>
  </main>
{footer_html(amazon_author)}
  <script>
    function toggleMenu() {{
      document.getElementById('navLinks').classList.toggle('open');
    }}
  </script>
  <script>window.SMG = {{"ageGateDays": 30}};</script>
{ANALYTICS}
</body>
</html>
'''


def apply_chrome_to_site(site_root: Path, data: dict):
    site = data.get("site", {})
    query = site.get("amazonQuery", "")
    amazon_author = site.get("amazonAuthor", AMAZON_AUTHOR)
    slugmap = {b["slug"]: b for b in data["books"]}

    privacy = privacy_page(amazon_author)
    privacy = replace_age_gate(privacy)
    (site_root / "privacy.html").write_text(privacy, encoding="utf-8")

    for path in sorted(site_root.glob("*.html")):
        name = path.name
        html = path.read_text(encoding="utf-8")
        if name == "privacy.html":
            continue
        if name == "index.html":
            html = update_person_sameas(html, amazon_author)
            html = rewrite_amazon_links(html, query)
            html = replace_nav(html, homepage=True)
            html = replace_footer(html, amazon_author)
            html = inject_css(html, FOOTER_CSS)
            html = replace_age_gate(html)
            html = ensure_analytics(html)
            path.write_text(html, encoding="utf-8")
            continue
        if name == "the-black-book.html":
            # Series pages are fully generated in phase 2.
            continue
        slug = name[:-5]
        if slug in slugmap and slugmap[slug].get("status") == "free":
            html = patch_book_page(html, slugmap[slug], query, amazon_author)
            html = replace_age_gate(html)
            html = ensure_analytics(html)
            path.write_text(html, encoding="utf-8")
            continue
        if slug in slugmap:
            # Paid and upcoming book pages are fully generated in phase 2.
            continue
        # generated catalogue / theme / start-here pages
        html = rewrite_amazon_links(html, query)
        html = replace_footer(html, amazon_author)
        html = inject_css(html, FOOTER_CSS)
        html = replace_age_gate(html)
        html = ensure_analytics(html)
        title_m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
        desc_m = re.search(r'<meta name="description" content="(.*?)"', html, re.I)
        canon = f"{SITE}/" if name == "index.html" else f"{SITE}/{name}"
        html = ensure_meta(
            html,
            canon if name != "index.html" else f"{SITE}/",
            title_m.group(1).strip() if title_m else AUTHOR,
            desc_m.group(1).strip() if desc_m else "",
            f"{SITE}/assets/images/og/site-og.jpg",
        )
        if name == "books.html":
            html = replace_nav(html, active="The Library")
            if 'id="ageGate"' not in html:
                html = inject_css(html, AGE_GATE_CSS)
                html = html.replace("<body>", "<body>\n" + AGE_GATE, 1)
                if "function enterSite" not in html:
                    html = html.replace("</body>", "<script>" + AGE_GATE_JS + "</script>\n</body>", 1)
        elif name == "start-here.html":
            html = replace_nav(html, active="Start Here")
            html = inject_css(html, NAV_CSS_SIMPLE)
            if 'id="ageGate"' not in html:
                html = inject_css(html, AGE_GATE_CSS)
                html = html.replace("<body>", "<body>\n" + AGE_GATE, 1)
                html = html.replace("</body>", "<script>" + AGE_GATE_JS + "function toggleMenu(){document.getElementById('navLinks').classList.toggle('open');}</script>\n</body>", 1)
        elif name.startswith("stories-"):
            html = replace_nav(html)
            html = inject_css(html, NAV_CSS_SIMPLE)
            if "function toggleMenu" not in html:
                html = html.replace("</body>", "<script>function toggleMenu(){document.getElementById('navLinks').classList.toggle('open');}</script>\n</body>", 1)
        path.write_text(html, encoding="utf-8")
