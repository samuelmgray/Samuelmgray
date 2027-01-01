# samuelmgray.com

Static site for Samuel M. Gray. Vercel deploys the repository root.

The catalogue generator lives in [`tools/`](tools/README.md) and is excluded from deployment. After editing `tools/books-data.json`, run:

```bash
python3 tools/build_catalog.py
```

## Social and campaign links

Use these URLs in TikTok and Instagram bios and video captions:

- Bio link: `https://www.samuelmgray.com/links`
- One book, with a share preview: `https://www.samuelmgray.com/go/<slug>`
- Same book from the bio page: `https://www.samuelmgray.com/links?book=<slug>`

Append lowercase UTM values, for example:

```text
https://www.samuelmgray.com/go/black-book-1-the-wildcat?utm_source=tiktok&utm_medium=social&utm_campaign=wildcat&utm_content=2027-01-09-clip1
```

Use a separate `utm_source` for each channel: `tiktok`, `instagram`, `newsletter`, `backmatter`.

Stable back-matter links are listed in `backmatter-links.txt`.
