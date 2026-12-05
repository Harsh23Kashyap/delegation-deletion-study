# validate

- `validate_eval.py [run dir] [output json]`: recomputes every count from progress.jsonl, receipts and mutants without importing the producer code; also runs 8 corruption tests. Needs the Viaduct clone at `../../cache/viaduct-34b7a4d`.
- `compare_rerun.py <first> <second> <output>`: compares two run folders outcome by outcome and byte by byte.
