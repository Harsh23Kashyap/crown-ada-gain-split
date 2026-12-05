# Study site

A static page about where CROWN-Ada's certified-radius gain over Fast-Lin comes from, built with Vite and TypeScript. Design decisions are in UI-SPEC.md.

- `npm ci && npm run build` writes `dist/` (`index.html`, `404.html`, `data.json`). `npm run build` first runs `build/project_data.py`, which refuses to write `public/data.json` unless the validation passed, the input hashes match and the clean rerun matched.
- `npm run check` runs `build/check_projection.py`, which compares every field of `dist/data.json` with claims.json, results/extension/summary.json and results/extension/bounds.jsonl.
- `python3 website/tools/check_export.py <export.json>`, run from the package folder, checks a case export from the page.
- QA: `cd ../../../toolkit/qa && node qa.mjs <package folder>` with `qa.config.json`.
- Set `SITE_BASE` to the path the host serves the site under; the default is relative (`./`).
