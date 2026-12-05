# Site for this study

Static site for the deletion test of Viaduct's trust declarations. Design contract: UI-SPEC.md; design review: UNSLOP_REVIEW.md.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `build/project_data.py` refuses to write data unless both validations passed and their input hashes match.
- `npm run check` compares every projected field back to claims.json and results/eval-run.
- `python3 website/tools/check_export.py <file>` (from the package folder) checks an exported strike record.
- QA: `cd ../../toolkit/qa && node qa.mjs <package>`.
