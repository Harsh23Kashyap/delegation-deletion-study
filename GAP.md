# Gap analysis

Paper: Ren, Acay, Myers, "An Algebraic Approach to Asymmetric Delegation and Polymorphic Label Inference (Technical Report)", arXiv 2504.20432v2. Code: Viaduct, commit 34b7a4d, MIT.

## Demonstrated

- An algebra for labels with delegation declared separately from labels: labels live in a free distributive lattice over host names, and `assume ... trusts ...` declarations, split into confidentiality and integrity, add equations to it (Sections 3 to 5).
- A label inference procedure with bounded polymorphism, proved to terminate with the minimal-authority solution or fail correctly (Theorem 8, Appendix D). The proof assumes a finite map and a finite lattice.
- An implementation inside the Viaduct compiler. The only measurement is one sentence in Section 6.3: inference terminates within 300 ms on all Viaduct benchmarks on a 2023 M2 MacBook Air. The paper lists no benchmarks, no per-program times and no counts.
- The repository adds what the paper does not print: 65 should-pass and 59 should-fail test programs with their expected outcomes, and 24 benchmark programs.

## Reproducible here

- The compiler builds with the Gradle wrapper on a CPU laptop with JDK 17; no cryptographic backend is needed to check labels.
- The released expectations (should-pass accepted, each should-fail program raising the error class named in its first line) can be replayed with the repository's own JUnit tests. That is the baseline.
- The 300 ms bound can be checked only coarsely: test timings include parsing and elaboration, and the machine differs.

## Weakness

- The evaluation does not show that the delegation declarations in the published programs do any work. A program whose `assume` lines could all be removed and still check gives no evidence for the delegation algebra. The paper never reports how many of its programs depend on a delegation.
- The test suite has negative programs for many error kinds but they are hand-written; none is derived from a passing program by removing trust. So the suite does not show that the checker notices when a needed delegation goes missing.
- Timing is one upper bound with no distribution and no program sizes.

## Prior work

- Viaduct itself (Acay, Recto, Gancher, Myers, Shi, PLDI 2021) introduced the compiler and the benchmark set, with the older hand-written abstract principals the paper replaces (Fig. 1 of the paper).
- The solver follows Rehof and Mogensen's fixed-point method for constraints over a lattice (cited in Section 6.2).
- The paper does not perform a delegation-removal or mutation study, and nothing in the reading suggests later work did. No literature search was made at this depth.

## Outcomes

- Useful: single-delegation deletion is rejected by the information flow check in at least half of the evaluation mutants, and the rejections carry information flow error categories. This is evidence that the published programs exercise the delegation algebra and that the checker detects missing trust.
- Tie or partial: rejection between 20% and 50%, or a confidence interval that spans both thresholds. Report as inconclusive about how load-bearing delegations are.
- Failure of the hypothesis: rejection under 20%, meaning most published delegations are redundant for checking. This is still a reportable result about the benchmark set.
- Failure of the method: the control (a duplicated delegation line) is rejected for more than 0 of the control mutants, or rejected mutants fail mostly with non-information-flow errors. Then the deletion pipeline is not measuring delegation.
