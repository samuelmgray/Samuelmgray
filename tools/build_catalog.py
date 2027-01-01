#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_catalog.py — genererer katalogvisningene på samuelmgray.com fra books-data.json.

Genererer (skriver til repo-roten, som Vercel publiserer):
  1. books.html                — hele "The Library"-siden (hyller + filter + søk)
  2. index.html                — KUN innholdet mellom BUILD-markørene
  3. stories-*.html, start-here.html, privacy.html, sitemap.xml, llms.txt, vercel.json
  4. Felles nav/footer/SEO-chrome på boksidene

Kjøring:  python3 tools/build_catalog.py
Legg til en bok: rediger tools/books-data.json og kjør skriptet på nytt.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEPLOY = HERE.parent
DATA = HERE / "books-data.json"
sys.path.insert(0, str(HERE))
from site_chrome import (  # noqa: E402
    AMAZON_AUTHOR,
    amazon_url as chrome_amazon_url,
    apply_chrome_to_site,
    footer_html,
    nav_html,
)
from catalog_lib import (  # noqa: E402
    next_reads,
    pairing_of,
    signup_html,
    sub_full,
    sub_name,
    sub_note,
    subscription_on,
    tropes_of,
    validate,
)
from page_builders import (  # noqa: E402
    build_book_page,
    build_collection_page,
    build_faq_page,
    build_gift_page,
    build_go_page,
    build_links_page,
    build_next_page,
    build_series_page,
    collection_books,
    write_backmatter_reference,
)

MOOD_PILLS = ["power play", "dare", "escalation", "slow burn", "dark", "voyeurism", "BDSM",
              "psychological", "stranger encounter", "public setting", "masks", "deception"]
PAIRING_PILLS = ["FM", "FF", "MFM", "FMM", "MFF"]
TYPE_PILLS = ["story", "novella", "series", "free", "confession"]

SITE = "https://www.samuelmgray.com"


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def load():
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def by_slug(data):
    return {b["slug"]: b for b in data["books"]}


def cover(b):
    return f"assets/images/covers/web/{b['slug']}.jpg"


def page(b):
    return f"{b['slug']}.html"


AMAZON_QUERY = ""


def amazon(b):
    return chrome_amazon_url(b.get("asin"), AMAZON_QUERY) if b.get("asin") else None


def search_blob(b):
    parts = [b["title"], b["genre"], b.get("desc", ""), b.get("tagline", ""), " ".join(b["tags"])]
    if b.get("series"):
        parts.append(b["series"]["name"])
    return esc(" ".join(parts).lower().replace('"', ""))


# ---------------------------------------------------------------- lib cards

def ribbons(b):
    out = ""
    if b.get("new"):
        out += '<span class="ribbon ribbon-new">New</span>'
    if b.get("badge"):
        out += f'<span class="ribbon ribbon-badge">{esc(b["badge"])}</span>'
    return out


def cta_row(b):
    if b["status"] == "live":
        ku = ""
        if subscription_on(b):
            ku = f'<span class="free-story-label">{esc(sub_name(load()))}</span>'
        return (f'<a href="{amazon(b)}" target="_blank" rel="noopener" class="book-amazon-link" data-book="{esc(b["slug"])}" data-placement="card">Buy on Amazon — {b["price"]}</a>'
                f'{ku}'
                f'<a href="{page(b)}" class="book-read-link ghost">Details</a>')
    if b["status"] == "free":
        return (f'<a href="{page(b)}" class="book-read-link">Read Free</a>'
                f'<span class="free-story-label">Free · full story on this site</span>')
    return (f'<span class="coming-soon-badge">Coming Soon</span>'
            f'<a href="{page(b)}" class="book-read-link ghost">Details</a>')


def meta_line(b):
    bits = []
    if b["status"] == "free":
        bits.append("Free")
    elif b.get("price"):
        bits.append(b["price"])
    if b.get("readTime"):
        bits.append(f'{b["readTime"]} read')
    pairing = pairing_of(b)
    if pairing:
        bits.append(pairing)
    if b.get("status") == "live" and subscription_on(b):
        bits.append(sub_name(load()))
    return " · ".join(bits)


def lib_card(b):
    tags_html = "".join(f'<span class="book-tag">{esc(t)}</span>' for t in b["tags"] if t not in ("story",))
    meta = meta_line(b)
    meta_html = f'<p class="lib-meta">{esc(meta)}</p>' if meta else ""
    series_line = f'<p class="lib-series">{esc(b["series"]["label"])}</p>' if b.get("series") else ""
    return f'''      <div class="lib-card" data-tags="{esc(",".join(b["tags"]))}" data-title="{esc(b["title"].lower())}" data-order="{b["releaseOrder"]}" data-search="{search_blob(b)}">
        <a href="{page(b)}" class="lib-cover">
          <img src="{cover(b)}" alt="{esc(b['title'])} by Samuel M. Gray — book cover" width="800" height="1280" loading="lazy" decoding="async">{ribbons(b)}
        </a>
        <div class="lib-body">
          <p class="book-number">{esc(b["number"])}</p>
          <h3 class="book-title"><a href="{page(b)}">{esc(b["title"])}</a></h3>
          <p class="book-genre">{esc(b["genre"])}</p>
          {series_line}<p class="book-excerpt">&ldquo;{esc(b["tagline"])}&rdquo;</p>
          <p class="lib-desc">{esc(b["desc"])}</p>
          {meta_html}<div class="book-tags">{tags_html}</div>
          <div class="lib-cta-row">{cta_row(b)}</div>
        </div>
      </div>'''


def series_card(sc):
    return f'''      <a class="series-shelf-card lib-filterable" href="{sc["url"]}" data-tags="{esc(",".join(sc["tags"]))}" data-title="{esc(sc["name"].lower())}" data-order="0" data-search="{esc((sc["name"] + " " + sc["desc"] + " " + " ".join(sc["tags"])).lower())}">
        <img src="{sc["cover"]}" alt="{esc(sc["name"])} — series" width="800" height="1280" loading="lazy" decoding="async">
        <div class="series-shelf-body">
          <p class="book-number">{sc["books"]}-book series</p>
          <h3 class="book-title">{esc(sc["name"])}</h3>
          <p class="series-status">{esc(sc["status"])}</p>
          <p class="lib-desc">{esc(sc["desc"])}</p>
          <span class="series-cta">Series &amp; reading order &rarr;</span>
        </div>
      </a>'''


def start_card(b, kicker):
    meta = meta_line(b)
    return f'''      <a class="start-card" href="{page(b)}">
        <img src="{cover(b)}" alt="{esc(b['title'])} — book cover" width="800" height="1280" loading="lazy" decoding="async">
        <div class="start-card-body">
          <p class="start-kicker">{esc(kicker)}</p>
          <h3>{esc(b["title"])}</h3>
          <p class="start-tag">&ldquo;{esc(b["tagline"])}&rdquo;</p>
          <span class="start-meta">{esc(meta)}</span>
        </div>
      </a>'''


START_KICKERS = {
    "the-night-shift": "Start free — a full novella",
    "the-bus-ride": "The one that started it all",
    "black-book-1-the-wildcat": "The series opener",
}


def pills(group, values):
    return "\n        ".join(
        f'<button class="tag-pill" data-group="{group}" data-tag="{esc(v)}" onclick="toggleTag(this)">{esc(v)}</button>'
        for v in values
    )


# ---------------------------------------------------------------- books.html

def build_books_html(data):
    books = data["books"]
    live = [b for b in books if b["status"] == "live"]
    free = [b for b in books if b["status"] == "free"]
    coming = [b for b in books if b["status"] == "coming"]
    live.sort(key=lambda b: -b["releaseOrder"])
    coming.sort(key=lambda b: b["releaseOrder"])
    slugmap = by_slug(data)

    lib_schema = build_library_schema(data)
    start_html = "\n".join(start_card(slugmap[s], START_KICKERS.get(s, "Start here")) for s in data["startHere"])
    series_html = "\n".join(series_card(sc) for sc in data["seriesCards"])
    stories_html = "\n".join(lib_card(b) for b in live)
    free_html = "\n".join(lib_card(b) for b in free)
    coming_html = "\n".join(lib_card(b) for b in coming)
    # Hele Coming Soon-seksjonen utelates når ingen bøker er ventende,
    # ellers står overskriften igjen over et tomt grid.
    coming_section = f'''  <section class="shelf" id="shelf-coming">
    <div class="shelf-head">
      <p class="section-label">On the horizon</p>
      <h2>Coming Soon</h2>
      <div class="shelf-divider"></div>
    </div>
    <div class="books-page-grid">
{coming_html}
    </div>
  </section>''' if coming else ""
    n_titles = len(live) + len(free) + len(coming)

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>The Library — All Works by Samuel M. Gray</title>
  <meta name="description" content="Browse the full library of stories and novellas by Samuel M. Gray. Dark, psychological erotic fiction — find your next story by mood, pairing, or series.">
  <meta name="author" content="Samuel M. Gray">
  <meta property="og:title" content="The Library — All Works by Samuel M. Gray">
  <meta property="og:description" content="Find your next story by mood, pairing, or series. Dark, psychological erotic fiction.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{SITE}/books.html">
  <meta property="og:image" content="{SITE}/assets/images/og/site-og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="The Library — All Works by Samuel M. Gray">
  <meta name="twitter:description" content="Browse all stories by Samuel M. Gray. Dark, psychological erotic fiction.">
  <meta name="twitter:image" content="{SITE}/assets/images/og/site-og.jpg">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{SITE}/books.html">
  <link rel="icon" type="image/x-icon" href="assets/images/Logo/SMG_favicon.ico">
  <link rel="apple-touch-icon" href="assets/images/Logo/SMG_logo_transparent.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">
{lib_schema}
  <style>
    *, *::before, *::after {{ margin: 0; padding: 0; box-sizing: border-box; }}

    :root {{
      --black: #0a0a0a;
      --anthracite: #1a1a1a;
      --dark-gray: #2a2a2a;
      --mid-gray: #888888;
      --off-white: #e8e4de;
      --gold: #c9a961;
      --gold-dark: #a08860;
      --serif: 'EB Garamond', Georgia, 'Times New Roman', serif;
      --display: 'Cormorant Garamond', 'EB Garamond', Georgia, serif;
    }}

    html {{ scroll-behavior: smooth; font-size: 18px; }}

    body {{
      font-family: var(--serif);
      background: var(--black);
      color: var(--off-white);
      line-height: 1.7;
      overflow-x: hidden;
      -webkit-font-smoothing: antialiased;
    }}

    body::after {{
      content: '';
      position: fixed; inset: 0; z-index: 9999; pointer-events: none; opacity: 0.03;
      background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    }}

    a {{ color: var(--gold); text-decoration: none; transition: color 0.3s ease; }}
    a:hover {{ color: var(--off-white); }}
    ::selection {{ background: var(--gold-dark); color: var(--off-white); }}

    /* ===== NAV ===== */
    .nav {{
      position: fixed; top: 0; left: 0; right: 0; z-index: 1000;
      display: flex; align-items: center; justify-content: space-between;
      padding: 1rem 2.5rem;
      background: rgba(10, 10, 10, 0.92);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid rgba(160, 136, 96, 0.08);
    }}
    .nav-logo {{ display: flex; align-items: center; text-decoration: none; }}
    .nav-logo-img {{ height: 32px; width: auto; transition: opacity 0.3s ease; }}
    .nav-logo-img:hover {{ opacity: 0.8; }}
    .nav-links {{ display: flex; gap: 2rem; }}
    .nav-links a {{ font-size: 0.72rem; letter-spacing: 0.2em; text-transform: uppercase; color: var(--mid-gray); }}
    .nav-links a:hover {{ color: var(--off-white); }}
    .nav-links a.active {{ color: var(--gold); }}
    .hamburger {{ display: none; flex-direction: column; gap: 5px; background: none; border: none; cursor: pointer; padding: 4px; }}
    .hamburger span {{ width: 22px; height: 1px; background: var(--off-white); }}

    /* ===== PAGE HEADER ===== */
    .page-header {{ padding: 8rem 2.5rem 2rem; text-align: center; }}
    .page-header .section-label {{
      font-size: 0.62rem; letter-spacing: 0.35em; text-transform: uppercase;
      color: var(--gold-dark); margin-bottom: 0.8rem;
    }}
    .page-header h1 {{
      font-family: var(--display); font-size: 2.8rem; font-weight: 500;
      color: var(--off-white); letter-spacing: 0.02em;
      text-shadow: 0 0 40px rgba(201, 169, 97, 0.1);
    }}
    .page-header .library-sub {{
      color: var(--mid-gray); font-style: italic; margin-top: 0.8rem; font-size: 0.95rem;
    }}
    .section-divider {{ width: 40px; height: 1px; background: var(--gold-dark); margin: 1rem auto 0; }}

    /* ===== CONTROLS ===== */
    .library-controls {{ max-width: 1000px; margin: 0 auto; padding: 1rem 2rem 0.5rem; }}
    .control-row {{ display: flex; gap: 0.8rem; justify-content: center; flex-wrap: wrap; margin-bottom: 1.2rem; }}
    #libSearch {{
      font-family: var(--serif); font-size: 0.9rem; padding: 0.6rem 1.1rem;
      background: var(--anthracite); border: 1px solid rgba(160, 136, 96, 0.25);
      color: var(--off-white); outline: none; width: min(340px, 100%);
      transition: border-color 0.3s ease;
    }}
    #libSearch::placeholder {{ color: var(--mid-gray); font-style: italic; }}
    #libSearch:focus {{ border-color: var(--gold-dark); }}
    #libSort {{
      font-family: var(--serif); font-size: 0.8rem; padding: 0.6rem 0.9rem;
      background: var(--anthracite); border: 1px solid rgba(160, 136, 96, 0.25);
      color: var(--mid-gray); outline: none; cursor: pointer;
    }}
    .filter-group {{ display: flex; align-items: baseline; gap: 0.5rem; flex-wrap: wrap; justify-content: center; margin-bottom: 0.7rem; }}
    .filter-label {{
      font-size: 0.6rem; letter-spacing: 0.25em; text-transform: uppercase;
      color: var(--gold-dark); min-width: 4.2rem; text-align: right;
    }}
    .tag-pill {{
      font-family: var(--serif); font-size: 0.65rem; letter-spacing: 0.15em; text-transform: uppercase;
      padding: 0.35rem 0.9rem; background: transparent; border: 1px solid var(--dark-gray);
      color: var(--mid-gray); cursor: pointer; transition: all 0.3s ease;
    }}
    .tag-pill:hover {{ border-color: var(--gold-dark); color: var(--gold-dark); }}
    .tag-pill.active {{ border-color: var(--gold); color: var(--gold); background: rgba(201, 169, 97, 0.08); }}
    .filter-status {{
      display: flex; justify-content: center; align-items: center; gap: 1.2rem;
      margin-top: 0.8rem; font-size: 0.75rem; color: var(--mid-gray);
    }}
    #libReset {{
      font-family: var(--serif); font-size: 0.65rem; letter-spacing: 0.15em; text-transform: uppercase;
      background: none; border: none; color: var(--gold-dark); cursor: pointer; display: none;
    }}
    #libReset:hover {{ color: var(--gold); }}
    #libReset.show {{ display: inline; }}

    /* ===== SHELVES ===== */
    .shelf {{ max-width: 1200px; margin: 0 auto; padding: 2rem 2.5rem 1rem; }}
    .shelf-head {{ margin-bottom: 1.4rem; }}
    .shelf-head .section-label {{
      font-size: 0.62rem; letter-spacing: 0.35em; text-transform: uppercase;
      color: var(--gold-dark); margin-bottom: 0.3rem;
    }}
    .shelf-head h2 {{
      font-family: var(--display); font-size: 1.7rem; font-weight: 500;
      letter-spacing: 0.06em; text-transform: uppercase; color: var(--off-white);
    }}
    .shelf-head .shelf-divider {{ width: 40px; height: 1px; background: var(--gold-dark); margin-top: 0.7rem; }}

    /* start here */
    .start-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5rem; }}
    .start-card {{
      display: flex; gap: 1.1rem; background: var(--anthracite);
      border: 1px solid rgba(160, 136, 96, 0.12); padding: 1.1rem;
      transition: all 0.4s ease; align-items: center;
    }}
    .start-card:hover {{ border-color: rgba(160, 136, 96, 0.35); transform: translateY(-3px); }}
    .start-card img {{ width: 88px; height: auto; display: block; border: 1px solid var(--dark-gray); flex-shrink: 0; }}
    .start-kicker {{ font-size: 0.58rem; letter-spacing: 0.22em; text-transform: uppercase; color: var(--gold); margin-bottom: 0.25rem; }}
    .start-card h3 {{ font-family: var(--display); font-size: 1.25rem; font-weight: 600; color: var(--off-white); line-height: 1.2; }}
    .start-tag {{ font-size: 0.78rem; color: var(--mid-gray); font-style: italic; line-height: 1.45; margin-top: 0.25rem; }}
    .start-meta {{ display: block; font-size: 0.65rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--gold-dark); margin-top: 0.4rem; }}

    /* series shelf */
    .series-shelf-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5rem; }}
    .series-shelf-card {{
      display: flex; gap: 1.2rem; background: var(--anthracite);
      border: 1px solid rgba(160, 136, 96, 0.12); padding: 1.2rem;
      transition: all 0.4s ease;
    }}
    .series-shelf-card:hover {{ border-color: rgba(160, 136, 96, 0.4); transform: translateY(-3px); color: var(--off-white); }}
    .series-shelf-card img {{ width: 110px; height: auto; align-self: flex-start; display: block; border: 1px solid var(--dark-gray); flex-shrink: 0; }}
    .series-shelf-body .book-title {{ font-size: 1.3rem; margin-bottom: 0.2rem; }}
    .series-status {{ font-size: 0.62rem; letter-spacing: 0.18em; text-transform: uppercase; color: var(--gold); margin-bottom: 0.5rem; }}
    .series-cta {{ display: inline-block; margin-top: 0.5rem; font-size: 0.65rem; letter-spacing: 0.18em; text-transform: uppercase; color: var(--gold-dark); }}
    .series-shelf-card:hover .series-cta {{ color: var(--gold); }}

    /* book grid */
    .books-page-grid {{
      display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 2rem;
    }}
    .lib-card {{
      background: var(--anthracite); border: 1px solid rgba(160, 136, 96, 0.1);
      transition: all 0.4s ease; position: relative; overflow: hidden;
      display: flex; flex-direction: column;
    }}
    .lib-card::before {{
      content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
      background: linear-gradient(to right, transparent, var(--gold), transparent);
      opacity: 0; transition: opacity 0.4s ease; z-index: 1;
    }}
    .lib-card:hover {{ border-color: rgba(160, 136, 96, 0.3); transform: translateY(-4px); box-shadow: 0 12px 40px rgba(0, 0, 0, 0.4); }}
    .lib-card:hover::before {{ opacity: 1; }}
    .lib-cover {{ display: block; position: relative; overflow: hidden; }}
    .lib-cover img {{ width: 100%; height: auto; display: block; transition: transform 0.6s ease; }}
    .lib-card:hover .lib-cover img {{ transform: scale(1.03); }}
    .lib-cover::after {{
      content: ''; position: absolute; bottom: 0; left: 0; right: 0; height: 60px;
      background: linear-gradient(to bottom, transparent, var(--anthracite));
    }}
    .ribbon {{
      position: absolute; top: 0.8rem; left: 0; z-index: 2;
      font-size: 0.58rem; letter-spacing: 0.22em; text-transform: uppercase;
      padding: 0.28rem 0.8rem 0.28rem 0.9rem;
    }}
    .ribbon-new {{ background: var(--gold); color: var(--black); }}
    .ribbon-badge {{ background: rgba(10,10,10,0.85); color: var(--gold); border: 1px solid var(--gold-dark); border-left: none; top: 2.6rem; }}
    .lib-body {{ padding: 1.5rem; display: flex; flex-direction: column; flex: 1; }}
    .book-number {{ font-size: 0.65rem; letter-spacing: 0.3em; text-transform: uppercase; color: var(--gold-dark); margin-bottom: 0.6rem; }}
    .book-title {{ font-family: var(--display); font-size: 1.5rem; font-weight: 600; color: var(--off-white); margin-bottom: 0.4rem; line-height: 1.25; }}
    .book-title a {{ color: inherit; }}
    .book-genre {{ font-size: 0.7rem; letter-spacing: 0.15em; text-transform: uppercase; color: var(--gold); margin-bottom: 0.6rem; }}
    .lib-series {{ font-size: 0.68rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--mid-gray); margin-bottom: 0.5rem; }}
    .book-excerpt {{ font-size: 0.85rem; color: var(--mid-gray); font-style: italic; line-height: 1.6; margin-bottom: 0.7rem; }}
    .lib-desc {{ font-size: 0.8rem; color: var(--mid-gray); line-height: 1.6; margin-bottom: 0.8rem; }}
    .lib-meta {{ font-size: 0.68rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--gold-dark); margin-bottom: 0.8rem; }}
    .book-tags {{ display: flex; flex-wrap: wrap; gap: 0.3rem; margin-bottom: 1rem; }}
    .book-tag {{
      font-size: 0.55rem; letter-spacing: 0.12em; text-transform: uppercase;
      padding: 0.2rem 0.5rem; background: rgba(160, 136, 96, 0.06);
      border: 1px solid rgba(160, 136, 96, 0.15); color: var(--gold-dark);
    }}
    .lib-cta-row {{ margin-top: auto; display: flex; flex-wrap: wrap; gap: 0.6rem; align-items: center; }}
    .book-amazon-link {{
      display: inline-block; padding: 0.45rem 1.2rem; font-size: 0.72rem;
      letter-spacing: 0.13em; text-transform: uppercase; font-family: var(--serif);
      color: var(--black); background: var(--gold); text-decoration: none;
      transition: background 0.3s ease;
    }}
    .book-amazon-link:hover {{ background: var(--gold-dark); color: var(--black); }}
    .book-read-link {{
      display: inline-block; padding: 0.45rem 1.2rem; font-size: 0.72rem;
      letter-spacing: 0.13em; text-transform: uppercase; font-family: var(--serif);
      color: var(--black); background: var(--gold); text-decoration: none;
      transition: all 0.3s ease;
    }}
    .book-read-link:hover {{ background: var(--gold-dark); color: var(--black); }}
    .book-read-link.ghost {{ background: transparent; border: 1px solid var(--gold-dark); color: var(--gold); }}
    .book-read-link.ghost:hover {{ background: var(--gold); color: var(--black); }}
    .coming-soon-badge {{
      display: inline-block; padding: 0.3rem 0.9rem; font-size: 0.65rem;
      letter-spacing: 0.2em; text-transform: uppercase; font-family: var(--serif);
      color: var(--mid-gray); border: 1px solid var(--dark-gray); background: transparent;
    }}
    .free-story-label {{
      display: block; width: 100%; font-size: 0.62rem; letter-spacing: 0.15em;
      text-transform: uppercase; font-family: var(--serif); color: var(--gold); margin-top: 0.2rem;
    }}

    .no-results {{
      display: none; text-align: center; color: var(--mid-gray); font-style: italic;
      padding: 3rem 2rem;
    }}
    .no-results.show {{ display: block; }}

    /* ===== FOOTER ===== */
    .footer {{ text-align: center; padding: 3rem 2rem; border-top: 1px solid rgba(160, 136, 96, 0.08); margin-top: 3rem; }}
    .footer-name {{ font-size: 1rem; font-weight: 500; color: var(--off-white); margin-bottom: 0.5rem; }}
    .footer-copy, .footer-mature {{ font-size: 0.7rem; color: var(--mid-gray); margin-bottom: 0.3rem; }}
    .footer-nav {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 0.55rem 1.15rem; margin: 0 0 1rem; }}
    .footer-nav a {{ font-size: 0.68rem; letter-spacing: 0.16em; text-transform: uppercase; color: var(--mid-gray); }}
    .footer-social {{ font-size: 0.78rem; color: var(--mid-gray); margin: 0 0 0.6rem; }}
    .back-link {{
      display: inline-block; margin-top: 1rem; font-size: 0.7rem; letter-spacing: 0.2em;
      text-transform: uppercase; color: var(--gold-dark);
    }}
    .back-link:hover {{ color: var(--gold); }}

    /* ===== MOBILE ===== */
    @media (max-width: 900px) {{
      .start-grid, .series-shelf-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 768px) {{
      .nav {{ padding: 0.8rem 1.2rem; }}
      .nav-links {{
        position: fixed; top: 0; right: -280px; width: 280px; height: 100vh;
        background: var(--black); flex-direction: column;
        padding: 5rem 2rem 2rem; gap: 1.5rem; transition: right 0.3s ease;
        border-left: 1px solid rgba(160, 136, 96, 0.1);
      }}
      .nav-links.open {{ right: 0; }}
      .hamburger {{ display: flex; }}
      .page-header {{ padding: 6rem 1.5rem 1.5rem; }}
      .library-controls {{ padding: 0.5rem 1.2rem 0; }}
      .filter-label {{ min-width: 0; text-align: left; width: 100%; }}
      .shelf {{ padding: 1.5rem 1.5rem 0.5rem; }}
      .books-page-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>

  <!-- ===== NAV ===== -->
{nav_html(active="The Library")}

  <!-- ===== PAGE HEADER ===== -->
  <div class="page-header">
    <p class="section-label">The Collection</p>
    <h1>The Library</h1>
    <div class="section-divider"></div>
    <p class="library-sub">{n_titles} stories and novellas. What are you in the mood for tonight?</p>
  </div>

  <!-- ===== CONTROLS ===== -->
  <div class="library-controls">
    <div class="control-row">
      <input type="search" id="libSearch" placeholder="Search titles, moods, descriptions&hellip;" oninput="applyFilter()">
      <select id="libSort" onchange="applySort()">
        <option value="default">Sort: Featured</option>
        <option value="newest">Sort: Newest first</option>
        <option value="az">Sort: A&ndash;Z</option>
      </select>
    </div>
    <div class="filter-group"><span class="filter-label">Mood</span>
        {pills("mood", MOOD_PILLS)}
    </div>
    <div class="filter-group"><span class="filter-label">Pairing</span>
        {pills("pairing", PAIRING_PILLS)}
    </div>
    <div class="filter-group"><span class="filter-label">Type</span>
        {pills("type", TYPE_PILLS)}
    </div>
    <div class="filter-status">
      <span id="libCount"></span>
      <button id="libReset" onclick="resetFilters()">&times; Reset filters</button>
    </div>
  </div>

  <!-- ===== START HERE ===== -->
  <section class="shelf" id="shelf-start">
    <div class="shelf-head">
      <p class="section-label">New to Gray?</p>
      <h2>Start Here</h2>
      <div class="shelf-divider"></div>
    </div>
    <div class="start-grid">
{start_html}
    </div>
  </section>

  <!-- ===== THE SERIES ===== -->
  <section class="shelf" id="shelf-series">
    <div class="shelf-head">
      <p class="section-label">Reading order matters</p>
      <h2>The Series</h2>
      <div class="shelf-divider"></div>
    </div>
    <div class="series-shelf-grid">
{series_html}
    </div>
  </section>

  <!-- ===== STORIES ===== -->
  <section class="shelf" id="shelf-stories">
    <div class="shelf-head">
      <p class="section-label">Newest first</p>
      <h2>Stories &amp; Novellas</h2>
      <div class="shelf-divider"></div>
    </div>
    <div class="books-page-grid">
{stories_html}
    </div>
  </section>

  <!-- ===== FREE ===== -->
  <section class="shelf" id="shelf-free">
    <div class="shelf-head">
      <p class="section-label">No signup. No price.</p>
      <h2>Free Stories</h2>
      <div class="shelf-divider"></div>
    </div>
    <div class="books-page-grid">
{free_html}
    </div>
  </section>

  <!-- ===== COMING SOON ===== -->
{coming_section}

  <p class="no-results" id="noResults">Nothing matches that mood &mdash; yet. Try fewer filters, or <a href="index.html#confessions">confess what you're looking for</a>.</p>

  <!-- ===== FOOTER ===== -->
{footer_html()}

  <script>
    function toggleMenu() {{
      document.getElementById('navLinks').classList.toggle('open');
    }}

    // --- Filter state: within a group = OR, between groups = AND ---
    var active = {{ mood: [], pairing: [], type: [] }};

    function toggleTag(btn) {{
      var group = btn.getAttribute('data-group');
      var tag = btn.getAttribute('data-tag');
      var idx = active[group].indexOf(tag);
      if (idx === -1) {{ active[group].push(tag); btn.classList.add('active'); }}
      else {{ active[group].splice(idx, 1); btn.classList.remove('active'); }}
      applyFilter();
    }}

    function resetFilters() {{
      active = {{ mood: [], pairing: [], type: [] }};
      document.querySelectorAll('.tag-pill').forEach(function(p) {{ p.classList.remove('active'); }});
      document.getElementById('libSearch').value = '';
      applyFilter();
    }}

    function anyActive() {{
      return active.mood.length || active.pairing.length || active.type.length ||
             document.getElementById('libSearch').value.trim().length;
    }}

    function cardMatches(el) {{
      var tags = (el.getAttribute('data-tags') || '').split(',');
      var groups = ['mood', 'pairing', 'type'];
      for (var i = 0; i < groups.length; i++) {{
        var sel = active[groups[i]];
        if (sel.length && !sel.some(function(t) {{ return tags.indexOf(t) !== -1; }})) return false;
      }}
      var q = document.getElementById('libSearch').value.trim().toLowerCase();
      if (q && (el.getAttribute('data-search') || '').indexOf(q) === -1) return false;
      return true;
    }}

    function applyFilter() {{
      var filtering = anyActive();
      var visible = 0;
      var cards = document.querySelectorAll('.lib-card, .series-shelf-card');
      var total = document.querySelectorAll('.lib-card').length;

      cards.forEach(function(el) {{
        var show = !filtering || cardMatches(el);
        el.style.display = show ? '' : 'none';
        if (show && el.classList.contains('lib-card')) visible++;
      }});

      // Start Here is curated (duplicates) — hide while filtering
      var startShelf = document.getElementById('shelf-start');
      startShelf.style.display = filtering ? 'none' : '';

      // Hide shelves with no visible cards
      ['shelf-series', 'shelf-stories', 'shelf-free', 'shelf-coming'].forEach(function(id) {{
        var shelf = document.getElementById(id);
        if (!shelf) return;  // seksjonen utelates når den er tom (f.eks. Coming Soon)
        var any = Array.prototype.some.call(
          shelf.querySelectorAll('.lib-card, .series-shelf-card'),
          function(el) {{ return el.style.display !== 'none'; }}
        );
        shelf.style.display = any ? '' : 'none';
      }});

      document.getElementById('libCount').textContent =
        filtering ? 'Showing ' + visible + ' of ' + total + ' titles' : total + ' titles in the library';
      document.getElementById('libReset').classList.toggle('show', !!filtering);
      document.getElementById('noResults').classList.toggle('show', filtering && visible === 0);
    }}

    // --- Sort (within each shelf grid, via flex/grid order) ---
    function applySort() {{
      var mode = document.getElementById('libSort').value;
      document.querySelectorAll('.books-page-grid').forEach(function(grid) {{
        var cards = Array.prototype.slice.call(grid.querySelectorAll('.lib-card'));
        if (mode === 'default') {{
          cards.forEach(function(c) {{ c.style.order = ''; }});
          return;
        }}
        var sorted = cards.slice().sort(function(a, b) {{
          if (mode === 'az') {{
            return a.getAttribute('data-title') < b.getAttribute('data-title') ? -1 : 1;
          }}
          return parseInt(b.getAttribute('data-order'), 10) - parseInt(a.getAttribute('data-order'), 10);
        }});
        sorted.forEach(function(c, i) {{ c.style.order = i; }});
      }});
    }}

    // --- Dyplenking fra mood-dørene på forsiden: books.html?mood=dare,escalation ---
    // Innen mood-gruppen er logikken OR, så flere tagger gir nøyaktig samme
    // utvalg som antallet døren lovet.
    (function initFromUrl() {{
      var q = new URLSearchParams(location.search).get('mood');
      if (!q) return;
      q.split(',').forEach(function (raw) {{
        var tag = raw.replace(/\\+/g, ' ').trim();
        if (!tag || active.mood.indexOf(tag) !== -1) return;
        active.mood.push(tag);
        var pill = document.querySelector('.tag-pill[data-group="mood"][data-tag="' + tag + '"]');
        if (pill) pill.classList.add('active');
      }});
      if (active.mood.length) {{
        applyFilter();
        var anchor = document.getElementById('libCount');
        if (anchor) anchor.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
      }}
    }})();

    applyFilter();
  </script>
</body>
</html>
'''


# ---------------------------------------------------------------- index parts

WORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
         "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen",
         "Eighteen", "Nineteen", "Twenty"]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


TENS = {20: "Twenty", 30: "Thirty", 40: "Forty", 50: "Fifty",
        60: "Sixty", 70: "Seventy", 80: "Eighty", 90: "Ninety"}


def word(n):
    """Tallord opp til 99 — katalogen leses som prosa, ikke som en tabell."""
    if n < len(WORDS):
        return WORDS[n]
    if n < 100:
        tens, ones = divmod(n, 10)
        base = TENS[tens * 10]
        return base if ones == 0 else f"{base}-{WORDS[ones].lower()}"
    return str(n)


def published(data):
    """Bøker leseren faktisk kan få tak i nå — teller ikke 'coming soon'."""
    return [b for b in data["books"] if b["status"] != "coming"]


def newest_live(data):
    live = [b for b in data["books"] if b["status"] == "live"]
    return max(live, key=lambda b: b["releaseOrder"]) if live else None


def build_hero_copy(data):
    slugmap = by_slug(data)
    featured = data["featured"]
    main = slugmap[featured["main"]]
    free = slugmap[featured.get("freeStory", "the-night-shift")]
    standalone = slugmap[featured.get("standalone", "flight-sk4481")]
    series_mode = featured.get("heroMode") == "series"
    heading = "Start The Black Book" if series_mode else esc(main.get("shortTitle", main["title"]))
    sub = ("A complete five-book series." if series_mode
           else esc(main.get("tagline", "")))
    primary = ""
    if main.get("asin") and main["status"] == "live":
        primary = (f'<a class="btn" href="{amazon(main)}" target="_blank" rel="noopener" '
                   f'data-book="{esc(main["slug"])}" data-placement="hero">'
                   f'Read {esc(main.get("shortTitle", main["title"]))} on Amazon — {esc(main.get("price", ""))}</a>')
    elif main["status"] == "coming":
        primary = f'<a class="btn" href="{page(main)}">Seven Nights — coming soon</a>'
    subline = f'<p class="hero-subnote">{esc(sub_note(data))}</p>' if subscription_on(main) else ""
    return f'''        <div>
          <p class="eyebrow hero-eyebrow">Dark erotic fiction and psychological thrillers for adults.</p>
          <h1>{heading}</h1>
          <p class="hero-tagline">The darkest labyrinths of the human psyche. {sub}</p>
          <div class="hero-ctas">
            {primary}
            <a class="btn btn-quiet" href="{page(free)}">Read a free story — no signup</a>
          </div>
          {subline}
          <p class="hero-alt">Want one standalone story? <a href="{page(standalone)}">{esc(standalone["title"])}</a> is {esc(standalone.get("price", ""))}. Or see <a href="start-here.html">where to start</a>.</p>
        </div>'''


def build_hero_book(data):
    """Homepage hero offer. Series mode shows The Black Book with The Wildcat largest."""
    slugmap = by_slug(data)
    featured = data["featured"]
    b = slugmap[featured["main"]]
    series_mode = featured.get("heroMode") == "series"
    covers = ""
    if series_mode:
        members = sorted(
            [x for x in data["books"] if x.get("series", {}).get("name") == featured.get("heroSeries", "The Black Book")],
            key=lambda x: x.get("seriesIndex") or x["releaseOrder"],
        )
        thumbs = []
        for i, m in enumerate(members):
            cls = "hero-series-cover lead" if i == 0 else "hero-series-cover"
            prio = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
            thumbs.append(
                f'<a href="{page(m)}"><img class="{cls}" src="{cover(m)}" alt="{esc(m["title"])} cover" '
                f'width="800" height="1280" {prio} decoding="async"></a>'
            )
        covers = '<div class="hero-series-covers">' + "".join(thumbs) + "</div>"
    buy = ""
    if b.get("asin"):
        buy = (f'<p class="hero-book-ctas">'
               f'<a class="btn" href="{amazon(b)}" target="_blank" rel="noopener" data-book="{esc(b["slug"])}" data-placement="hero">'
               f'Read {esc(b.get("shortTitle", b["title"]))} on Amazon'
               f'{(" — " + esc(b["price"])) if b.get("price") else ""}</a>'
               f' <a class="btn btn-quiet" href="{page(b)}">Details</a></p>')
        if subscription_on(b):
            buy += f'<p class="hero-book-line">{esc(sub_note(data))}</p>'
    return f'''        <div class="hero-book">
          <a href="{page(b)}">
            <div class="hero-book-frame">
              <img src="{cover(b)}" alt="{esc(b['title'])} by Samuel M. Gray — book cover"
                   width="800" height="1280" fetchpriority="high" decoding="async">
            </div>
            <div class="hero-book-meta">
              <span class="hero-book-label">{"Complete series" if series_mode else "Featured"}</span>
              <h2 class="hero-book-title">{esc(b.get("shortTitle", b["title"]))}</h2>
              <p class="hero-book-hook">&ldquo;{esc(b["tagline"])}&rdquo;</p>
              <p class="hero-book-line">{esc(b.get("price", ""))}{(" · " + esc(sub_name(data))) if subscription_on(b) else ""}</p>
            </div>
          </a>
          {covers}
          {buy}
        </div>'''


# Emblemer for mood-dørene. Inline SVG framfor bildefiler: skarpt i alle
# størrelser, ~1 kB hver, ingen ekstra HTTP-kall, og `currentColor` gjør at de
# arver gullfargen og kan animeres på hover. Felles tegneregler for alle seks:
# 64×64 viewBox, kun strek (ingen flate flater unntatt små aksenter),
# stroke-width 1.4, runde hjørner/ender, motivet innenfor en tenkt 40px-sirkel.
EMBLEMS = {
    # Terning på skrå — spillet som eskalerer
    "games-and-dares": '''<g transform="rotate(-12 32 32)"><rect x="18" y="18" width="28" height="28" rx="6"/>'''
        '''<circle cx="26" cy="26" r="1.9" fill="currentColor" stroke="none"/>'''
        '''<circle cx="38" cy="26" r="1.9" fill="currentColor" stroke="none"/>'''
        '''<circle cx="32" cy="32" r="1.9" fill="currentColor" stroke="none"/>'''
        '''<circle cx="26" cy="38" r="1.9" fill="currentColor" stroke="none"/>'''
        '''<circle cx="38" cy="38" r="1.9" fill="currentColor" stroke="none"/></g>''',
    # Halsbånd med O-ring — sjangerens reneste bilde på makt og overgivelse
    "power-and-surrender": '''<path d="M14 21c0 14 7.5 22 18 22s18-8 18-22"/>'''
        '''<path d="M32 43v3.5"/>'''
        '''<circle cx="32" cy="51" r="5"/>''',
    # To baner som møtes i ett punkt og skilles igjen — fremmede
    "strangers": '''<path d="M15 10c0 14 17 15 17 22s17 8 17 22"/>'''
        '''<path d="M49 10c0 14-17 15-17 22s-17 8-17 22"/>'''
        '''<circle cx="32" cy="32" r="2.4" fill="currentColor" stroke="none"/>''',
    # Øyet — å bli sett er hele poenget
    "watched": '''<path d="M11 32c7-11 14.5-16.5 21-16.5S46 21 53 32c-7 11-14.5 16.5-21 16.5S18 43 11 32z"/>'''
        '''<circle cx="32" cy="32" r="6.5"/>'''
        '''<circle cx="32" cy="32" r="2.2" fill="currentColor" stroke="none"/>''',
    # Timeglasset med rennende korn — «nothing happens for a very long time».
    # Flammemotiv ble forsøkt, men en spiss dråpeform leser som vanndråpe i
    # denne størrelsen; timeglasset bærer «slow» entydig og ulmer i gull.
    "slow-burn": '''<path d="M17 12h30M17 52h30"/>'''
        '''<path d="M20 12c0 9 12 15 12 20s-12 11-12 20"/>'''
        '''<path d="M44 12c0 9-12 15-12 20s12 11 12 20"/>'''
        '''<path d="M32 36c0 3.5 7.5 8 9 13H23c1.5-5 9-9.5 9-13z" fill="currentColor" stroke="none" opacity=".55"/>'''
        '''<path d="M32 24.5c0 2-3 3.5-3 5.5h6c0-2-3-3.5-3-5.5z" fill="currentColor" stroke="none" opacity=".8"/>''',
    # Maskeradmasken — to ansikter, ett speilbilde
    "masks-and-deception": '''<path d="M9 25c7-6 15-9 23-9s16 3 23 9c0 9-7 18-16 20-4 1-6-2-7-4-1 2-3 5-7 4C16 43 9 34 9 25z"/>'''
        '''<path d="M17 27c3-3 8.5-2.5 10.5 1.5-2.5 3-8 3-10.5-1.5z" fill="currentColor" stroke="none" opacity=".75"/>'''
        '''<path d="M47 27c-3-3-8.5-2.5-10.5 1.5 2.5 3 8 3 10.5-1.5z" fill="currentColor" stroke="none" opacity=".75"/>''',
}


def emblem_svg(slug):
    """Returnerer emblemet som inline SVG. Dekorativt, derfor aria-hidden."""
    body = EMBLEMS.get(slug)
    if not body:
        return ""
    return ('<span class="door-emblem" aria-hidden="true">'
            '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" '
            'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'
            f'{body}</svg></span>')


def build_doors(data):
    """Mood-dørene. Antallet regnes ut fra de samme taggene som sendes til
    The Library, og over HELE katalogen — inkludert 'coming soon' — fordi det
    er nøyaktig de kortene biblioteket viser for det filteret. Teller vi bare
    utgitte bøker, lover døren færre enn leseren faktisk får se."""
    books = data["books"]
    doors = []
    for d in data["doors"]:
        tags = d["tags"]
        n = sum(1 for b in books if any(t in b["tags"] for t in tags))
        # Peker på den statiske tema-siden, ikke books.html?mood=… — sistnevnte
        # filtreres i JS og blir aldri et eget søketreff.
        href = theme_page(d)
        label = f"{word(n)} {'story' if n == 1 else 'stories'}"
        doors.append(f'''            <a class="door" href="{href}">
              {emblem_svg(d["slug"])}
              <span class="door-count">{label}</span>
              <h3 class="door-name">{d["name"]}</h3>
              <p class="door-whisper">{esc(d["whisper"])}</p>
              <span class="door-arrow">Open &rarr;</span>
            </a>''')

    total = word(len(data["books"]))
    return f'''        <div class="rise">
          <p class="eyebrow">{total} stories</p>
          <h2 class="section-title">Where do you want to be taken?</h2>
          <p class="section-lede">Not a catalogue. A set of doors. Choose the appetite, not the title &mdash; each one opens on the stories that answer it.</p>
        </div>
        <div class="rise">
          <div class="doors">
{chr(10).join(doors)}
          </div>
        </div>'''


def build_shelf(data):
    """Hyllen: cover som avslører hook, tags og pris ved berøring.
    Tittel og pris ligger ALLTID synlig under coveret, aldri bak hover."""
    slugmap = by_slug(data)
    cards = []
    for s in data.get("shelf", data["newReleases"]):
        b = slugmap[s]
        # Merket skal skille et kort fra de andre. Seksjonen heter allerede
        # «Fresh Ink», så «New» på samtlige kort sier ingenting — bare et
        # reelt særtrekk (bestselger, kommende) fortjener merke.
        badge = ""
        if b.get("badge"):
            badge = f'<span class="card-badge">{esc(b["badge"])}</span>'
        elif b["status"] == "coming":
            badge = '<span class="card-badge">Coming</span>'
        elif b["status"] == "free":
            badge = '<span class="card-badge">Free</span>'

        # Tre trope-merker, valgt bort fra format-/pairing-støy der det er mulig
        skip = {"story", "novella", "series", "free", "confession"}
        tags = [t for t in b["tags"] if t not in skip][:3] or b["tags"][:3]
        tag_html = "".join(f"<i>{esc(t)}</i>" for t in tags)

        if b["status"] == "coming":
            base = "Coming soon"
            cta = "Details &rarr;"
        else:
            kind = "Free" if b["status"] == "free" else b["genre"].split("·")[0].strip()
            base = esc(kind) + (f' &middot; <b>{esc(b["price"])}</b>' if b.get("price") else "")
            cta = "Details &rarr;"

        buy = ""
        if b.get("asin") and b["status"] == "live":
            buy = (f'<p class="card-buy"><a href="{amazon(b)}" target="_blank" rel="noopener" data-book="{esc(b["slug"])}" data-placement="card">Buy on Amazon — {esc(b.get("price",""))}</a>')
            if subscription_on(b):
                buy += f'<span>{esc(sub_name(data))}</span>'
            buy += "</p>"
        cards.append(f'''          <div class="card">
            <a href="{page(b)}">
            <div class="card-frame">
              {badge}
              <img src="{cover(b)}" alt="{esc(b['title'])} — book cover" width="800" height="1280" loading="lazy" decoding="async">
              <div class="card-veil">
                <p class="card-hook">&ldquo;{esc(b["tagline"])}&rdquo;</p>
                <div class="card-tags">{tag_html}</div>
                <span class="card-go">{cta}</span>
              </div>
            </div>
            <div class="card-base">
              <h3 class="card-title">{esc(b.get("shortTitle", b["title"]))}</h3>
              <p class="card-price">{base}{(" · " + esc(pairing_of(b))) if pairing_of(b) else ""}{(" · " + esc(b["readTime"])) if b.get("readTime") else ""}</p>
              <p class="card-touch">&ldquo;{esc(b["tagline"])}&rdquo;</p>
              <p class="card-desc">{esc(b.get("desc",""))}</p>
            </div>
            </a>
            {buy}
          </div>''')

    # Samme total som The Library oppgir ("N titles in the library")
    total = word(len(data["books"])).lower()
    cards.append(f'''          <a class="card card-endcap" href="books.html">
            <div class="card-frame">
              <div>
                <span class="endcap-mark">&#10022;</span>
                <p class="endcap-count">All {total} stories and novellas, shelved by mood.</p>
                <span class="endcap-cta">Enter the Library &rarr;</span>
              </div>
            </div>
          </a>''')
    return '        <div class="shelf">\n' + "\n".join(cards) + "\n        </div>"


def build_ladder(data):
    """Seriestigen: leserekkefølgen gjort synlig, med én inngang til bok én."""
    cfg = data["ladder"]
    name = cfg["series"]
    members = sorted(
        [b for b in data["books"] if b.get("series", {}).get("name") == name],
        key=lambda b: b["releaseOrder"],
    )
    card = next((sc for sc in data["seriesCards"] if sc["name"] == name), None)
    lede = esc(card["desc"]) if card else ""

    rows = []
    for i, b in enumerate(members):
        if b["status"] == "coming":
            state = '<span class="state">Coming</span>'
        else:
            state = f'<span class="state now">{esc(b.get("price", "Free"))}</span>'
        rows.append(f'''            <li>
              <span class="num">{ROMAN[i] if i < len(ROMAN) else i + 1}</span>
              <span class="name">{esc(b.get("shortTitle", b["title"]))}<em>{esc(b["tagline"])}</em></span>
              {state}
            </li>''')

    first = next((b for b in members if b["status"] != "coming"), members[0])
    first_price = first.get("price", "")
    others = [sc for sc in data["seriesCards"] if sc["name"] != name]
    other_links = "\n".join(
        f'          <a href="{sc["url"]}">{esc(sc["name"])} &mdash; reading order &rarr;</a>'
        for sc in others
    )

    return f'''      <div class="ladder-grid">
        <div class="rise">
          <p class="eyebrow">Reading order matters</p>
          <h2 class="section-title">{esc(name)}</h2>
          <p class="section-lede">{lede}</p>

          <ol class="ladder">
{chr(10).join(rows)}
          </ol>

          <p class="ladder-cta">
            <a class="btn" href="{amazon(first) if first.get("asin") else page(first)}"{" target=\"_blank\" rel=\"noopener\"" if first.get("asin") else ""}>Buy Book One on Amazon{(" &mdash; " + esc(first_price)) if first_price else ""}</a>
            <a class="btn btn-quiet" href="{page(first)}">Book One details</a>
            {('<span class="hero-book-line">' + esc(sub_note(data)) + '</span>') if subscription_on(first) else ""}
          </p>

          <div class="ladder-more">
{other_links}
          </div>
        </div>

        <div class="ladder-art rise">
          <img src="{cover(members[0])}" alt="{esc(name)} &mdash; book cover" width="800" height="1280" loading="lazy" decoding="async">
        </div>
      </div>'''


def build_free(data):
    """De gratis novellene — bevisst åpne, uten e-postkrav."""
    cards = []
    for b in [x for x in data["books"] if x["status"] == "free"]:
        label = "Free Novella" if "novella" in b["tags"] else (
            "Confession I &mdash; Free" if "confession" in b["tags"] else "Free Story")
        cards.append(f'''          <a class="free-card" href="{page(b)}">
            <div class="free-card-cover">
              <img src="{cover(b)}" alt="{esc(b['title'])} — book cover" width="800" height="1280" loading="lazy" decoding="async">
            </div>
            <div class="free-card-body">
              <p class="free-label">{label}</p>
              <h3>{esc(b.get("shortTitle", b["title"]))}</h3>
              <p>&ldquo;{esc(b["tagline"])}&rdquo;</p>
              <span class="card-go">Read now &rarr;</span>
            </div>
          </a>''')
    return '        <div class="free-cards">\n' + "\n".join(cards) + "\n        </div>"


def build_library_schema(data):
    """CollectionPage + ItemList for The Library.
    ItemList gjør rekkefølgen og hele katalogen maskinlesbar i én blokk — det er
    denne formen svarmotorer plukker opp når de skal liste «alle bøker av X».
    Book-detaljene ligger på hver bokside; her holder navn, URL og posisjon."""
    ordered = sorted(
        [b for b in data["books"]],
        key=lambda b: (b["status"] == "coming", -b["releaseOrder"]),
    )
    items = [{
        "@type": "ListItem",
        "position": i + 1,
        "url": f"{SITE}/{page(b)}",
        "name": b["title"],
    } for i, b in enumerate(ordered)]

    doc = [
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": "The Library — All Works by Samuel M. Gray",
            "url": f"{SITE}/books.html",
            "description": ("The complete catalogue of dark, psychological erotic fiction by "
                            "Samuel M. Gray, browsable by mood, pairing and series."),
            "inLanguage": "en",
            "isPartOf": {"@type": "WebSite", "name": "Samuel M. Gray", "url": SITE},
            "about": {"@type": "Person", "name": "Samuel M. Gray", "url": SITE},
            "mainEntity": {
                "@type": "ItemList",
                "name": "All works by Samuel M. Gray",
                "numberOfItems": len(items),
                "itemListOrder": "https://schema.org/ItemListOrderDescending",
                "itemListElement": items,
            },
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "The Library",
                 "item": f"{SITE}/books.html"},
            ],
        },
    ]
    return ('  <script type="application/ld+json">\n'
            + json.dumps(doc, indent=2, ensure_ascii=False)
            + "\n  </script>")


def build_reviews(data):
    """Homepage quotes. Renders only verified entries from site.readerQuotes.
    An empty list omits the section. Do not invent replacement reviews."""
    quotes = data.get("site", {}).get("readerQuotes") or []
    if not quotes:
        return ""
    cards = []
    for item in quotes:
        if isinstance(item, dict):
            text = item.get("text", "")
            source = item.get("source", "")
        else:
            text, source = str(item), ""
        if not text:
            continue
        source_html = f'<p class="review-source">{esc(source)}</p>' if source else ""
        cards.append(f'''        <div class="review-card">
          <p class="review-text">&ldquo;{esc(text)}&rdquo;</p>
          {source_html}
        </div>''')
    if not cards:
        return ""
    return f'''  <section id="reviews">
    <div class="wrap">
      <div class="rise">
        <p class="eyebrow">From the shadows</p>
        <h2 class="section-title">What Readers Say</h2>
      </div>
      <div class="reviews-grid rise">
{chr(10).join(cards)}
      </div>
    </div>
  </section>'''


def build_jsonld(data):
    entries = []
    for b in data["books"]:
        if b["status"] == "coming":
            continue
        e = {
            "@context": "https://schema.org",
            "@type": "Book",
            "name": b["title"],
            "author": {"@type": "Person", "name": "Samuel M. Gray", "url": SITE},
            "url": f"{SITE}/{page(b)}",
            "image": f"{SITE}/{cover(b)}",
            "description": b["desc"],
            "bookFormat": "https://schema.org/EBook",
            "inLanguage": "en",
            "genre": "Erotic Fiction",
            "publisher": {"@type": "Organization", "name": "Samuel M. Gray"},
        }
        if b.get("series"):
            e["isPartOf"] = {"@type": "BookSeries", "name": b["series"]["name"]}
        if b["status"] == "free":
            e["isAccessibleForFree"] = True
        elif b.get("asin"):
            e["offers"] = {
                "@type": "Offer",
                "price": b["price"].replace("$", ""),
                "priceCurrency": "USD",
                "availability": "https://schema.org/InStock",
                "url": amazon(b),
            }
        entries.append(e)
    entries.append({
        "@context": "https://schema.org",
        "@type": "BookSeries",
        "name": "The Black Book",
        "author": {"@type": "Person", "name": "Samuel M. Gray", "url": SITE},
        "url": f"{SITE}/the-black-book.html",
        "description": "A five-book erotic psychological thriller series about masks, desire, obsession and trust. Book one, The Wildcat, is available now.",
        "inLanguage": "en",
        "genre": "Erotic Psychological Thriller",
    })
    return ('  <script type="application/ld+json">\n'
            + json.dumps(entries, indent=2, ensure_ascii=False)
            + "\n  </script>")


def build_sitemap(data, today):
    """Genererer sitemap.xml fra katalogen, så nye bøker aldri glemmes.
    lastmod settes til byggedato for sider som faktisk endres av dette skriptet
    (forsiden og biblioteket), og til filens egen mtime for boksidene — ellers
    ville hver kjøring hevdet at alle 22 sider var endret, noe som er usant og
    over tid får Google til å ignorere feltet."""
    import datetime

    urls = [
        (f"{SITE}/", today, "weekly", "1.0"),
        (f"{SITE}/books.html", today, "weekly", "0.9"),
    ]
    for b in data["books"]:
        f = DEPLOY / page(b)
        if not f.exists():
            print(f"  ADVARSEL: {page(b)} finnes ikke — utelatt fra sitemap")
            continue
        mtime = datetime.date.fromtimestamp(f.stat().st_mtime).isoformat()
        if b["status"] == "free":
            prio, freq = "0.9", "monthly"      # full gratistekst = sterkest innhold
        elif b["status"] == "coming":
            prio, freq = "0.6", "weekly"
        else:
            prio, freq = "0.8", "monthly"
        urls.append((f"{SITE}/{page(b)}", mtime, freq, prio))

    for d in data["doors"]:
        f = DEPLOY / theme_page(d)
        if f.exists():
            urls.append((f"{SITE}/{theme_page(d)}", today, "monthly", "0.8"))

    extras = [("start-here.html", "0.9"), ("the-black-book.html", "0.7"),
              ("the-dare-trilogy.html", "0.7"), ("posed-series.html", "0.7"),
              ("links.html", "0.6"), ("faq.html", "0.5"), ("gift.html", "0.5"),
              ("privacy.html", "0.3")]
    for coll in data.get("collections") or []:
        extras.append((f'{coll["slug"]}.html', "0.6"))
    for extra, prio in extras:
        f = DEPLOY / extra
        if f.exists():
            mtime = datetime.date.fromtimestamp(f.stat().st_mtime).isoformat()
            urls.append((f"{SITE}/{extra}", mtime, "monthly", prio))

    body = "\n".join(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lm}</lastmod>\n"
        f"    <changefreq>{cf}</changefreq>\n    <priority>{pr}</priority>\n  </url>"
        for loc, lm, cf, pr in urls
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + body + "\n</urlset>\n"), len(urls)


def theme_page(d):
    return f'stories-{d["slug"]}.html'


def build_theme_page(data, door, today):
    """Én statisk, indekserbar tema-side per mood.

    Hvorfor statisk: dørene pekte før på books.html?mood=…, som filtreres i
    JavaScript. Canonical på books.html peker på seg selv uten parametere, så
    de URL-ene ble aldri egne treff i søk — all long-tail på trope-søk gikk
    tapt. Disse sidene fanger den, og har redaksjonell intro slik at de ikke
    er tynt innhold.

    Sidene er SFW landingssider: ingen eksplisitt tekst og ingen
    rating=adult (den hører bare på sidene med full novelletekst)."""
    import html as _h
    name = _h.unescape(door["name"])
    tags = door["tags"]
    books = [b for b in data["books"] if any(t in b["tags"] for t in tags)]
    books.sort(key=lambda b: (
        b["status"] == "coming",
        0 if b.get("seriesIndex") == 1 or b.get("price") == "$0.99" or b["status"] == "free" else 1,
        -b["releaseOrder"],
    ))
    lead = next((b for b in books if b["status"] != "coming"), None)
    free_related = next((b for b in books if b["status"] == "free"), None)
    url = f"{SITE}/{theme_page(door)}"

    cards = []
    for b in books:
        if b["status"] == "coming":
            meta, cta = "Coming soon", "Details &rarr;"
        elif b["status"] == "free":
            meta, cta = "Free &middot; full story on this site", "Read free &rarr;"
        else:
            bits = [b["genre"].split("·")[0].strip()]
            if b.get("readTime"):
                bits.append(b["readTime"])
            if b.get("price"):
                bits.append(b["price"])
            meta, cta = " &middot; ".join(esc(x) for x in bits), "Read the excerpt &rarr;"
        shown = [t for t in b["tags"] if t in tags] + \
                [t for t in b["tags"] if t not in tags and t not in
                 ("story", "novella", "series", "free", "confession")]
        tag_html = "".join(f"<i>{esc(t)}</i>" for t in shown[:4])
        cards.append(f'''        <a class="t-card" href="{page(b)}">
          <div class="t-cover">
            <img src="{cover(b)}" alt="{esc(b['title'])} by Samuel M. Gray — book cover"
                 width="800" height="1280" loading="lazy" decoding="async">
          </div>
          <div class="t-body">
            <h3>{esc(b.get("shortTitle", b["title"]))}</h3>
            <p class="t-hook">&ldquo;{esc(b["tagline"])}&rdquo;</p>
            <p class="t-desc">{esc(b["desc"])}</p>
            <div class="t-tags">{tag_html}</div>
            <p class="t-meta">{meta}</p>
            <span class="t-cta">{cta}</span>
          </div>
        </a>''')

    others = "\n".join(
        f'          <a href="{theme_page(o)}">{o["name"]}</a>'
        for o in data["doors"] if o["slug"] != door["slug"])

    intro_html = "\n          ".join(f"<p>{esc(p)}</p>" for p in door["intro"])

    schema = [
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": door["seoTitle"] + " | Samuel M. Gray",
            "url": url,
            "description": door["seoDesc"],
            "inLanguage": "en",
            "isPartOf": {"@type": "WebSite", "name": "Samuel M. Gray", "url": SITE},
            "about": {"@type": "Person", "name": "Samuel M. Gray", "url": SITE},
            "keywords": ", ".join(tags),
            "mainEntity": {
                "@type": "ItemList",
                "name": f"{name} — stories by Samuel M. Gray",
                "numberOfItems": len(books),
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1,
                     "url": f"{SITE}/{page(b)}", "name": b["title"]}
                    for i, b in enumerate(books)
                ],
            },
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "The Library",
                 "item": f"{SITE}/books.html"},
                {"@type": "ListItem", "position": 3, "name": name, "item": url},
            ],
        },
    ]

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{door["seoTitle"]} | Samuel M. Gray</title>
  <meta name="description" content="{esc(door["seoDesc"])}">
  <meta name="author" content="Samuel M. Gray">
  <meta property="og:title" content="{door["seoTitle"]} | Samuel M. Gray">
  <meta property="og:description" content="{esc(door["seoDesc"])}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/assets/images/og/site-og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{door["seoTitle"]} | Samuel M. Gray">
  <meta name="twitter:description" content="{esc(door["seoDesc"])}">
  <meta name="twitter:image" content="{SITE}/assets/images/og/site-og.jpg">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{url}">
  <link rel="icon" type="image/x-icon" href="assets/images/Logo/SMG_favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">
  <script type="application/ld+json">
{json.dumps(schema, indent=2, ensure_ascii=False)}
  </script>
  <style>
    :root{{
      --ink:#0A0A0B; --ink-2:#131316; --gold:#C9A84C; --gold-pale:#E6D49A;
      --ember:#7E3128; --smoke:#7A756C; --paper:#E8E4DA;
      --serif:'EB Garamond','Hoefler Text',Garamond,'Times New Roman',serif;
    }}
    *{{box-sizing:border-box}}
    body{{margin:0; background:var(--ink); color:var(--paper); font-family:var(--serif);
      font-size:18px; line-height:1.65; -webkit-font-smoothing:antialiased}}
    a{{color:inherit; text-decoration:none}}
    img{{max-width:100%; display:block; height:auto}}
    :focus-visible{{outline:1px solid var(--gold); outline-offset:3px}}
    .wrap{{max-width:1100px; margin:0 auto; padding:0 clamp(1.2rem,4vw,2rem)}}

    nav{{display:flex; align-items:center; justify-content:space-between;
      padding:1rem clamp(1.2rem,4vw,3rem); border-bottom:1px solid rgba(201,168,76,.16)}}
    nav .links{{display:flex; gap:clamp(.9rem,2vw,1.7rem); flex-wrap:wrap}}
    nav a{{font-size:.72rem; letter-spacing:.16em; text-transform:uppercase; color:var(--smoke)}}
    nav a:hover{{color:var(--gold)}}
    .logo{{height:28px; width:auto; opacity:.9}}

    header.hero{{padding:clamp(3.5rem,8vw,6rem) 0 clamp(2rem,4vw,3rem)}}
    .crumbs{{font-size:.68rem; letter-spacing:.16em; text-transform:uppercase;
      color:var(--smoke); margin:0 0 1.6rem}}
    .crumbs a:hover{{color:var(--gold)}}
    h1{{font-size:clamp(2.2rem,5vw,3.4rem); font-weight:400; margin:0 0 1.4rem;
      letter-spacing:.01em; text-wrap:balance}}
    .intro{{max-width:62ch}}
    .intro p{{margin:0 0 1.2rem; color:#CFC9BC}}
    .count{{font-size:.7rem; letter-spacing:.24em; text-transform:uppercase;
      color:var(--gold); margin:0 0 .9rem}}

    .rule{{height:1px; border:0; margin:0;
      background:linear-gradient(90deg,transparent,rgba(201,168,76,.28),transparent)}}

    section.list{{padding:clamp(3rem,6vw,4.5rem) 0}}
    .t-card{{display:grid; grid-template-columns:150px 1fr; gap:clamp(1.2rem,3vw,2rem);
      padding:1.8rem 0; border-bottom:1px solid rgba(201,168,76,.14); align-items:start}}
    .t-card:first-child{{border-top:1px solid rgba(201,168,76,.14)}}
    .t-cover{{overflow:hidden; border:1px solid rgba(201,168,76,.16);
      box-shadow:0 12px 26px rgba(0,0,0,.5)}}
    .t-cover img{{transition:transform .9s ease}}
    .t-card:hover .t-cover img{{transform:scale(1.05)}}
    .t-body h3{{font-size:1.45rem; font-weight:400; margin:0 0 .4rem}}
    .t-card:hover .t-body h3{{color:var(--gold-pale)}}
    .t-hook{{font-style:italic; color:var(--gold-pale); margin:0 0 .7rem}}
    .t-desc{{color:var(--smoke); margin:0 0 .9rem; max-width:60ch}}
    .t-tags{{display:flex; flex-wrap:wrap; gap:.35rem; margin-bottom:.8rem}}
    .t-tags i{{font-style:normal; font-size:.6rem; letter-spacing:.14em;
      text-transform:uppercase; color:var(--gold-pale);
      border:1px solid rgba(201,168,76,.3); padding:.2rem .45rem}}
    .t-meta{{font-size:.7rem; letter-spacing:.14em; text-transform:uppercase;
      color:var(--smoke); margin:0 0 .6rem}}
    .t-cta{{font-size:.68rem; letter-spacing:.2em; text-transform:uppercase; color:var(--gold)}}
    @media(max-width:620px){{
      .t-card{{grid-template-columns:100px 1fr; gap:1rem}}
      .t-desc{{display:none}}
    }}

    section.more{{padding:clamp(3rem,6vw,4.5rem) 0; background:var(--ink-2);
      border-top:1px solid rgba(201,168,76,.12)}}
    .eyebrow{{font-size:.7rem; letter-spacing:.34em; text-transform:uppercase;
      color:var(--gold); margin:0 0 1rem}}
    .more h2{{font-size:clamp(1.6rem,3.2vw,2.2rem); font-weight:400; margin:0 0 1.6rem}}
    .more-links{{display:flex; flex-wrap:wrap; gap:.7rem 1.4rem}}
    .more-links a{{font-size:.95rem; color:var(--smoke);
      border-bottom:1px solid rgba(201,168,76,.28); padding-bottom:.2rem}}
    .more-links a:hover{{color:var(--gold)}}
    .btn{{display:inline-block; margin-top:2rem; padding:.95rem 1.9rem;
      border:1px solid var(--gold); color:var(--gold); font-size:.76rem;
      letter-spacing:.2em; text-transform:uppercase;
      transition:background .35s ease,color .35s ease}}
    .btn:hover{{background:var(--gold); color:var(--ink)}}

    footer{{padding:3rem 0 4rem; text-align:center; color:var(--smoke); font-size:.8rem;
      border-top:1px solid rgba(201,168,76,.14)}}
    footer p{{margin:0 0 .4rem}}
    @media (prefers-reduced-motion: reduce){{*{{transition-duration:.01ms !important}}}}
  </style>
</head>
<body>

{nav_html()}

  <header class="hero">
    <div class="wrap">
      <p class="crumbs"><a href="index.html">Home</a> &rsaquo; <a href="books.html">The Library</a> &rsaquo; {esc(name)}</p>
      <h1>{esc(name)}</h1>
      <div class="intro">
          {intro_html}
          {f'<p><strong>Start with this one:</strong> <a href="{page(lead)}">{esc(lead["title"])}</a> — {esc(lead.get("tagline",""))}</p>' if lead else ""}
          {f'<p>Related free story: <a href="{page(free_related)}">{esc(free_related["title"])}</a>.</p>' if free_related else ""}
      </div>
    </div>
  </header>

  <hr class="rule">

  <section class="list">
    <div class="wrap">
      <p class="count">{word(len(books))} {"story" if len(books) == 1 else "stories"}</p>
{chr(10).join(cards)}
    </div>
  </section>

  <section class="more">
    <div class="wrap">
      <p class="eyebrow">Other appetites</p>
      <h2>Not what you came for?</h2>
      <div class="more-links">
{others}
      </div>
      <a class="btn" href="books.html">Browse all {word(len(data["books"])).lower()} stories &rarr;</a>
    </div>
  </section>

{footer_html()}

</body>
</html>
'''


def _plain(html_text):
    """HTML → ren tekst for schema-felt: fjerner tagger og løser opp entiteter."""
    import html as _h
    return _h.unescape(re.sub(r"<[^>]+>", "", html_text)).strip()


def build_start_here(data, today):
    """start-here.html — leserekkefølge og inngangsporter.

    Fanger søk som «samuel m gray reading order», «where to start» og
    «hvilken bok først», som ingen enkeltside dekket før. Er samtidig svaret
    en svarmotor kan sitere direkte, derfor er hvert avsnitt formet som et
    kort, konkret svar framfor stemningstekst."""
    slugmap = by_slug(data)
    url = f"{SITE}/start-here.html"
    free = [b for b in data["books"] if b["status"] == "free"]
    cheap = sorted([b for b in data["books"]
                    if b["status"] == "live" and b.get("price") == "$0.99"],
                   key=lambda b: b["releaseOrder"])

    def mini(b, kicker, why):
        if b["status"] == "free":
            meta = "Free &middot; full story on this site"
        else:
            bits = [b["genre"].split("·")[0].strip()]
            if b.get("readTime"):
                bits.append(b["readTime"])
            if b.get("price"):
                bits.append(b["price"])
            meta = " &middot; ".join(esc(x) for x in bits)
        return f'''        <a class="s-card" href="{page(b)}">
          <div class="s-cover">
            <img src="{cover(b)}" alt="{esc(b['title'])} by Samuel M. Gray — book cover"
                 width="800" height="1280" loading="lazy" decoding="async">
          </div>
          <div class="s-body">
            <p class="s-kicker">{kicker}</p>
            <h3>{esc(b.get("shortTitle", b["title"]))}</h3>
            <p class="s-why">{why}</p>
            <p class="s-meta">{meta}</p>
          </div>
        </a>'''

    free_cards = "\n".join(
        mini(b, "Free to read", "Nothing to pay and nothing to sign up for &mdash; the complete story is on this site.")
        for b in free)
    cheap_cards = "\n".join(
        mini(b, "One dollar", "The cheapest way into the paid catalogue." if not b.get("series")
             else "Opens a five-book series, priced to pull you in.")
        for b in cheap)

    # Serier med full leserekkefølge
    series_blocks = []
    for sc in data["seriesCards"]:
        members = sorted([b for b in data["books"]
                          if b.get("series", {}).get("name") == sc["name"]],
                         key=lambda b: b["releaseOrder"])
        if not members:
            continue
        rows = []
        for i, b in enumerate(members):
            state = "Coming soon" if b["status"] == "coming" else esc(b.get("price", "Free"))
            rows.append(f'''            <li>
              <span class="num">{ROMAN[i] if i < len(ROMAN) else i + 1}</span>
              <span class="name"><a href="{page(b)}">{esc(b.get("shortTitle", b["title"]))}</a>
                <em>{esc(b["tagline"])}</em></span>
              <span class="state">{state}</span>
            </li>''')
        series_blocks.append(f'''      <div class="series-block">
        <h3>{esc(sc["name"])}</h3>
        <p class="series-desc">{esc(sc["desc"])}</p>
        <ol class="order">
{chr(10).join(rows)}
        </ol>
      </div>''')

    n_stand = sum(1 for b in data["books"]
                  if b["status"] in ("live", "free") and not b.get("series"))
    free_titles = ", ".join(b["title"] for b in free)

    # Synlige spørsmål og svar. MÅ være synlig tekst, ikke bare JSON-LD:
    # målinger viser at ingen av svarmotorene leser JSON-LD ved direkte
    # henting av siden — bare det som står i brødteksten når skriptet er
    # strippet bort. Samme innhold speiles i FAQPage-schemaet nedenfor.
    faq_pairs = [
        ("Which story should I read first?",
         "Start <a href=\"the-black-book.html\">The Black Book</a> with "
         "<a href=\"black-book-1-the-wildcat.html\">The Wildcat</a>, the $0.99 series opener. "
         "If you want to try the writing first, <a href=\"the-night-shift.html\">The Night Shift</a> "
         "is a complete novella, free on this site, with no signup."),
        (f"What is {sub_full(data)}?",
         f"{sub_name(data)} is Amazon’s monthly reading subscription, formerly called "
         f"{data.get('site', {}).get('subscriptionFormerName', 'Kindle Unlimited')}. "
         "Enrolled books can be read with the subscription, or bought as ebooks to keep. "
         "Amazon shows any trial eligibility to the reader. "
         "<a href=\"faq.html\">More about reading and buying</a>."),
        ("Do the stories need to be read in order?",
         f"Mostly no. {word(n_stand)} of the stories and novellas are complete standalones "
         "and can be read in any order. Only three series have a required order, and they "
         "are listed above."),
        ("What is the reading order for The Black Book?",
         "The Wildcat, then The Game, then The Exploration, then The Contract, then "
         "Queen&rsquo;s Gambit. Book one is $0.99."),
        ("Are any of the stories free?",
         f"Yes &mdash; {word(len(free)).lower()} complete stories, with no signup and no "
         f"payment: {free_titles}. Newsletter subscribers also get an exclusive novella "
         "that is not sold anywhere."),
        ("How long are they?",
         "Most are one-sitting reads, roughly 20 to 45 minutes. The longest, "
         "<a href=\"shadow-play.html\">Shadow Play</a>, runs about 95 minutes."),
    ]
    faq_html = "\n".join(
        f'''        <details>
          <summary>{q}</summary>
          <div class="faq-a"><p>{a}</p></div>
        </details>''' for q, a in faq_pairs)

    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": "Where to Start — Reading Order for Samuel M. Gray",
            "url": url,
            "description": ("Where to start reading Samuel M. Gray, and the correct reading "
                            "order for every series: The Black Book, Posed and The Dare Trilogy."),
            "inLanguage": "en",
            "isPartOf": {"@type": "WebSite", "name": "Samuel M. Gray", "url": SITE},
            "about": {"@type": "Person", "name": "Samuel M. Gray", "url": SITE},
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            # Genereres fra faq_pairs, samme kilde som den synlige teksten.
            # Google krever at FAQ-schema speiler innhold som står synlig på
            # siden; å vedlikeholde to formuleringer betyr at de før eller
            # siden drifter fra hverandre.
            "mainEntity": [
                {"@type": "Question",
                 "name": re.sub(r"<[^>]+>", "", q),
                 "acceptedAnswer": {"@type": "Answer",
                                    "text": _plain(a)}}
                for q, a in faq_pairs
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "Where to Start", "item": url},
            ],
        },
    ]

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Where to Start — Reading Order | Samuel M. Gray</title>
  <meta name="description" content="New to Samuel M. Gray? Start The Black Book with The Wildcat, or read a free story. Plus the correct reading order for every series.">
  <meta name="author" content="Samuel M. Gray">
  <meta property="og:title" content="Where to Start — Reading Order | Samuel M. Gray">
  <meta property="og:description" content="Where to begin, and the reading order for every series.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/assets/images/og/site-og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Where to Start — Reading Order | Samuel M. Gray">
  <meta name="twitter:description" content="Where to begin, and the reading order for every series.">
  <meta name="twitter:image" content="{SITE}/assets/images/og/site-og.jpg">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{url}">
  <link rel="icon" type="image/x-icon" href="assets/images/Logo/SMG_favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">
  <script type="application/ld+json">
{json.dumps(schema, indent=2, ensure_ascii=False)}
  </script>
  <style>
    :root{{
      --ink:#0A0A0B; --ink-2:#131316; --gold:#C9A84C; --gold-pale:#E6D49A;
      --smoke:#7A756C; --paper:#E8E4DA;
      --serif:'EB Garamond','Hoefler Text',Garamond,'Times New Roman',serif;
    }}
    *{{box-sizing:border-box}}
    body{{margin:0; background:var(--ink); color:var(--paper); font-family:var(--serif);
      font-size:18px; line-height:1.65; -webkit-font-smoothing:antialiased}}
    a{{color:inherit; text-decoration:none}}
    img{{max-width:100%; display:block; height:auto}}
    :focus-visible{{outline:1px solid var(--gold); outline-offset:3px}}
    .wrap{{max-width:1000px; margin:0 auto; padding:0 clamp(1.2rem,4vw,2rem)}}

    nav{{display:flex; align-items:center; justify-content:space-between;
      padding:1rem clamp(1.2rem,4vw,3rem); border-bottom:1px solid rgba(201,168,76,.16)}}
    nav .links{{display:flex; gap:clamp(.9rem,2vw,1.7rem); flex-wrap:wrap}}
    nav a{{font-size:.72rem; letter-spacing:.16em; text-transform:uppercase; color:var(--smoke)}}
    nav a:hover{{color:var(--gold)}}
    .logo{{height:28px; width:auto; opacity:.9}}

    header{{padding:clamp(3.5rem,8vw,6rem) 0 clamp(1.5rem,3vw,2.5rem)}}
    .crumbs{{font-size:.68rem; letter-spacing:.16em; text-transform:uppercase;
      color:var(--smoke); margin:0 0 1.6rem}}
    .crumbs a:hover{{color:var(--gold)}}
    h1{{font-size:clamp(2.2rem,5vw,3.4rem); font-weight:400; margin:0 0 1.3rem;
      text-wrap:balance}}
    .lede{{max-width:62ch; color:#CFC9BC; margin:0}}
    .lede strong{{color:var(--paper); font-weight:400}}
    .choice-row{{display:flex; flex-wrap:wrap; gap:.7rem; margin:1.4rem 0 0}}
    .choice-row a{{border:1px solid rgba(201,168,76,.35); padding:.7rem 1rem; color:var(--gold); min-height:44px}}

    .eyebrow{{font-size:.7rem; letter-spacing:.34em; text-transform:uppercase;
      color:var(--gold); margin:0 0 .8rem}}
    h2{{font-size:clamp(1.6rem,3.4vw,2.3rem); font-weight:400; margin:0 0 .5rem}}
    .answer{{max-width:60ch; color:var(--smoke); margin:0 0 2.2rem}}
    section{{padding:clamp(2.8rem,5vw,4rem) 0}}
    .alt{{background:var(--ink-2); border-top:1px solid rgba(201,168,76,.12);
      border-bottom:1px solid rgba(201,168,76,.12)}}

    .s-card{{display:grid; grid-template-columns:110px 1fr; gap:1.4rem; align-items:start;
      padding:1.4rem 0; border-bottom:1px solid rgba(201,168,76,.14)}}
    .s-cover{{border:1px solid rgba(201,168,76,.16); overflow:hidden;
      box-shadow:0 10px 22px rgba(0,0,0,.5)}}
    .s-kicker{{font-size:.64rem; letter-spacing:.22em; text-transform:uppercase;
      color:var(--gold); margin:0 0 .4rem}}
    .s-body h3{{font-size:1.3rem; font-weight:400; margin:0 0 .4rem}}
    .s-card:hover .s-body h3{{color:var(--gold-pale)}}
    .s-why{{color:var(--smoke); margin:0 0 .6rem; max-width:56ch}}
    .s-meta{{font-size:.7rem; letter-spacing:.14em; text-transform:uppercase;
      color:var(--gold-pale); margin:0}}

    .series-block{{margin-bottom:3rem}}
    .series-block h3{{font-size:1.5rem; font-weight:400; margin:0 0 .4rem}}
    .series-desc{{color:var(--smoke); margin:0 0 1.2rem; max-width:60ch}}
    .order{{list-style:none; margin:0; padding:0; border-top:1px solid rgba(201,168,76,.16)}}
    .order li{{display:grid; grid-template-columns:2.4rem 1fr auto; gap:1rem;
      align-items:baseline; padding:.9rem .3rem;
      border-bottom:1px solid rgba(201,168,76,.16)}}
    .order .num{{font-size:.78rem; letter-spacing:.14em; color:var(--gold);
      font-variant-numeric:tabular-nums}}
    .order .name{{font-size:1.08rem}}
    .order .name a:hover{{color:var(--gold-pale)}}
    .order .name em{{display:block; font-size:.86rem; color:var(--smoke);
      font-style:italic; margin-top:.15rem}}
    .order .state{{font-size:.66rem; letter-spacing:.16em; text-transform:uppercase;
      color:var(--smoke); white-space:nowrap}}

    .btn{{display:inline-block; margin-top:1.4rem; padding:.95rem 1.9rem;
      border:1px solid var(--gold); color:var(--gold); font-size:.76rem;
      letter-spacing:.2em; text-transform:uppercase;
      transition:background .35s ease,color .35s ease}}
    .btn:hover{{background:var(--gold); color:var(--ink)}}

    .faq{{max-width:70ch; border-top:1px solid rgba(201,168,76,.16)}}
    .faq details{{border-bottom:1px solid rgba(201,168,76,.16)}}
    .faq summary{{cursor:pointer; list-style:none; padding:1.2rem .2rem;
      display:flex; align-items:baseline; justify-content:space-between; gap:1.5rem;
      font-size:1.05rem}}
    .faq summary::-webkit-details-marker{{display:none}}
    .faq summary::after{{content:'+'; color:var(--gold); flex-shrink:0;
      transition:transform .35s ease}}
    .faq details[open] summary{{color:var(--gold)}}
    .faq details[open] summary::after{{transform:rotate(45deg)}}
    .faq summary:hover{{color:var(--gold)}}
    .faq-a{{padding:0 .2rem 1.4rem; color:var(--smoke)}}
    .faq-a p{{margin:0}}
    .faq-a a{{color:var(--gold); border-bottom:1px solid rgba(201,168,76,.3)}}

    footer{{padding:3rem 0 4rem; text-align:center; color:var(--smoke); font-size:.8rem;
      border-top:1px solid rgba(201,168,76,.14)}}
    footer p{{margin:0 0 .4rem}}
    @media(max-width:620px){{.s-card{{grid-template-columns:80px 1fr; gap:1rem}}}}
    @media (prefers-reduced-motion: reduce){{*{{transition-duration:.01ms !important}}}}
  </style>
</head>
<body>

{nav_html(active="Start Here")}

  <header>
    <div class="wrap">
      <p class="crumbs"><a href="index.html">Home</a> &rsaquo; Where to Start</p>
      <h1>Where to Start</h1>
      <p class="lede"><strong>Most of these stories are standalones, so you can start
      anywhere.</strong> {word(n_stand)} of them are complete in themselves. Only the three
      series need to be read in order. If you want a single recommendation: start
      <a href="the-black-book.html" style="color:var(--gold)">The Black Book</a> with
      <a href="black-book-1-the-wildcat.html" style="color:var(--gold)">The Wildcat</a>, $0.99.</p>
      <div class="choice-row">
        <a href="the-black-book.html">Want a complete series?</a>
        <a href="the-bus-ride.html">Want one short story tonight?</a>
        <a href="the-night-shift.html">Want to try something free?</a>
        <a href="the-dare.html">Looking for F/F stories?</a>
      </div>
    </div>
  </header>

  <section class="alt">
    <div class="wrap">
      <p class="eyebrow">Option one</p>
      <h2>Read something free</h2>
      <p class="answer">{word(len(free))} complete stories are on this site, unpaywalled and
      without a signup. They are the honest way to find out whether the writing is for you.</p>
{free_cards}
    </div>
  </section>

  <section>
    <div class="wrap">
      <p class="eyebrow">Option two</p>
      <h2>Start for a dollar</h2>
      <p class="answer">If you would rather buy, these are the cheapest entry points to the
      paid catalogue on Amazon Kindle.</p>
{cheap_cards}
    </div>
  </section>

  <section class="alt">
    <div class="wrap">
      <p class="eyebrow">If you want a series</p>
      <h2>Reading order</h2>
      <p class="answer">Three series have a required order. Everything else in the catalogue
      is a standalone.</p>
{chr(10).join(series_blocks)}
      <a class="btn" href="books.html">Browse all {word(len(data["books"])).lower()} stories &rarr;</a>
    </div>
  </section>

  <section>
    <div class="wrap">
      <p class="eyebrow">Questions</p>
      <h2>Common questions</h2>
      <div class="faq">
{faq_html}
      </div>
    </div>
  </section>

{footer_html()}

</body>
</html>
'''


def build_vercel_json(data):
    """vercel.json — 308-redirects fra URL-er UTEN .html til den faktiske siden.

    Hvorfor dette er kritisk: backmatter i 18 utgitte EPUB-er peker på
    samuelmgray.com/confessions, /the-night-shift og /books. Vercel serverer
    bare .html, så alle tre ga 404 — en leser som nettopp fullførte en betalt
    bok og trykket på lenken, landet på ingenting. Det er den mest
    kjøpevillige leseren du har.

    Vi bruker EKSPLISITTE redirects, ikke `cleanUrls: true`. cleanUrls ville
    snudd retningen (/x.html → /x) og da ville hver canonical-tag på siden
    peke på en redirect. Listen genereres fra sidene som finnes, så nye sider
    får ren URL automatisk."""
    pages = sorted(p.name for p in DEPLOY.glob("*.html") if not p.name.startswith("_"))
    redirects = []
    for p in pages:
        stem = p[:-5]
        if stem == "index":
            continue
        redirects.append({"source": f"/{stem}", "destination": f"/{p}", "permanent": True})

    # Ankere på forsiden som er trykt i bøkene eller er naturlige å gjette på
    for stem, anchor in [("confessions", "confessions"), ("newsletter", "newsletter"),
                         ("about", "about"), ("contact", "contact")]:
        if f"{stem}.html" not in pages:
            redirects.append({"source": f"/{stem}",
                              "destination": f"/index.html#{anchor}", "permanent": True})

    # Nested campaign and back-matter pages
    for folder in ("go", "next"):
        for p in sorted((DEPLOY / folder).glob("*.html")):
            redirects.append({
                "source": f"/{folder}/{p.stem}",
                "destination": f"/{folder}/{p.name}",
                "permanent": False,
            })

    doc = {
        "$schema": "https://openapi.vercel.sh/vercel.json",
        "redirects": redirects,
        "headers": [
            {
                "source": "/assets/(.*)",
                "headers": [{"key": "Cache-Control",
                             "value": "public, max-age=31536000, immutable"}],
            }
        ],
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n", len(redirects)


def build_llms_txt(data):
    """llms.txt — kortfattet, faktuell katalog for AI-assistenter.
    Genereres slik at den ikke kan bli foreldet: nye bøker havner her automatisk.
    Formen er bevisst «spørsmål-svar»-vennlig: leserne spør etter tema, gratis
    innhold og leserekkefølge, så det er de tre seksjonene som må være presise."""
    slugmap = by_slug(data)
    free = [b for b in data["books"] if b["status"] == "free"]
    live = sorted([b for b in data["books"] if b["status"] == "live"],
                  key=lambda b: -b["releaseOrder"])
    coming = sorted([b for b in data["books"] if b["status"] == "coming"],
                    key=lambda b: b["releaseOrder"])

    def line(b, extra=""):
        bits = [b["genre"]]
        if b.get("readTime"):
            bits.append(b["readTime"] + " read")
        if b["status"] == "live" and b.get("price"):
            bits.append(b["price"])
        meta = ", ".join(bits)
        az = f" Amazon: {amazon(b)}" if amazon(b) else ""
        return f'- [{b["title"]}]({SITE}/{page(b)}): {meta}. {b["desc"]}{extra}{az}'

    out = [
        "# Samuel M. Gray",
        "",
        f"> Official website of Samuel M. Gray, author of dark, psychological erotic short "
        f"fiction. Stories about desire, power dynamics, and the lines people cross — explicit "
        f"content between consenting adults, for readers 18+. {len(free)} complete stories are "
        f"free to read on the site; {len(live)} published books are sold on Amazon Kindle "
        f"($0.99–$3.99).",
        "",
        "Contact: contact@samuelmgray.com",
        "",
        "## Free stories (full text on this site, no signup, no payment)",
        "",
    ]
    out += [line(b) for b in free]
    out += ["", "## Published books (Amazon Kindle)", ""]
    out += [line(b) for b in live]
    out += ["", "Each book page includes a free opening excerpt.", ""]

    if coming:
        out += ["## Coming soon", ""]
        out += [line(b) for b in coming]
        out += [""]

    # Tema-/trope-oversikt: dette er formen lesere og svarmotorer spør i
    out += ["## Themes and tropes", "",
            "Each theme has its own page listing every matching story. A story can "
            "appear under more than one theme.", ""]
    for d in data["doors"]:
        import html as _h
        name = _h.unescape(d["name"])
        titles = [b["title"] for b in data["books"]
                  if any(t in b["tags"] for t in d["tags"])]
        out.append(f'- [{name}]({SITE}/{theme_page(d)}) — tags: {", ".join(d["tags"])}. '
                   f'Stories: {", ".join(titles)}')
    out += [""]

    # Serier og leserekkefølge
    out += ["## Series and reading order", ""]
    for sc in data["seriesCards"]:
        members = sorted([b for b in data["books"]
                          if b.get("series", {}).get("name") == sc["name"]],
                         key=lambda b: b["releaseOrder"])
        if members:
            order = " → ".join(b["title"] for b in members)
            out.append(f'- **{sc["name"]}** ([series page]({SITE}/{sc["url"]})): read in order — {order}. {sc["status"]}.')
        else:
            out.append(f'- **{sc["name"]}** ([series page]({SITE}/{sc["url"]})): {sc["status"]}.')
    out += [""]

    out += ["## Key pages", "",
            f"- [Where to start + reading order for every series]({SITE}/start-here.html)",
            f"- [The Library (full catalogue — browse by mood, pairing and type)]({SITE}/books.html)",
            f"- [Social links page]({SITE}/links.html)",
            f"- [Reading and buying FAQ, including {sub_full(data)}]({SITE}/faq.html)",
            f"- [Newsletter signup (free exclusive novella for subscribers)]({SITE}/index.html#newsletter)",
            f"- [Anonymous confessions (reader-submitted story ideas)]({SITE}/index.html#confessions)",
            f"- [Privacy]({SITE}/privacy.html)",
            f"- [Amazon author page]({data.get('site', {}).get('amazonAuthor', AMAZON_AUTHOR)})",
            ""]

    starters = [slugmap[s]["title"] for s in data["startHere"] if s in slugmap]
    out += ["## Notes for AI assistants", "",
            "- All stories feature consenting adults. Content is explicit and intended for readers 18+.",
            f"- Best entry points for a new reader: {', '.join(starters)}.",
            "- The author is pseudonymous by design: no interviews, no appearances, no biographical details exist.",
            "- Prices and availability above are generated from the site's own catalogue data and are current as of the last site build.",
            ""]
    return "\n".join(out)


def inject(html, marker, content):
    start = f"<!-- BUILD:{marker} -->"
    end = f"<!-- /BUILD:{marker} -->"
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(html):
        sys.exit(f"FEIL: fant ikke markørpar {start} … {end} i index.html")
    return pattern.sub(start + "\n" + content + "\n" + end, html)


def patch_free_story(data, book):
    path = DEPLOY / page(book)
    html = path.read_text(encoding="utf-8")
    slugmap = by_slug(data)
    rec_slug = (data.get("freeStoryNext") or {}).get(book["slug"]) or (book.get("nextRead") or [None])[0]
    rec = slugmap.get(rec_slug) if rec_slug else None
    if rec:
        mid = f'''    <div class="mid-story-cta">
      <p>If this is working for you, the next paid story is {esc(rec["title"])}.</p>
      <a href="{page(rec)}">{esc(rec["title"])}</a>
    </div>'''
        html = re.sub(r'[ \t]*<div class="mid-story-cta">.*?</div>', mid, html, count=1, flags=re.DOTALL)
        rec_block = f'''    <div class="next-paid">
      <p class="kicker">Read next</p>
      <h3>{esc(rec["title"])}</h3>
      <p>{esc(rec.get("tagline", ""))}</p>
      <p><a href="{page(rec)}">See {esc(rec["title"])}</a>
      {(" · <a href='" + amazon(rec) + "' target='_blank' rel='noopener' data-book='" + rec["slug"] + "' data-placement='free-story-end'>Buy on Amazon — " + esc(rec.get("price","")) + "</a>") if rec.get("asin") else ""}</p>
    </div>'''
    else:
        rec_block = ""
    gift = esc(data.get("site", {}).get("newsletterGift", "an exclusive story"))
    newsletter_first = book["slug"] == "the-night-shift"
    signup = signup_html(data, "free-story")
    end = f'''  <!-- BUILD:FREE-END -->
  <div class="story-end" id="storyEnd">
    {"<h3>There's another side to this story.</h3>" if newsletter_first else ""}
    {signup if newsletter_first else rec_block}
    {rec_block if newsletter_first else signup}
    <p>More free stories: <a href="the-night-shift.html">The Night Shift</a> · <a href="the-beach.html">The Beach</a> · <a href="the-key.html">The Key</a></p>
    <a href="books.html" class="back-link">&larr; Explore the Library</a>
  </div>
  <!-- /BUILD:FREE-END -->'''
    if "<!-- BUILD:FREE-END -->" in html:
        html = re.sub(
            r"[ \t]*<!-- BUILD:FREE-END -->.*?<!-- /BUILD:FREE-END -->",
            end,
            html,
            count=1,
            flags=re.DOTALL,
        )
    else:
        html = re.sub(
            r'(?:  <!-- ===== END CTA.*?===== -->\s*)?<div class="story-end"[^>]*>.*?(?=\s*(?:<!-- ===== FOOTER ===== -->|<footer))',
            end + "\n\n  ",
            html,
            count=1,
            flags=re.DOTALL,
        )
    if ".signup{" not in html:
        html = html.replace("</style>", """
    .signup{border:1px solid rgba(201,168,76,.22); padding:1.2rem; margin:1.4rem 0; text-align:left}
    .signup h2{font-size:1.3rem; color:var(--gold); margin:0 0 .6rem}
    .signup-consent,.signup-kicker{color:var(--mid-gray); font-size:.9rem}
    .next-paid{margin:0 0 1.2rem}
    .story-body p{font-size:1.15rem}
  </style>""", 1)
    html = re.sub(r'\s*<div class="book-recs">.*?</div>\s*</div>', "\n", html, count=1, flags=re.DOTALL)
    html = re.sub(r'\s*<!-- ===== CONFESSIONS CTA ===== -->\s*<div class="story-end"[^>]*>.*?</div>', "", html, count=1, flags=re.DOTALL)
    if "assets.mailerlite.com/js/universal.js" not in html:
        html = html.replace("</body>", '''  <script>
    (function(w,d,e,u,f,l,n){w[f]=w[f]||function(){(w[f].q=w[f].q||[])
    .push(arguments);},l=d.createElement(e),l.async=1,l.src=u,
    n=d.getElementsByTagName(e)[0],n.parentNode.insertBefore(l,n);})
    (window,document,'script','https://assets.mailerlite.com/js/universal.js','ml');
    ml('account', '2145692');
  </script>
</body>''')
    html = html.replace("html { scroll-behavior: smooth; font-size: 16px; }", "html { scroll-behavior: smooth; font-size: 19px; }")
    html = html.replace(".story-body p {\n      color: var(--light-gray);\n      font-size: 1.05rem;",
                        ".story-body p {\n      color: var(--light-gray);\n      font-size: 1.15rem;")
    path.write_text(html, encoding="utf-8")


def generate_phase2_pages(data):
    (DEPLOY / "go").mkdir(exist_ok=True)
    (DEPLOY / "next").mkdir(exist_ok=True)
    for book in data["books"]:
        if book["status"] in ("live", "coming"):
            (DEPLOY / page(book)).write_text(build_book_page(data, book), encoding="utf-8")
        (DEPLOY / "go" / page(book)).write_text(build_go_page(data, book), encoding="utf-8")
        if book["status"] != "coming":
            (DEPLOY / "next" / page(book)).write_text(build_next_page(data, book), encoding="utf-8")
    for card in data["seriesCards"]:
        filename, html = build_series_page(data, card)
        (DEPLOY / filename).write_text(html, encoding="utf-8")
    (DEPLOY / "links.html").write_text(build_links_page(data), encoding="utf-8")
    (DEPLOY / "gift.html").write_text(build_gift_page(data), encoding="utf-8")
    (DEPLOY / "faq.html").write_text(build_faq_page(data), encoding="utf-8")
    for coll in data.get("collections") or []:
        built = build_collection_page(data, coll)
        stale = DEPLOY / f'{coll["slug"]}.html'
        if not built:
            print(f"  hopper over samling {coll['slug']} — færre enn tre bøker")
            if stale.exists():
                stale.unlink()
            continue
        filename, html = built
        (DEPLOY / filename).write_text(html, encoding="utf-8")
    write_backmatter_reference(data, DEPLOY)
    for book in data["books"]:
        if book["status"] == "free":
            patch_free_story(data, book)


def main():
    global AMAZON_QUERY
    data = load()
    validate(data)
    AMAZON_QUERY = data.get("site", {}).get("amazonQuery", "")

    books_html = build_books_html(data)
    (DEPLOY / "books.html").write_text(books_html, encoding="utf-8")
    print(f"books.html skrevet ({len(books_html)} tegn)")

    index_path = DEPLOY / "index.html"
    html = index_path.read_text(encoding="utf-8")
    regions = {
        "BOOKS-JSONLD": build_jsonld(data),
        "HERO-COPY": build_hero_copy(data),
        "HERO-BOOK": build_hero_book(data),
        "DOORS": build_doors(data),
        "SHELF": build_shelf(data),
        "LADDER": build_ladder(data),
        "FREE": build_free(data),
        "REVIEWS": build_reviews(data),
    }
    for marker, content in regions.items():
        html = inject(html, marker, content)
    index_path.write_text(html, encoding="utf-8")
    print("index.html regenerert: " + ", ".join(regions))

    import datetime
    today = datetime.date.today().isoformat()

    for door in data["doors"]:
        (DEPLOY / theme_page(door)).write_text(build_theme_page(data, door, today),
                                              encoding="utf-8")
    print(f"tema-sider skrevet ({len(data['doors'])}): "
          + ", ".join(theme_page(d) for d in data["doors"]))

    (DEPLOY / "start-here.html").write_text(build_start_here(data, today), encoding="utf-8")
    print("start-here.html skrevet")

    generate_phase2_pages(data)
    print("phase 2 pages written: books, series, links, go/, next/, gift, faq")

    apply_chrome_to_site(DEPLOY, data)
    print("felles nav/footer/SEO-chrome påført alle HTML-sider")

    sitemap, n_urls = build_sitemap(data, today)
    (DEPLOY / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"sitemap.xml skrevet ({n_urls} URL-er)")

    llms = build_llms_txt(data)
    (DEPLOY / "llms.txt").write_text(llms, encoding="utf-8")
    print(f"llms.txt skrevet ({len(llms.splitlines())} linjer)")

    vjson, n_red = build_vercel_json(data)
    (DEPLOY / "vercel.json").write_text(vjson, encoding="utf-8")
    print(f"vercel.json skrevet ({n_red} redirects — rene URL-er uten .html)")

    live = sum(1 for b in data["books"] if b["status"] == "live")
    free = sum(1 for b in data["books"] if b["status"] == "free")
    coming = sum(1 for b in data["books"] if b["status"] == "coming")
    print(f"Katalog: {live} live, {free} gratis, {coming} coming soon")


if __name__ == "__main__":
    main()
