# Findings: deleting one delegation from Viaduct's published programs

Evidence label: actual local execution, with separately implemented local validation and a clean rerun. Package state: locally frozen. Source: Viaduct at commit 34b7a4d (MIT), the implementation of arXiv 2504.20432v2 by Ren, Acay and Myers.

## Primary result

Deleting one `assume ... trusts ...` line made the compiler reject the program in 63 of 70 deletion mutants (0.900). The 95% cluster bootstrap interval, resampling the 32 programs, is 0.8219 to 0.9697; the Wilson interval treating mutants as independent is 0.8077 to 0.9507. The sealed target was a lower bound at or above 0.50, and the bound met it. The interval half-width of about 0.074 is inside the sealed precision floor of 0.15.

## Control beside it

The duplicate control repeats the same line instead of deleting it, which leaves the trust lattice unchanged. 70 of 70 duplicate controls were accepted, and 32 of 32 unmodified originals were accepted. That gives 63 discordant pairs (deletion rejected, duplicate accepted), above the sealed floor of 10.

## What failed

The sealed verdict is method failure, not supported. The protocol required at least 90% of rejections to carry an authority-dependent error category (the 6 information flow categories, "No Applicable Protocol" or "Protocol Selection"). 52 of 63 rejections (0.8254) did. The other 11 were "Invalid Protocol Annotation", all from 5 programs that pin protocols by hand: CommitmentToReplication2, CommitmentToReplication3, CommitmentToReplication4, CommitmentToLocal3 and aby/B2Y. That category was not in the sealed list. Adding it now would be a change made after seeing the data, so the verdict stands as method failure.

Breakdown of the 63 rejections: "Insecure Data Flow" 46, "Insecure Control Flow" 1, "Invalid Protocol Annotation" 11, "No Applicable Protocol" 5. Information flow rejections were 47 of 70 deletion mutants (0.6714). 7 deletions were accepted: 6 in commitment programs and 1 in Parser.via. There were 0 timeouts and 0 crashes in 172 compiles.

## Validation and rerun

An independent validator, written without importing the producer code, rebuilt the cohort from the protocol rule (pool of 57 programs and 123 delegation lines; cohort of 32 programs and 70 deletions) and recomputed every count from the 172 compile receipts. All counts matched, and it rejected 8 of 8 deliberately corrupted copies.

The clean rerun did not match on compiled output for 7 of 172 accepted compiles, while all 172 of 172 accept or reject outcomes matched. The 7 are 3 originals and 4 duplicate controls of TwoRoundBiddingErased.via, TwoRoundBidding.via and Equivocation.via, where the compiler printed a different host for some Local protocol placements between runs. The protocol assumed the compiler is deterministic; that holds for outcomes here but not for protocol selection output. The primary endpoint is unaffected.

## Limits

- One commit, one cost model (the default LAN model) and one machine. The 13 polymorphism programs were the development slice and are excluded from the result.
- The test says whether a delegation is needed for the program to compile. It does not say whether the delegation is needed for the security property the authors intended.
- Mutants are one line deletions only; removing two delegations together, or weakening one, was not tested.
- The duplicate control rules out edits in general as the cause of rejection, but it does not separate the label checker from protocol selection.

## Unrun

- The paper's one reported number, label inference finishing within 300 ms on all Viaduct benchmarks, was not checked. It needs a harness that times inference alone.
- A separate analysis counting "Invalid Protocol Annotation" as authority-dependent. It would need an AMENDMENT-1.md stating the reason, with the sealed verdict kept beside it.
- A fresh reproduction on a second machine or clean build.
