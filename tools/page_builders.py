#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generated sales pages for samuelmgray.com."""

from __future__ import annotations

import json
import re
from pathlib import Path

from catalog_lib import (
    AUTHOR,
    SITE,
    amazon,
    by_slug,
    cover,
    esc,
    header_image,
    js_config,
    mailerlite_script,
    next_reads,
    og_image,
    page,
    pairing_of,
    read_minutes,
    series_card,
    series_members,
    series_url,
    signup_html,
    sub_full,
    sub_name,
    sub_note,
    subscription_on,
    tropes_of,
)
from site_chrome import footer_html, nav_html

PAGE_CSS = """
    :root{--black:#0a0a0a;--anthracite:#1a1a1a;--dark-gray:#2a2a2a;--mid-gray:#b0aaa0;
      --off-white:#e8e4de;--gold:#c9a961;--gold-dark:#a08860;--serif:'EB Garamond',Georgia,serif;
      --display:'Cormorant Garamond','EB Garamond',Georgia,serif}
    *{box-sizing:border-box} html{font-size:18px} body{margin:0;background:var(--black);color:var(--off-white);
      font-family:var(--serif);line-height:1.7} a{color:var(--gold);text-decoration:none}
    img{max-width:100%;height:auto;display:block} :focus-visible{outline:1px solid var(--gold);outline-offset:3px}
    .nav{position:sticky;top:0;z-index:1000;display:flex;align-items:center;justify-content:space-between;
      padding:1rem clamp(1.2rem,4vw,3rem);background:rgba(10,10,11,.94);border-bottom:1px solid rgba(201,168,76,.16)}
    .nav-logo-img{height:28px;width:auto} .nav-links{display:flex;gap:clamp(.9rem,2vw,1.7rem);flex-wrap:wrap}
    .nav-links a{font-size:.72rem;letter-spacing:.16em;text-transform:uppercase;color:#9a9488}
    .nav-links a:hover,.nav-links a.active{color:var(--gold)}
    .hamburger{display:none;flex-direction:column;gap:5px;background:none;border:none;cursor:pointer;padding:8px}
    .hamburger span{width:22px;height:1px;background:var(--off-white)}
    @media(max-width:768px){.nav-links{position:fixed;top:0;right:-280px;width:280px;height:100vh;background:#0a0a0a;
      flex-direction:column;padding:5rem 2rem 2rem;gap:1.5rem;transition:right .3s ease}
      .nav-links.open{right:0}.hamburger{display:flex}}
    .age-gate{position:fixed;inset:0;z-index:10000;background:rgba(10,10,10,.97);display:flex;align-items:center;
      justify-content:center;padding:2rem} .age-gate.hidden{opacity:0;visibility:hidden;pointer-events:none}
    .age-gate-box{max-width:430px;text-align:center} .age-gate-box h2{font-weight:500;margin:0 0 1rem;color:var(--gold)}
    .age-gate-box p{color:#cfc9bc;margin:0 0 1.2rem} .age-dest{color:var(--gold)!important;font-style:italic}
    .age-gate-buttons{display:flex;gap:1rem;justify-content:center;flex-wrap:wrap}
    .age-gate-buttons button{font-family:var(--serif);letter-spacing:.14em;text-transform:uppercase;font-size:.78rem;
      padding:.85rem 1.3rem;min-height:44px;background:transparent;border:1px solid var(--gold);color:var(--gold);cursor:pointer}
    .age-gate-buttons .btn-leave{border-color:rgba(232,228,218,.22);color:#b0aaa0}
    .wrap{max-width:980px;margin:0 auto;padding:2.2rem 1.3rem 3rem}
    h1{font-family:var(--display);font-weight:500;font-size:clamp(2rem,5vw,3.2rem);margin:0 0 .6rem;line-height:1.15}
    h2{font-family:var(--display);font-weight:500;font-size:1.5rem;margin:0 0 .7rem}
    .kicker,.series-line{color:var(--gold);letter-spacing:.16em;text-transform:uppercase;font-size:.72rem;margin:0 0 .6rem}
    .lede,.muted{color:#cfc9bc} .tagline{font-style:italic;color:#e6d49a;margin:.4rem 0 1rem}
    .buy-btn{display:inline-block;background:var(--gold);color:#0a0a0a;padding:.95rem 1.4rem;min-height:44px;
      letter-spacing:.12em;text-transform:uppercase;font-size:.82rem;font-weight:600}
    .buy-btn:hover{background:var(--gold-dark);color:#0a0a0a}
    .btn-quiet{display:inline-block;border:1px solid var(--gold);color:var(--gold);padding:.85rem 1.2rem;min-height:44px;
      letter-spacing:.12em;text-transform:uppercase;font-size:.78rem}
    .sub-note,.price-note{color:#cfc9bc;font-size:.95rem;margin:.7rem 0 0}
    .facts{display:flex;flex-wrap:wrap;gap:.45rem .8rem;margin:1rem 0;padding:0;list-style:none}
    .facts li{border:1px solid rgba(201,168,76,.28);padding:.25rem .55rem;font-size:.78rem;letter-spacing:.06em}
    .book-layout{display:grid;grid-template-columns:240px 1fr;gap:2rem;align-items:start}
    .book-layout img.cover{border:1px solid var(--dark-gray);box-shadow:0 16px 40px rgba(0,0,0,.5)}
    .notice{border:1px solid rgba(201,168,76,.28);padding:.8rem 1rem;margin:0 0 1.2rem;color:#e6d49a}
    details.note{border:1px solid rgba(201,168,76,.2);padding:.7rem 1rem;margin:1rem 0}
    .excerpt p{color:#ddd6c8} .sample-label{font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:var(--gold)}
    .next-grid,.series-grid,.choice-grid{display:grid;gap:1rem}
    .next-card,.series-book,.choice{display:grid;grid-template-columns:88px 1fr;gap:1rem;padding:1rem 0;
      border-bottom:1px solid rgba(201,168,76,.14);color:inherit}
    .series-covers{display:flex;gap:.6rem;align-items:flex-end;flex-wrap:wrap;margin:1rem 0}
    .series-covers img{width:72px;border:1px solid rgba(201,168,76,.2)}
    .series-covers img.lead{width:120px}
    .signup{border:1px solid rgba(201,168,76,.22);padding:1.2rem;margin:2rem 0;background:#131316}
    .signup-consent,.signup-kicker{color:#cfc9bc;font-size:.9rem}
    .sticky-buy{position:fixed;left:0;right:0;bottom:0;z-index:900;background:rgba(10,10,10,.96);
      border-top:1px solid rgba(201,168,76,.28);padding:.55rem 1rem;display:flex;justify-content:center}
    .sticky-buy[hidden]{display:none} body.has-sticky-buy{padding-bottom:4.2rem}
    .promo{display:none;background:#1a1a1a;border-bottom:1px solid rgba(201,168,76,.28);padding:.7rem 1rem;text-align:center}
    .promo:not([hidden]){display:block}
    .links-list{display:grid;gap:.8rem;margin:1.2rem 0}
    .links-list a{display:block;border:1px solid rgba(201,168,76,.28);padding:1rem 1.1rem;color:var(--off-white)}
    .footer{text-align:center;padding:3rem 1.4rem;border-top:1px solid rgba(201,168,76,.14);margin-top:2rem}
    .footer-name{letter-spacing:.2em;text-transform:uppercase;color:var(--gold);margin:0 0 1rem}
    .footer-nav{display:flex;flex-wrap:wrap;justify-content:center;gap:.55rem 1.15rem;margin:0 0 1rem}
    .footer-nav a{font-size:.68rem;letter-spacing:.16em;text-transform:uppercase;color:#9a9488}
    .footer-copy,.footer-mature,.footer-social{color:#9a9488;font-size:.8rem}
    @media(max-width:720px){.book-layout{grid-template-columns:1fr}.book-layout img.cover{max-width:160px; max-height:240px; object-fit:cover}}
"""


def age_gate_html(destination):
    return f'''  <div class="age-gate" id="ageGate">
    <div class="age-gate-box">
      <h2 id="ageGateTitle">Age Verification</h2>
      <p>This site contains mature content intended for adults only. By continuing, you confirm that you are at least 18 years of age.</p>
      <p class="age-dest" id="ageGateDest">You are opening: {esc(destination)}</p>
      <div class="age-gate-buttons">
        <button class="btn-enter" type="button" onclick="enterSite()">I Am 18+</button>
        <button class="btn-leave" type="button" onclick="leaveSite()">Leave</button>
      </div>
    </div>
  </div>'''


def promo_html(data, slug=None):
    promo = data.get("promotion")
    if not promo:
        return '<div class="promo" data-promo hidden></div>'
    if slug and promo.get("slug") and promo.get("slug") != slug:
        return '<div class="promo" data-promo hidden></div>'
    label = esc(promo.get("label") or "Limited Amazon offer")
    book = by_slug(data).get(promo.get("slug") or "")
    href = amazon(data, book) if book else "#"
    return (f'<div class="promo" data-promo hidden><a href="{href}" target="_blank" rel="noopener" '
            f'data-book="{esc(promo.get("slug") or "")}" data-placement="promo">{label}</a></div>')


def prefix_urls(html, prefix):
    if not prefix:
        return html

    def repl(match):
        attr, url = match.group(1), match.group(2)
        if url.startswith(("http://", "https://", "mailto:", "#", "../", "/", "data:")):
            return match.group(0)
        return f'{attr}="{prefix}{url}"'

    return re.sub(r'\b(href|src)="([^"]+)"', repl, html)


def shell(data, *, title, description, canonical, image, body, destination, prefix="",
          active=None, book_slug="", extra_head="", adult=False, links_page=False,
          include_mailerlite=False, robots="index, follow"):
    adult_meta = '  <meta name="rating" content="adult">\n' if adult else ""
    mailer = mailerlite_script() + "\n" if include_mailerlite else ""
    links_attr = ' data-links-page="1"' if links_page else ""
    book_attr = f' data-book="{esc(book_slug)}"' if book_slug else ""
    nav = prefix_urls(nav_html(active=active), prefix)
    footer = prefix_urls(footer_html(), prefix)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="author" content="{AUTHOR}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{image}">
  <meta property="og:site_name" content="{AUTHOR}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{image}">
  <meta name="robots" content="{robots}">
{adult_meta}  <link rel="canonical" href="{canonical}">
  <link rel="icon" type="image/x-icon" href="{prefix}assets/images/Logo/SMG_favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Cormorant+Garamond:ital,wght@0,500;0,600&display=swap" rel="stylesheet">
  <style>{PAGE_CSS}</style>
  {extra_head}
</head>
<body data-destination="{esc(destination)}"{book_attr}{links_attr}>
{age_gate_html(destination)}
{promo_html(data, book_slug or None)}
{nav}
{body}
{footer}
  <script>window.SMG = {js_config(data)};</script>
  <script src="{prefix}assets/js/site.js"></script>
  <script defer src="/_vercel/insights/script.js"></script>
{mailer}</body>
</html>
'''


def amazon_button(data, book, placement, label=None):
    url = amazon(data, book)
    if not url:
        return ""
    text = label or (f'Read {book.get("shortTitle", book["title"])} on Amazon — {book.get("price", "")}'.strip(" —"))
    return (f'<a class="buy-btn" id="mainBuy" href="{url}" target="_blank" rel="noopener" '
            f'data-book="{esc(book["slug"])}" data-placement="{esc(placement)}">{esc(text)}</a>')


def subscription_block(data, book):
    if not subscription_on(book):
        return ""
    return f'<p class="sub-note">{esc(sub_note(data))}</p>'


def facts_row(book):
    bits = []
    pairing = pairing_of(book)
    if pairing:
        bits.append(pairing)
    bits.extend(tropes_of(book)[:4])
    if book.get("readTime"):
        bits.append(book["readTime"] + " read")
    if book.get("series"):
        bits.append(book["series"].get("label") or book["series"]["name"])
    else:
        bits.append("Standalone")
    if not bits:
        return ""
    return "<ul class=\"facts\">" + "".join(f"<li>{esc(x)}</li>" for x in bits) + "</ul>"


def excerpt_block(data, book, placement="excerpt"):
    paras = book.get("excerpt") or []
    if not paras:
        return ""
    note = book.get("excerptNote") or "A short sample from the beginning of the story."
    body = "\n".join(f"      <p>{esc(p)}</p>" for p in paras if p.strip())
    cta = ""
    if book.get("asin"):
        cta = amazon_button(data, book, placement, f'Continue on Amazon — {book.get("price", "")}'.strip(" —"))
    return f'''    <section class="excerpt">
      <p class="sample-label">Sample excerpt</p>
      <h2>Read the opening</h2>
      <p class="muted">{esc(note)} This is a short sample, not the full book.</p>
{body}
      {f"<p>{cta}</p>" if cta else ""}
    </section>'''


def next_block(data, book, prefix=""):
    reads = next_reads(data, book)
    if not reads:
        return ""
    cards = []
    for other in reads:
        href = prefix + page(other)
        meta = "Free" if other["status"] == "free" else (other.get("price") or "")
        if other["status"] == "coming":
            meta = "Coming soon"
        cards.append(f'''      <a class="next-card" href="{href}">
        <img src="{cover(other, prefix)}" alt="{esc(other["title"])} cover" width="800" height="1280" loading="lazy">
        <div><p class="kicker">Read next</p><h3>{esc(other["title"])}</h3>
        <p class="muted">{esc(other.get("tagline", ""))}</p><p>{esc(meta)}</p></div>
      </a>''')
    return "    <section>\n      <h2>Read next</h2>\n" + "\n".join(cards) + "\n    </section>"


def series_notice(data, book, prefix=""):
    series = book.get("series")
    if not series or not book.get("seriesIndex") or book["seriesIndex"] < 2:
        return ""
    members = series_members(data, series["name"])
    first = members[0]
    return (f'<p class="notice">This is Book {book["seriesIndex"]} of {esc(series["name"])}. '
            f'Start with Book 1, <a href="{prefix}{page(first)}">{esc(first["title"])}</a>.</p>')


def buy_stack(data, book, placement):
    options = [o for o in book.get("purchaseOptions") or [] if o.get("active") and o.get("store") == "amazon"]
    if book.get("status") != "live" or not book.get("asin") or (book.get("purchaseOptions") and not options):
        return ""
    note = subscription_block(data, book)
    price = f'<p class="price-note">{esc(data.get("site", {}).get("priceNote", ""))}</p>'
    return f'<div class="cta-stack">{amazon_button(data, book, placement)}{note}{price}</div>'


def sticky_bar(data, book):
    url = amazon(data, book)
    if not url:
        return ""
    label = f'Buy on Amazon — {book.get("price", "")}'.strip(" —")
    return (f'<div class="sticky-buy" id="stickyBuy" hidden aria-hidden="true">'
            f'<a class="buy-btn" href="{url}" target="_blank" rel="noopener" data-book="{esc(book["slug"])}" '
            f'data-placement="sticky">{esc(label)}</a></div>')


def build_book_page(data, book):
    prefix = ""
    title = f'{book["title"]} by {AUTHOR}'
    desc = book.get("desc") or book.get("tagline") or title
    blurb = book.get("blurb") or [book.get("desc") or ""]
    series_html = ""
    if book.get("series"):
        series_html = (f'<p class="series-line"><a href="{series_url(data, book["series"]["name"])}">'
                       f'{esc(book["series"].get("label") or book["series"]["name"])}</a></p>')
    content_note = ""
    if book.get("contentNote"):
        content_note = f'<details class="note"><summary>Content note</summary><p>{esc(book["contentNote"])}</p></details>'
    coming = book.get("status") == "coming"
    launch = book.get("launchStatus") or ("coming" if coming else "released")
    cta = ""
    sticky = ""
    if coming or launch == "coming":
        cta = '<p><a class="buy-btn" href="index.html#newsletter">Get launch news</a></p>'
        if book.get("releaseDate"):
            cta = f'<p class="notice">Release date: {esc(book["releaseDate"])}</p>' + cta
        if book.get("arcInvite"):
            cta += (f'<p class="muted">Adult readers may volunteer for an advance copy by writing to '
                    f'<a href="mailto:{data["site"]["contactEmail"]}?subject=Seven%20Nights%20advance%20reader">'
                    f'{esc(data["site"]["contactEmail"])}</a>. Receiving a copy is free and does not require a review. '
                    f'If you later choose to review, please be honest.</p>')
    elif launch == "preorder" and book.get("asin"):
        cta = buy_stack(data, book, "preorder")
        sticky = sticky_bar(data, book)
    else:
        cta = buy_stack(data, book, "book")
        sticky = sticky_bar(data, book)
    body = f'''  <main class="wrap">
    {series_notice(data, book, prefix)}
    <div class="book-layout">
      <img class="cover" src="{cover(book)}" alt="{esc(book["title"])} by {AUTHOR} — book cover" width="800" height="1280">
      <div>
        {series_html}
        <h1>{esc(book["title"])}</h1>
        <p class="kicker">{esc(book.get("genre", ""))}</p>
        <p class="tagline">{esc(book.get("tagline", ""))}</p>
        {cta}
        {facts_row(book)}
        {content_note}
        <h2>About this story</h2>
        {"".join(f"<p>{esc(p)}</p>" for p in blurb if p)}
      </div>
    </div>
    {excerpt_block(data, book)}
    {next_block(data, book)}
    {signup_html(data, "book")}
  </main>
  {sticky}'''
    extra = ""
    if book.get("asin") and book.get("status") == "live":
        ld = {
            "@context": "https://schema.org",
            "@type": "Book",
            "name": book["title"],
            "author": {"@type": "Person", "name": AUTHOR, "url": SITE},
            "url": f"{SITE}/{page(book)}",
            "image": f"{SITE}/{cover(book)}",
            "description": book.get("desc", ""),
            "bookFormat": "https://schema.org/EBook",
            "inLanguage": "en",
            "offers": {
                "@type": "Offer",
                "price": str(book.get("price", "")).replace("$", ""),
                "priceCurrency": "USD",
                "availability": "https://schema.org/InStock",
                "url": amazon(data, book),
            },
        }
        extra = '<script type="application/ld+json">\n' + json.dumps(ld, indent=2, ensure_ascii=False) + "\n  </script>"
    return shell(
        data,
        title=title,
        description=desc,
        canonical=f"{SITE}/{page(book)}",
        image=og_image(book),
        body=body,
        destination=book["title"],
        active="The Library",
        book_slug=book["slug"],
        extra_head=extra,
        include_mailerlite=True,
    )


def build_series_page(data, card):
    members = series_members(data, card["name"])
    first = next((b for b in members if b["status"] != "coming"), members[0] if members else None)
    covers = []
    for i, b in enumerate(members):
        cls = "lead" if i == 0 else ""
        covers.append(f'<a href="{page(b)}"><img class="{cls}" src="{cover(b)}" alt="{esc(b["title"])} cover" width="800" height="1280" loading="lazy"></a>')
    planned = card.get("plannedBooks") or card.get("books") or len(members)
    rows = []
    for i in range(planned):
        if i < len(members):
            b = members[i]
            buy = ""
            if b.get("asin") and b["status"] == "live":
                buy = (f'<p><a class="buy-btn" href="{amazon(data, b)}" target="_blank" rel="noopener" '
                       f'data-book="{esc(b["slug"])}" data-placement="series">{esc("Buy on Amazon — " + b.get("price", ""))}</a></p>')
                if subscription_on(b):
                    buy += f'<p class="sub-note">{esc(sub_note(data))}</p>'
            rows.append(f'''      <article class="series-book">
        <img src="{cover(b)}" alt="{esc(b["title"])} cover" width="800" height="1280" loading="lazy">
        <div>
          <p class="kicker">Book {i + 1}</p>
          <h3><a href="{page(b)}">{esc(b["title"])}</a></h3>
          <p class="muted">{esc(b.get("desc", ""))}</p>
          {buy}
        </div>
      </article>''')
        else:
            rows.append(f'''      <article class="series-book">
        <div></div>
        <div>
          <p class="kicker">Book {i + 1}</p>
          <h3>Not yet published</h3>
          <p class="muted">No release date has been set.</p>
        </div>
      </article>''')
    box = ""
    if card.get("boxSet") and card["boxSet"].get("asin"):
        box = f'<p><a class="btn-quiet" href="https://www.amazon.com/dp/{esc(card["boxSet"]["asin"])}">Box set on Amazon</a></p>'
    hero_cta = buy_stack(data, first, "series-hero") if first else ""
    newsletter = "" if card.get("complete") else signup_html(data, "series")
    premise = "".join(f"<p>{esc(p)}</p>" for p in card.get("premise") or [card.get("desc", "")])
    tropes = ", ".join(card.get("tropes") or [])
    body = f'''  <main class="wrap">
    <p class="kicker">{esc(card.get("status", ""))}</p>
    <h1>{esc(card["name"])}</h1>
    <p class="muted">{esc(card.get("pairing", ""))}{" · " + esc(tropes) if tropes else ""}</p>
    {premise}
    <div class="series-covers">{"".join(covers)}</div>
    {hero_cta}
    {box}
    <h2>Reading order</h2>
    {"".join(rows)}
    {newsletter}
  </main>'''
    filename = card["url"]
    return filename, shell(
        data,
        title=f'{card["name"]} reading order — {AUTHOR}',
        description=card.get("desc", card["name"]),
        canonical=f"{SITE}/{filename}",
        image=f"{SITE}/assets/images/og/the-black-book-og.jpg" if card["name"] == "The Black Book" else og_image(first) if first else f"{SITE}/assets/images/og/site-og.jpg",
        body=body,
        destination=card["name"],
        active="Series",
        include_mailerlite=not card.get("complete"),
    )


def build_links_page(data):
    slugmap = by_slug(data)
    wildcat = slugmap["black-book-1-the-wildcat"]
    free = slugmap[data["featured"].get("freeStory", "the-night-shift")]
    seven = slugmap.get("seven-nights")
    items = [
        (f'go/{wildcat["slug"]}.html', "Start The Black Book", f'{wildcat["title"]} — {wildcat.get("price", "")}'),
        (page(free), "Read a free story", "No signup. The Night Shift."),
        ("gift.html", "Newsletter gift", data["site"].get("newsletterGift", "Exclusive story")),
    ]
    if seven and seven.get("status") == "coming":
        items.append((page(seven), "Seven Nights", "Coming soon — launch news"))
    items.append(("books.html", "Browse all books", "The Library"))
    lis = "\n".join(
        f'      <a href="{href}"><strong>{esc(label)}</strong><br><span class="muted">{esc(sub)}</span></a>'
        for href, label, sub in items[:5]
    )
    body = f'''  <main class="wrap">
    <p class="kicker">Samuel M. Gray</p>
    <h1>Start here</h1>
    <p class="lede">Dark erotic fiction and psychological thrillers for adults.</p>
    <p class="muted">Featured in the latest videos</p>
    <div class="links-list">
{lis}
    </div>
  </main>'''
    return shell(
        data,
        title=f"Links — {AUTHOR}",
        description="Official links for Samuel M. Gray: start The Black Book, read a free story, or join the newsletter.",
        canonical=f"{SITE}/links.html",
        image=f"{SITE}/assets/images/og/site-og.jpg",
        body=body,
        destination="Samuel M. Gray",
        links_page=True,
        include_mailerlite=False,
    )


def build_go_page(data, book):
    related = next_reads(data, book)
    related_html = ""
    if related:
        other = related[0]
        related_html = (f'<p>Next read: <a href="../{page(other)}">{esc(other["title"])}</a></p>')
    excerpt = ""
    if book.get("excerpt"):
        excerpt = f'<p class="muted">{esc(book["excerpt"][0][:280])}…</p>'
    if book["status"] == "free":
        cta = f'<p><a class="buy-btn" href="../{page(book)}">Read free — no signup</a></p>'
    elif book["status"] == "coming":
        cta = f'<p><a class="buy-btn" href="../{page(book)}">Coming soon</a></p>'
    else:
        cta = buy_stack(data, book, "social")
    body = f'''  <main class="wrap">
    <p class="kicker">From the latest videos</p>
    <div class="book-layout">
      <img class="cover" src="{cover(book, "../")}" alt="{esc(book["title"])} cover" width="800" height="1280">
      <div>
        <h1>{esc(book["title"])}</h1>
        <p class="tagline">{esc(book.get("tagline", ""))}</p>
        {cta}
        {excerpt}
        {related_html}
        <p><a href="../links.html">More links</a></p>
      </div>
    </div>
  </main>'''
    html = shell(
        data,
        title=f'{book["title"]} — {AUTHOR}',
        description=book.get("tagline") or book.get("desc", ""),
        canonical=f"{SITE}/{page(book)}",
        image=og_image(book),
        body=body,
        destination=book["title"],
        prefix="../",
        book_slug=book["slug"],
        robots="noindex, follow",
    )
    return html


def build_next_page(data, book):
    reads = next_reads(data, book)
    target = reads[0] if reads else None
    rec = ""
    if target:
        rec = f'''    <div class="book-layout">
      <img class="cover" src="{cover(target, "../")}" alt="{esc(target["title"])} cover" width="800" height="1280">
      <div>
        <p class="kicker">After {esc(book["title"])}</p>
        <h1>{esc(target["title"])}</h1>
        <p class="tagline">{esc(target.get("tagline", ""))}</p>
        {buy_stack(data, target, "backmatter") if target.get("asin") else f'<p><a class="buy-btn" href="../{page(target)}">Continue</a></p>'}
        <p><a href="../{page(target)}">Book details</a></p>
      </div>
    </div>'''
    body = f'''  <main class="wrap">
    {rec}
    {signup_html(data, "backmatter", prefix="../")}
  </main>'''
    return shell(
        data,
        title=f'What to read after {book["title"]} — {AUTHOR}',
        description=f'The next recommended book after {book["title"]}, plus the newsletter gift.',
        canonical=f"{SITE}/next/{book['slug']}.html",
        image=og_image(target or book),
        body=body,
        destination=f"After {book['title']}",
        prefix="../",
        book_slug=(target or book)["slug"],
        include_mailerlite=True,
        robots="noindex, follow",
    )


def build_gift_page(data):
    body = f'''  <main class="wrap">
    <p class="kicker">Newsletter</p>
    <h1>{esc(data["site"].get("newsletterGift", "Exclusive story"))}</h1>
    <p class="lede">An exclusive story for subscribers. The free stories on this site stay free without an email address.</p>
    {signup_html(data, "gift")}
  </main>'''
    return shell(
        data,
        title=f'Newsletter gift — {AUTHOR}',
        description="Get the exclusive subscriber story from Samuel M. Gray.",
        canonical=f"{SITE}/gift.html",
        image=f"{SITE}/assets/images/og/site-og.jpg",
        body=body,
        destination="Newsletter gift",
        include_mailerlite=True,
    )


def build_faq_page(data):
    name = sub_full(data)
    body = f'''  <main class="wrap">
    <h1>Questions about reading and buying</h1>
    <h2>What is {esc(name)}?</h2>
    <p>{esc(sub_name(data))} is Amazon’s monthly reading subscription, formerly called {esc(data["site"].get("subscriptionFormerName", "Kindle Unlimited"))}. Enrolled books can be read with the subscription. You can also buy the ebook to keep.</p>
    <h2>Can I read on my phone?</h2>
    <p>Yes. Amazon’s free Kindle app works on a phone. This site does not host the paid books.</p>
    <h2>Are the free stories the same as subscription reading?</h2>
    <p>No. The Night Shift, The Beach and The Key are free to read on this site with no signup and no subscription. Paid books are sold on Amazon and may also be included with {esc(sub_name(data))}.</p>
    <h2>Do you offer a free trial?</h2>
    <p>Amazon shows trial eligibility to the reader. This site does not promise a trial.</p>
    <h2>Are the prices final?</h2>
    <p>{esc(data["site"].get("priceNote", ""))}</p>
    <p><a href="start-here.html">Where to start</a> · <a href="books.html">The Library</a></p>
  </main>'''
    return shell(
        data,
        title=f"Reading and buying FAQ — {AUTHOR}",
        description=f"How {name} works, how to buy a single ebook, and how the free stories on this site differ.",
        canonical=f"{SITE}/faq.html",
        image=f"{SITE}/assets/images/og/site-og.jpg",
        body=body,
        destination="FAQ",
    )


def collection_books(data, coll):
    books = []
    for b in data["books"]:
        if coll.get("pairing") == "FF" and pairing_of(b) != "F/F":
            continue
        if coll.get("maxReadMinutes"):
            mins = read_minutes(b)
            if mins is None or mins >= coll["maxReadMinutes"]:
                continue
        if b["status"] == "coming":
            continue
        books.append(b)
    books.sort(key=lambda b: (0 if b.get("price") == "$0.99" or b["status"] == "free" else 1,
                              0 if b.get("seriesIndex") == 1 else 1,
                              -b.get("releaseOrder", 0)))
    return books


def build_collection_page(data, coll):
    books = collection_books(data, coll)
    if len(books) < 3:
        return None
    lead = books[0]
    cards = []
    for b in books:
        cards.append(f'''      <a class="next-card" href="{page(b)}">
        <img src="{cover(b)}" alt="{esc(b["title"])} cover" width="800" height="1280" loading="lazy">
        <div><h3>{esc(b["title"])}</h3><p class="muted">{esc(b.get("tagline", ""))}</p>
        <p>{esc("Free" if b["status"]=="free" else b.get("price",""))}{(" · " + esc(b["readTime"])) if b.get("readTime") else ""}</p></div>
      </a>''')
    intro = "".join(f"<p>{esc(p)}</p>" for p in coll.get("intro") or [])
    body = f'''  <main class="wrap">
    <h1>{esc(coll["title"])}</h1>
    {intro}
    <p class="notice">Start with this one: <a href="{page(lead)}">{esc(lead["title"])}</a></p>
    {"".join(cards)}
  </main>'''
    filename = f'{coll["slug"]}.html'
    return filename, shell(
        data,
        title=f'{coll["seoTitle"]} | {AUTHOR}',
        description=coll["seoDesc"],
        canonical=f"{SITE}/{filename}",
        image=f"{SITE}/assets/images/og/site-og.jpg",
        body=body,
        destination=coll["title"],
    )


def write_backmatter_reference(data, deploy: Path):
    lines = [
        "# Back-matter links",
        "",
        "Stable URLs for published books. These pages can change destination without reprinting a new path.",
        "",
    ]
    for b in data["books"]:
        if b["status"] == "coming":
            continue
        lines.append(f"- {b['title']}: https://www.samuelmgray.com/next/{b['slug']}")
    lines += ["", "Newsletter gift: https://www.samuelmgray.com/gift", ""]
    (deploy / "backmatter-links.txt").write_text("\n".join(lines), encoding="utf-8")
    (deploy / "tools" / "backmatter-links.txt").write_text("\n".join(lines), encoding="utf-8")
