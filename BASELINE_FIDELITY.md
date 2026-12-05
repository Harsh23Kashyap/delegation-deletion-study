# Baseline fidelity

Written 2026-12-02 before the baseline ran. The Verdict section was added after.

## Reported

- The paper (arXiv 2504.20432v2, Section 6.3) reports one number: label inference "terminates within 300 milliseconds" on all Viaduct benchmarks, on a 2023 MacBook Air with an M2 chip. It gives no table and no per-program result.
- The authors release the expected outcome of every test program with the code, at commit 34b7a4d. Each of the 65 `.via` files under `compiler/tests/should-pass` is expected to pass the information flow check. Each of the 59 `.via` files under `compiler/tests/should-fail` names, in its first-line comment, the compilation error class it must raise. These expectations are the released outputs used here.

## Ours

- Machine: Apple silicon Mac laptop (not an M2 MacBook Air), JDK 17 (Amazon Corretto 17.0.20) as the Gradle toolchain the build requests, Gradle 8.14.3 through the repository wrapper.
- No retraining applies. The baseline replays the released expectations: it runs the repository's own JUnit tests `InformationFlowAnalysisTest` (should-pass, check and constraint graph export) and `ErrorsTest` (should-fail, expected error class and message format).
- No timing study. Gradle test reports record per-test durations; we read them as a coarse check of the 300 ms bound, not as a measurement of inference alone, because each test also parses and elaborates the program.

## Tolerance

- Counts: exact match. 65 of 65 should-pass programs pass the information flow test, and 59 of 59 should-fail programs raise their named error. Any mismatch is a discrepancy to explain before the seal.
- Timing: the 300 ms bound counts as consistent if every should-pass information flow test case reports under 1 s in the Gradle XML report, allowing for JIT warm-up, parsing and a different machine. A case over 1 s is reported, not treated as a failure of the claim.

## Verdict

Run 2026-12-02, evidence label: released-output replay (actual local execution of the authors' own tests). Command: `./gradlew --no-daemon :compiler:test --tests "*InformationFlowAnalysisTest" --tests "*errors.ErrorsTest" :cli:installDist` with JDK 17, through `prt heavy`. BUILD SUCCESSFUL in 4 min 18 s, exit 0. Log: `results/logs/baseline-gradle.log`; JUnit XML reports: `results/baseline/*.xml.gz`.

- Should-pass: 130 of 130 test cases passed (65 programs, 2 tests each: check, and constraint graph export). Matches 65 of 65.
- Should-fail: 118 of 118 test cases passed (59 programs, 2 tests each: expected error class, and message format). Matches 59 of 59. One manual test, `print error messages`, is disabled upstream and was skipped.
- Timing: the slowest should-pass information flow test case took 0.817 s; 0 of 130 exceeded 1 s. This is consistent with the stated tolerance. It is not a check of the 300 ms bound itself, because each case also parses and elaborates and the first cases include JIT warm-up.

Within tolerance on both counts. The baseline reproduces the released expectations.
