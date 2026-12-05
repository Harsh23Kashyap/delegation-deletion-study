# Substance

## What an expert learns

In 32 programs shipped with Viaduct, removing any one delegation made the compiler reject the program in 63 of 70 cases while 70 of 70 duplicated lines compiled, but 11 of the 63 rejections came through "Invalid Protocol Annotation" in hand-annotated programs, a path the sealed mechanism check did not list.

## Strongest objection

A compile failure shows that a delegation is needed for the program to typecheck and find a protocol, not that it is needed for the security goal the program's author had in mind; and the 11 protocol-annotation rejections suggest that in some programs the delegation is needed only because the author pinned protocols by hand.

## Auditor verdict

Accept. The finding is narrow but stated with its denominators (63 of 70 deletions, 70 of 70 controls, 32 of 32 originals), the sealed mechanism check failed and is reported as failed (52 of 63), and an independent validator and a clean rerun back every count. The objection above is real and is stated on the site and in the email. One wording note: "7 of 172 accepted compiles" in claim C7 means 7 compiles out of 172, all 7 accepted; 109 of the 172 compiles were accepted.
