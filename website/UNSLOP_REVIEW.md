# Unslop review

Checklist: Unslop by Damir Sokolovsky, `references/signs.md` (CC BY 4.0, commit 620163e). Screens reviewed as images: desktop first two screens (1440 wide), tablet at 200% text and phone at 250% text, from the QA run before the last one.

## Signs found and fixed

- Type: hyphenation split code and mono text ("as-sume", "reject-ed" in the verdict line). Fixed with `hyphens: none` on code, mono, pre and the verdict.
- Spacing: the margin mark under a struck line sat flush with the line numbers instead of the code column. Moved it to the code column (4ch indent, 2px and 6px vertical steps).
- Layout, from the first QA run: listings and the bench title overflowed at phone width and at 200% and 250% text, and code was squeezed into a narrow column. Listings are now named, focusable scroll regions with unwrapped source; grid children have `min-width: 0`; long paths wrap.
- Layout shift: CLS was 0.21 (mobile) and 0.14 (desktop) when the app replaced the loading line. `main` now reserves the viewport height; the final run measured CLS 0 on both.

## Signs checked and absent

No gradients, glows, blobs, glass cards or colored shadows. One accent (#cc006c light, #ff6fae dark) used only for the strike rule, rejected marks and the two primary actions. Headings at weight 400 and 500. No uppercase tracked labels, no emoji, no badges or pills, no exclamation marks or hype words. One chart, one series pair (filled for rejected, outlined for accepted). Motion is one user-started, finite step-through; hover is a surface step and press a 0.98 scale.

## Left as is

- The "Saved results loaded" status line stays visible under the masthead so the live region keeps its text; it is muted and short.
- The 250% phone page is long (about 45,000 px) because every section stacks to one column; it reads in order with no clipped text.
