# Protocol: single-delegation deletion in Viaduct's published programs

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. The baseline replay and a development slice ran before the seal; no deletion or duplicate mutant of an evaluation program has been compiled. Exposure is recorded in `results/exposure-ledger.md`.

## Question

Do the `assume ... trusts ...` delegation declarations in the programs shipped with Viaduct (commit 34b7a4d, the implementation of arXiv 2504.20432v2) do work, in the sense that the compiler rejects the program when any one of them is removed?

## Hypothesis

A delegation adds congruences to the host trust lattice (`HostTrustConfiguration.congruence`, built from `AuthorityDelegationDeclarationNode`s). The label checker uses that lattice for flow constraints, and protocol selection uses it to keep only protocols whose authority acts for the required label (`selection/SelectionConstraintGenerator.kt:78`). If the published programs depend on their delegations, deleting one leaves a flow or authority requirement unsatisfiable. Prediction: at least 50% of single-delegation-deletion mutants are rejected, and at least 90% of rejections carry an authority-dependent error category.

## Data

- Viaduct at commit 34b7a4df04ca7230abf62ad9f3abd17092a74d5c, MIT, local clone `cache/viaduct-34b7a4d`.
- Source pool: `.via` files under `compiler/tests/should-pass`, `benchmarks/benchmarks` and `benchmarks/examples` that contain at least one line matching `^\s*assume\b`, deduplicated by file content.
- Development slice (used before the seal): `compiler/tests/should-pass/polymorphism`, 13 programs, 30 delegation lines.
- Evaluation pool after removing the development slice: 57 programs, 123 delegation lines.

## Evaluation cohort

Rule fixed now and implemented in `src/delegation_mutants.py::evaluation_cohort`: sort the 57 evaluation-pool programs by the sha256 of their repository path, then take whole programs in that order until the cohort holds at least 70 deletion mutants. At commit 34b7a4d this gives 32 programs, 70 deletion mutants, 70 duplicate controls and 32 originals: 172 compiles. The development slice is excluded by path and by content hash.

Why 70: the precision floor is a 95% interval half-width of 0.15 at the worst case p = 0.5, which needs 1.96² × 0.25 / 0.15² = 42.7 effective units. The development slice gave a design effect of 1.631 for clustering of mutants within programs, so 42.7 × 1.631 = 69.6, rounded up to 70.

## Methods

- For each cohort program: compile the unmodified file; for each delegation line, compile the file with that line deleted, and compile the file with that line duplicated.
- Compiler: `cli/build/install/cli/bin/cli compile <file>`, JDK 17, default LAN cost model and default selection solver, 300 s timeout per compile, environment limited to `PATH`, `JAVA_HOME`, `HOME`.
- Outcome per compile, from exit code and stderr (`classify`): accept (exit 0); reject with the printed error category (exit 1); crash (exit 2); timeout.
- Runner: `scripts/run_mutants.py --slice eval`, launched through `prt heavy`. It checks the seal, refuses to write into an existing run directory, keeps one gzip receipt per compile and appends each outcome to `progress.jsonl`.
- Analysis: `scripts/analyze.py results/eval-run`.

## Control

The duplicate control applies the same kind of one-line edit at the same line, but leaves the trust lattice unchanged, since a repeated congruence adds nothing. It must be accepted in every case. The unmodified originals must also be accepted. Both controls see the same parser, checker, selection solver and timeout as the deletion mutants.

## Primary endpoint

The rejection rate of deletion mutants: rejected deletion mutants divided by all deletion mutants in the cohort, with a 95% cluster-bootstrap interval. Numerical target: lower bound at or above 0.50.

## Analysis plan

- Independent unit: the program. Mutants are clustered within programs (1 to 4 per program); the interval is a percentile bootstrap resampling programs with replacement, 10,000 replicates, seed 20261202. The Wilson interval treating mutants as independent is reported beside it.
- Minimum detectable effect: with 70 mutants and design effect 1.631, the half-width is at most 0.15, so a true rate of 0.65 or more separates from 0.50, and a rate of 0.05 or less separates from 0.20.
- Discordant-pair floor: each deletion mutant is paired with its duplicate control. At least 10 discordant pairs (deletion rejected, duplicate accepted) are needed before a "supported" verdict is reported.
- Tie: there is no equivalence comparison; a bootstrap interval that crosses 0.50 or 0.20 is inconclusive.
- Mechanism check: at least 90% of rejected deletion mutants must carry an authority-dependent category: one of the 6 information flow categories, "No Applicable Protocol" or "Protocol Selection". Otherwise the verdict is "method failure".
- Verdicts: method failure if any original or duplicate control is not accepted, or the mechanism check fails; supported if the lower bound is at least 0.50; refuted if the upper bound is under 0.20; otherwise inconclusive. Timeouts and crashes count as non-accept for the rate and are reported separately.

### Discriminating-power check (development slice, before the seal)

On the 13 development programs, 13 of 13 originals and 30 of 30 duplicate controls were accepted, and 26 of 30 deletion mutants were rejected (0.867; Wilson 0.703 to 0.947; cluster bootstrap 0.692 to 1.000; design effect 1.631). The design shows the expected ordering: originals and controls accepted, deletions mostly rejected.

The check changed the design. Only 12 of the 26 rejections were information flow errors ("Insecure Data Flow"); 12 were "No Applicable Protocol" and 2 were "Protocol Selection". The first draft required 90% of rejections to be information flow errors, which the slice would have failed (12 of 26, 46%) for a reason that is part of the mechanism: protocol selection reads the same delegation lattice. The mechanism check was widened to authority-dependent categories before the seal; under it the slice gives 26 of 26. The share of information flow rejections is kept as a secondary measure.

## Secondary measures

- Information flow rejection rate: deletion mutants rejected with one of the 6 information flow categories, over all deletion mutants.
- Counts per error category, per program and per source folder.
- Seconds per compile (receipt), as a cost record only, not as a timing study.

## Costs

172 compiles at about 3 to 5 s each on the development slice, about 15 minutes of one CPU core with JVM start-up; no network, no credentials, under 50 MB of receipts and mutant files.

## Rerun tolerance

The compiler and the mutant generator are deterministic. A clean rerun must reproduce every per-mutant outcome exactly; the bootstrap interval must match to 4 decimal places with the fixed seed. Per-compile seconds may differ.

## Failure handling

- A compile that crashes or times out is kept, counted as non-accept, and listed. If more than 5 of 172 compiles crash or time out, the run is reported as inconclusive and a corrected run goes in an AMENDMENT-1.md with a new run directory.
- A run that stops partway keeps its directory; a restart uses a new directory named in an amendment.
- Changing the compiler path, JDK or timeout changes a sealed file, which needs an amendment.

## Validation scope

The validator recomputes the primary endpoint, the controls and the mechanism check from `progress.jsonl` and the gzip receipts (exit codes and stderr), without importing `src/` or `scripts/`. It does not re-derive whether each rejection is semantically correct; it checks only the recorded category.

## Unrun

- The evaluation run: `cd <workspace>/toolkit && python3 -m prt heavy -- ../projects/study-110/environment/.venv/bin/python ../projects/study-110/scripts/run_mutants.py --slice eval`
- The analysis: `cd . && environment/.venv/bin/python scripts/analyze.py results/eval-run`
- An independent validator in `validate/`, written by a different agent.
- A direct check of the 300 ms inference bound with a harness that times label inference alone. Not planned at this depth.
