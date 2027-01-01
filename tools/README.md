# Catalogue generator

This folder is the site generator. Vercel does not publish it.

## Run

From the repository root:

```bash
python3 tools/build_catalog.py
```

The script reads `tools/books-data.json` and writes the public site files in the repository root: `books.html`, the marked sections of `index.html`, theme pages, `start-here.html`, `privacy.html`, `sitemap.xml`, `llms.txt`, and `vercel.json`. It then applies the shared navigation, footer, and Amazon URL helper to the book pages.

## Add or edit a book

1. Edit `tools/books-data.json`.
2. Put the cover at `assets/images/covers/web/<slug>.jpg` and, if you have one, an Open Graph image at `assets/images/og/<slug>-og.jpg`.
3. Add or update the book page `<slug>.html` if it is a new title. Book pages are not fully generated; the build only refreshes their shared chrome, Amazon links, and reading time from the data.
4. Run `python3 tools/build_catalog.py`.

## Amazon links

Every Amazon product URL is built from the ASIN in `books-data.json`. To add a tracking parameter later, set `site.amazonQuery` (for example `tag=yourtag-20`) and rebuild. Leave it empty until you choose a parameter. This repository does not add an Amazon Associates tag.

## Reader quotes

Homepage quotes come only from `site.readerQuotes` in `books-data.json`. Leave that list empty until real, attributable reviews exist. An empty list omits the reviews section.

## Kindle Unlimited

Every live Amazon title currently has `"kindleUnlimited": true`. If a title leaves Kindle Unlimited, set that flag to `false` and rebuild. The KU buttons come from this flag.
