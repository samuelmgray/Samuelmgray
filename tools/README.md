# Catalogue generator

This folder is the site generator. Vercel does not publish it.

## Run

From the repository root:

```bash
python3 tools/build_catalog.py
```

The script reads `tools/books-data.json` and writes the public site files in the repository root: `books.html`, the marked sections of `index.html`, theme pages, series pages, paid book pages, `start-here.html`, `links.html`, `go/`, `next/`, `gift.html`, `faq.html`, collection pages, `privacy.html`, `sitemap.xml`, `llms.txt`, and `vercel.json`. Free-story pages keep their full text; the build updates their shared chrome, mid-story prompt, and ending.

Rebuilding twice produces the same output.

## Add or edit a book

1. Edit `tools/books-data.json`.
2. Put the cover at `assets/images/covers/web/<slug>.jpg` and, if you have one, an Open Graph image at `assets/images/og/<slug>-og.jpg`.
3. Run `python3 tools/build_catalog.py`.

Paid and upcoming book pages are generated from the data. Free stories stay hand-written HTML because they contain the full text.

## Homepage hero

`featured.main` chooses the hero book. The default is The Wildcat, with `featured.heroMode` set to `series`. To feature Seven Nights at launch, set `featured.main` to `seven-nights` and `featured.heroMode` to `book`, then rebuild. Restore `black-book-1-the-wildcat` and `series` for the default.

## Subscription

Amazon now calls the subscription Kindle+ (formerly Kindle Unlimited). The display name lives in `site.subscriptionName`. Per-book enrollment uses `subscription`. Set it to `false` and rebuild to remove that book's subscription label.

The site keeps the familiar line "Read free with Kindle Unlimited" and explains that the current name is Kindle+. Subscription reading is never described as free without the subscription.

## Reader quotes

Homepage quotes come only from `site.readerQuotes`. Leave that list empty until real, attributable reviews exist. An empty list omits the reviews section.

## Social links

- `/links` is the bio page.
- `/go/<slug>` is the per-book campaign page. Its canonical URL is the book page.
- `/links?book=<slug>` redirects to `/go/<slug>` when the slug is valid. An unknown slug stays on `/links`.

UTM convention: lowercase `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`. Sources: `tiktok`, `instagram`, `newsletter`, `backmatter`.

## Analytics

The site uses Vercel Web Analytics for aggregated page views. Custom events (`amazon_click`, `age_gate_view`, `age_gate_enter`, `free_story_end`, `newsletter_submit`) are sent through the same script. Vercel records custom events only on Pro and Enterprise plans. If the plan does not include them, the events fail silently and navigation still works. No advertising pixels are installed. Event payloads do not include email addresses or form contents.

## Newsletter

The MailerLite embed stays on the site. Signup location is marked in the page HTML, but the current embed cannot pass a source field or group without a MailerLite form change. Do not put a MailerLite API key in client-side code. Email automations are not built in this repository.

## Back matter

Every published book has a stable URL at `/next/<slug>`. The newsletter gift page is `/gift`. The editor list is `backmatter-links.txt`.
