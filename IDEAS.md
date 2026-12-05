# Ideas

## Candidates

1. Delegation-deletion sensitivity. For every `assume` line in the published passing programs, delete that one line and run the compiler. Count how many single deletions are rejected by the information flow check. Tests whether the delegations in the benchmark set are needed and whether the checker notices missing trust. Cost: one compiler call per mutant, about 150 calls.
2. Specialization size. Count the monomorphic function copies the new specialization creates on the polymorphism programs (for example `ExponentialSpecialization.via`) against the number of distinct argument-label tuples at call sites. Tests the claim that specialization "creates a minimum-sized set". Needs an instrumentation hook inside the compiler, so it costs a Kotlin patch.
3. Timing distribution for the 300 ms bound. Time label inference alone per benchmark, 10 repetitions after warm-up, and relate it to program size. Needs a Kotlin harness that calls the analysis directly; timing on a shared laptop is noisy.
4. Meet-on-left failure rate. Generate small random polymorphic signatures and count how often the solver refuses because a left-hand side keeps a meet (Section 6.2). Measures how restrictive the stated limitation is. Needs a generator for well-typed programs.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the original Viaduct paper (Acay, Recto, Gancher, Myers, Shi, "Viaduct: An Extensible, Optimizing Compiler for Secure Distributed Programs", PLDI 2021), which introduced the benchmark set but checks labels with hand-written abstract principals, so it has no delegation declarations to delete. Mutation testing of type checkers is a general technique; whether anyone has applied delegation deletion to an information flow checker is unknown here.

## Chosen hypothesis

Candidate 1, because it runs with the released command-line compiler and no code changes.

- Mechanism: a delegation `assume L1 trusts L2` adds an equation to the label lattice that lets data labelled with one principal flow where the other is required. If a program's flows depend on that equation, removing it leaves at least one flow constraint unsatisfiable, and the checker must raise an information flow error (one of Insecure Data Flow, Insecure Control Flow, Malleable Downgrade, Endorsement Changes Confidentiality, Declassify Changes Integrity, Information Flow Label Mismatch).
- Hypothesis: at least 50% of single-delegation-deletion mutants of the evaluation programs are rejected, and at least 90% of those rejections carry an information flow error category.
- Outcomes that can be told apart: rejection at or above 50% (delegations are load-bearing), under 20% (mostly redundant), in between or an interval crossing a threshold (inconclusive). A duplicated-delegation control must be accepted in every case; if not, the method is broken rather than the hypothesis.
