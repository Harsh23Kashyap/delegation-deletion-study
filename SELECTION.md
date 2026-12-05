# Paper selection

Checked 2026-12-02. Candidates came from the arXiv author listing for "Andrew C. Myers", newest first. Two were examined, as the speed-first rule allows; the second passed the gate and was chosen.

## Candidate 1: Type-Confusion Security

- arXiv 2611.20298v1, 2026-11-15, https://arxiv.org/abs/2611.20298
- Authors: Silei Ren, Hanxi Chen, Suraaj Kanniwadi, Andrew C. Myers (Myers last of 4). The paper notes the first two authors contributed equally.
- Content: defines type confusion security as a real-ideal emulation and proves it for an information-flow-typed core calculus; the proof is mechanized in Lean 4 with Mathlib.
- Code: the Data-Availability Statement says the Lean artifact is in the paper's supplementary material and "We will submit the Lean artifact for evaluation." No public repository URL appears in the arXiv source. License: none found.
- Data: none (a proof development).
- Feasibility gate: authorship pass; access pass (arXiv); artifact FAIL (no public code); data not applicable; compute fit unknown (Lean with Mathlib needs a large download); scale not applicable.
- Result: fails the gate on the artifact. Substance not scored.

## Candidate 2: An Algebraic Approach to Asymmetric Delegation and Polymorphic Label Inference (Technical Report)

- arXiv 2504.20432v2, https://arxiv.org/abs/2504.20432, 26 pages. No venue is printed on the arXiv version.
- Authors: Silei Ren (Cornell), Coşku Acay (Observe, Inc.), Andrew C. Myers (Cornell). Myers is last of 3. Affiliations and emails are taken from the arXiv source's author block.
- Content: an algebraic semantics for information flow labels with asymmetric delegation, an algorithm that statically checks nonmalleable information flow, and a label inference procedure with bounded label polymorphism, implemented in the Viaduct compiler.
- Code: https://github.com/apl-cornell/viaduct, branch master, commit 34b7a4df04ca7230abf62ad9f3abd17092a74d5c (2025-09-02). LICENSE read: MIT License, "Copyright (c) 2019 APL Cornell". The delegation syntax and solver are on master (for example `compiler/src/main/kotlin/io/github/aplcornell/viaduct/security/solver/ConstraintSystem.kt`).
- Data: the repository's own programs, under the same MIT license. Counted at that commit: 24 programs in `benchmarks/benchmarks`, 2 in `benchmarks/examples`, 59 in `compiler/tests/should-fail`, 14 in `compiler/tests/should-pass/polymorphism`, 164 `.via` files in all.
- Result to reproduce: Section 6.3 states that "On all of the Viaduct benchmarks, it terminates within 300 milliseconds on a Macbook air 2023 with an M2 chip." The paper reports no count table. The repository's should-pass and should-fail suites give an accepted-versus-rejected count for the same checker, which is the preferred kind of result.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass (arXiv PDF and source).
  - Artifact: pass (MIT).
  - Data: pass (public, in the repository).
  - Compute fit: expected pass, unverified. The compiler is Kotlin on the JVM, built with the Gradle wrapper; JDK 17 and 21 are installed. The build needs Maven downloads, including the `aby-java` 0.2.2 library. Type checking and label inference need no cryptographic backend. Docker is not needed for compiling (the repository's Dockerfile is optional). The build has not been tried yet.
  - Scale: pass. The full benchmark set runs as published; it is small.
- Risk: the only quantitative claim is a wall-clock bound, so it is stated as a timing check, not a timing study. The primary measure for this package should be the accept and reject counts on the published programs.
- Substance scores:
  - Scientific value 20 of 30: label inference over a delegation-aware lattice, with a soundness and minimality theorem (Theorem 8).
  - Centrality 22 of 25: information flow control and label models are central to Myers's work (Jif, Fabric, Viaduct).
  - Headroom 13 of 20: the paper gives one sentence of evaluation and no counts, so measured counts add evidence.
  - Scale invariance 13 of 15: the benchmark set runs at full size.
  - Application and fit 7 of 10.
  - Total: 75 of 100.

## Chosen paper

Chosen paper: Candidate 2, "An Algebraic Approach to Asymmetric Delegation and Polymorphic Label Inference" (arXiv 2504.20432v2). It is the first of the 2 candidates to pass the gate. It has MIT-licensed code and public benchmark programs, and a checker whose accept and reject results can be counted on a CPU laptop. Candidate 1 has no public artifact.
