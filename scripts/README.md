# scripts

- `run_mutants.py --slice dev|eval`: compiles every original and mutant with the Viaduct CLI and writes progress.jsonl, gzip receipts and cohort.json under results/.
- `analyze.py <run dir>`: computes the primary rate, intervals, controls and the mechanism check into analysis.json.

Both are sealed in results/freeze.json. `run_mutants.py` hard-codes the JDK 17 path; on another machine changing it needs an amendment.
