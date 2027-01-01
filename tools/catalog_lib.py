#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared catalogue helpers for samuelmgray.com generators."""

from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEPLOY = HERE.parent
DATA = HERE / "books-data.json"
SITE = "https://www.samuelmgray.com"
AUTHOR = "Samuel M. Gray"

PAIRING_LABELS = {
    "FM": "M/F",
    "FF": "F/F",
    "MFM": "M/F/M",
    "FMM": "F/M/M",
    "MFF": "M/F/F",
}


def load():
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def by_slug(data):
    return {b["slug"]: b for b in data["books"]}


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cover(b, prefix=""):
    return f"{prefix}assets/images/covers/web/{b['slug']}.jpg"


def page(b):
    return f"{b['slug']}.html"


def header_image(b, prefix=""):
    path = DEPLOY / "assets" / "images" / "headers" / f"{b['slug']}.jpg"
    if path.exists():
        return f"{prefix}assets/images/headers/{b['slug']}.jpg"
    return f"{prefix}assets/images/headers/site.jpg"


def og_image(b):
    path = DEPLOY / "assets" / "images" / "og" / f"{b['slug']}-og.jpg"
    if path.exists():
        return f"{SITE}/assets/images/og/{b['slug']}-og.jpg"
    return f"{SITE}/assets/images/og/site-og.jpg"


def amazon_url(asin, query=""):
    if not asin:
        return None
    url = f"https://www.amazon.com/dp/{asin}"
    q = (query or "").lstrip("?&")
    if q:
        url += ("&" if "?" in url else "?") + q
    return url


def amazon(data, book):
    query = data.get("site", {}).get("amazonQuery", "")
    return amazon_url(book.get("asin"), query) if book.get("asin") else None


def subscription_on(book):
    if book.get("status") != "live":
        return False
    if "subscription" in book:
        return bool(book.get("subscription"))
    return bool(book.get("kindleUnlimited"))


def sub_name(data):
    return data.get("site", {}).get("subscriptionName") or "Kindle+"


def sub_former(data):
    return data.get("site", {}).get("subscriptionFormerName") or "Kindle Unlimited"


def sub_full(data):
    name = sub_name(data)
    former = sub_former(data)
    if former and former != name:
        return f"{name} (formerly {former})"
    return name


def sub_note(data):
    return (
        f"Read free with {sub_former(data)}, now called {sub_name(data)}. "
        f"Included with a {sub_name(data)} subscription. "
        f"Read in the Kindle app on your phone, or buy the ebook to keep."
    )


def pairing_of(book):
    if book.get("pairing"):
        return book["pairing"]
    for tag, label in PAIRING_LABELS.items():
        if tag in book.get("tags", []):
            return label
    return ""


def tropes_of(book):
    if book.get("tropes"):
        return book["tropes"][:4]
    skip = {"story", "novella", "series", "free", "confession", "FM", "FF", "MFM", "FMM", "MFF"}
    return [t for t in book.get("tags", []) if t not in skip][:4]


def series_members(data, name):
    members = [b for b in data["books"] if b.get("series", {}).get("name") == name]
    members.sort(key=lambda b: b.get("seriesIndex") or b.get("releaseOrder") or 0)
    return members


def series_card(data, name):
    return next((sc for sc in data["seriesCards"] if sc["name"] == name), None)


def series_url(data, name):
    card = series_card(data, name)
    return card["url"] if card else "books.html"


def next_reads(data, book):
    slugmap = by_slug(data)
    wanted = book.get("nextRead") or []
    out = []
    missing = []
    for slug in wanted:
        if slug in slugmap:
            out.append(slugmap[slug])
        else:
            missing.append(slug)
    if missing:
        raise SystemExit(f"FEIL: nextRead for {book['slug']} peker på ukjent slug: {', '.join(missing)}")
    if out:
        return out[:3]
    # Fallback: shared mood tags, prefer series openers and $0.99 entries.
    tags = set(tropes_of(book))
    scored = []
    for other in data["books"]:
        if other["slug"] == book["slug"] or other["status"] == "coming":
            continue
        overlap = len(tags.intersection(tropes_of(other)))
        if not overlap:
            continue
        bonus = 0
        if other.get("seriesIndex") == 1:
            bonus += 2
        if other.get("price") == "$0.99":
            bonus += 1
        scored.append((overlap + bonus, other))
    scored.sort(key=lambda x: -x[0])
    return [b for _, b in scored[:3]]


def validate(data):
    slugmap = by_slug(data)
    errors = []
    for book in data["books"]:
        for slug in book.get("nextRead") or []:
            if slug not in slugmap:
                errors.append(f"{book['slug']} nextRead -> {slug}")
        words = book.get("excerptWordCount") or 0
        total = book.get("wordCount")
        if words and total and words > total * 0.10:
            print(f"  ADVARSEL: excerpt for {book['slug']} is {words} words, over 10% of {total}")
        elif words > 500:
            print(f"  ADVARSEL: excerpt for {book['slug']} is {words} words; confirm it stays a short sample")
    for slug in (data.get("freeStoryNext") or {}).values():
        if slug not in slugmap:
            errors.append(f"freeStoryNext -> {slug}")
    featured = data.get("featured", {}).get("main")
    if featured and featured not in slugmap:
        errors.append(f"featured.main -> {featured}")
    if errors:
        raise SystemExit("FEIL: anbefaling peker på manglende slug:\n  " + "\n  ".join(errors))


def read_minutes(book):
    raw = book.get("readTime") or ""
    m = re.match(r"(\d+)\s*min", raw)
    if m:
        return int(m.group(1))
    h = re.match(r"(\d+)\s*hr", raw)
    if h:
        return int(h.group(1)) * 60
    return None


def js_config(data):
    payload = {
        "ageGateDays": data.get("site", {}).get("ageGateDays", 30),
        "bookSlugs": [b["slug"] for b in data["books"]],
        "promotion": data.get("promotion"),
        "subscriptionName": sub_name(data),
    }
    return json.dumps(payload, ensure_ascii=False)


def mailerlite_script():
    return '''  <script>
    (function(w,d,e,u,f,l,n){w[f]=w[f]||function(){(w[f].q=w[f].q||[])
    .push(arguments);},l=d.createElement(e),l.async=1,l.src=u,
    n=d.getElementsByTagName(e)[0],n.parentNode.insertBefore(l,n);})
    (window,document,'script','https://assets.mailerlite.com/js/universal.js','ml');
    ml('account', '2145692');
  </script>'''


def signup_html(data, location, prefix=""):
    gift = esc(data.get("site", {}).get("newsletterGift") or "an exclusive story")
    form = data.get("site", {}).get("mailerLiteForm") or "0yEjb2"
    return f'''    <div class="signup" data-signup-location="{esc(location)}">
      <p class="signup-kicker">Newsletter</p>
      <h2>Get {gift}</h2>
      <p>Subscribe and receive <em>{gift}</em>, an exclusive story for subscribers. The three free stories on this site stay free to read without an email address.</p>
      <div class="ml-embedded" data-form="{esc(form)}"></div>
      <p class="signup-consent">By subscribing you agree to receive the newsletter. You can unsubscribe at any time. See the <a href="{prefix}privacy.html">privacy notice</a>. After you submit, check your email to confirm the subscription if a confirmation message is sent.</p>
    </div>'''
