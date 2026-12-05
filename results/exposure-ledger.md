# Exposure ledger

What has been seen before the seal, so the evaluation cohort stays unexamined.

| Date | What was run or read | Programs touched | Part of the evaluation cohort? |
|---|---|---|---|
| 2026-12-02 | Repository tests InformationFlowAnalysisTest and ErrorsTest (baseline) | all 65 should-pass and 59 should-fail programs, unmodified | Unmodified originals only; their acceptance was known from the released tests. No deletion or duplicate mutant of an evaluation program was compiled. |
| 2026-12-02 | grep counts of `assume` lines per folder | file and line counts only | Counts only, no outcomes |
| 2026-12-02 | Development slice: deletion and duplicate mutants of `compiler/tests/should-pass/polymorphism` (13 programs with a delegation line) | dev slice only | No |
| 2026-12-02 | evaluation_cohort rule evaluated for counts (32 programs, 70 deletion mutants, 172 compiles) | evaluation paths and line counts only | Counts only, no compile of any evaluation mutant |
