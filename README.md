# Deleting one delegation from Viaduct's published programs

[Study website](https://harsh23kashyap.github.io/delegation-deletion-study/)

This project checks whether the `assume ... trusts ...` delegation declarations in the example programs shipped with Viaduct (commit 34b7a4d, MIT) are needed for those programs to compile. Viaduct is the implementation of arXiv 2504.20432v2, "An Algebraic Approach to Asymmetric Delegation and Polymorphic Label Inference" by Ren, Acay and Myers.

## Question

If any one delegation line is removed from a program that compiles, does the compiler reject it?

## Finding

Deleting one delegation line made the compiler reject the program in 63 of 70 deletion mutants (0.900), across 32 programs. The 95% cluster bootstrap interval is 0.8219 to 0.9697. Control: duplicating the same line instead of deleting it was accepted in 70 of 70 cases, and 32 of 32 unmodified programs were accepted.

The sealed verdict is method failure. The protocol required at least 90% of rejections to carry an information flow or protocol selection error; 52 of 63 (0.8254) did. The other 11 were "Invalid Protocol Annotation" errors from 5 programs that pin protocols by hand, a category the sealed list did not include. Full numbers and limits: FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and measured

- Reproduced (released-output replay): the authors' own expectations at commit 34b7a4d. InformationFlowAnalysisTest passed 130 of 130 cases and ErrorsTest 118 of 118; 1 test disabled upstream was skipped. See BASELINE_FIDELITY.md.
- Extended: a single-delegation deletion test with a duplicate-line control, sealed in PROTOCOL.md before the evaluation run (results/freeze.json).
- Measured: 172 compiles (32 originals, 70 deletions, 70 duplicates), each with a gzip receipt in results/eval-run/receipts.
- Not checked: the paper's 300 ms bound on label inference time.

The site in `website/` shows each program, the struck line and the compiler's response, with the paper's method beside this extension.

## Install and run

Requirements: JDK 17, Python 3.13 with uv, Node 20.19 or later. Follow environment/README.md to clone and build Viaduct at the pinned commit next to this folder (`../../cache/viaduct-34b7a4d`).

- Unit tests: `environment/.venv/bin/python -m pytest -q tests`
- Evaluation run (about 15 minutes): `environment/.venv/bin/python scripts/run_mutants.py --slice eval`, then `environment/.venv/bin/python scripts/analyze.py results/eval-run`
- Independent validator: `python3 validate/validate_eval.py results/eval-run results/eval-validation.json`
- Rerun comparison: `python3 validate/compare_rerun.py <first run dir> <second run dir> <output json>`
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1)

## Evidence labels

Primary result: actual local execution. Validator: separately implemented local validation. Rerun: clean rerun (outcomes 172 of 172 identical; compiled output differed in 7 of 172 accepted compiles). Baseline: released-output replay. Timing claim: unrun. No result here is labelled fresh reproduced.

## Limits

- One commit, one cost model and one machine.
- A rejection shows a delegation is needed to compile, not that it is needed for the intended security property.
- Only single-line deletions were tested.
- The control does not separate the label checker from protocol selection.

## Licenses and credits

Our code: MIT (LICENSE). Viaduct program listings shown on the site keep Viaduct's MIT license. Details: THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Prepared by Harsh Kashyap with help from AI coding tools; every number was produced by the scripts here and checked by the validator. This project is not affiliated with or endorsed by Cornell University, the Viaduct authors or Andrew Myers.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
