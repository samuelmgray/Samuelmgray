# samuelmgray.com

Static site for Samuel M. Gray. Vercel deploys the repository root.

The catalogue generator lives in [`tools/`](tools/README.md) and is excluded from deployment. After editing `tools/books-data.json`, run:

```bash
python3 tools/build_catalog.py
```
