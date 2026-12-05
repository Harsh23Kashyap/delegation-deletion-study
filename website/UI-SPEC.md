# UI spec: one struck delegation

Written before the markup. The site shows one study of Viaduct's trust delegation (arXiv 2504.20432v2, Ren, Acay and Myers) and our deletion test on its published programs.

## Audience and job

A programming languages reader, most likely the paper's authors or their students, who has two minutes. The job: see what was asked, what the paper showed, what we reproduced, what we changed and measured, then open one real program, strike one `assume ... trusts ...` line and read what the compiler said, beside the control that repeats the same line. Export that one record and check it.

## Object the design comes from

The research object is a source listing in which a few lines grant trust (`assume alice trusts trusted`). Our test deletes one such line. The closest physical thing is a contract under review: numbered clauses, one struck through in red ink with a margin note saying what follows. So the page reads as a redlined listing, not a dashboard.

## Type pairing

- Headings: Bodoni 72, then Didot, then a serif fallback. Weight 400 and 500 only, sizes for hierarchy.
- Text: Charter, then Iowan Old Style, then Georgia.
- Source, line numbers and figures: Courier New, then Menlo, then ui-monospace. Tabular figures everywhere a count appears.
- All system stacks; no web fonts are downloaded.

## Palette and contrast

One neutral ramp tinted toward paper, one accent used only for the strike rule, rejected marks and the primary action.

| Role | Light | Dark |
|---|---|---|
| Page | #f6f1e7 | #16130f |
| Raised sheet | #fbf8f1 | #201c17 |
| Text | #1f1a14 | #ece5d8 |
| Muted text | #5b5246 | #b3a998 |
| Hairline | #cbbfa9 | #4a4237 |
| Accent (strike, reject) | #cc006c | #ff6fae |

Every text and line pair is in `palette.json` and checked by `prt contrast`; body text pairs are above 4.5:1, the accent on the page is 4.9:1 light and above 4.5:1 dark.

## Spacing

4px grid. Page edge 24 on phones, 32 above 48rem. Inside a sheet 20 to 24. Listing rows share one line height (1.5). Sections are separated by 48; items inside a section by 12 to 16.

## Layout archetype

Redlined deed. First screen: a narrow margin column with the question, what the paper showed and our finding with its denominator and control, set beside one saved program printed as a numbered listing with one delegation struck. Then the paper half and our half as two facing columns, each heading naming its own setting. Then the clause bench (the one application view). Then one measured chart. Then closed disclosures. Columns stack to one at narrow widths and at 200% and 250% text.

## Signature visualisation

The proofreader's strike: the deleted `assume` line is drawn as real source text with one 2px accent rule through it, and a margin mark in mono gives the verdict ("rejected: Insecure Data Flow" or "accepted"). The control line beside it is printed twice with a plain hairline bracket. The same mark appears in the bench and in the chart legend, nowhere else.

## The one chart

A 32-row strip, one row per program in the cohort, each row a run of small squares, one per deletion: filled accent for rejected, open outline for accepted. Squares are grouped by error category through a short mono label. It is measured data from the eval run, not decoration, and it sits in a named, focusable scroll region.

## Control states

Program list (select), strike picker (radio buttons, one per deletion line), compare picker (select of the other deletions in the same program, or none), export button. Every control 44px tall, visible 3px focus ring, disabled state only when a program has a single deletion (compare then says "No other line in this program"). Hover is a surface step, never a scale.

## Motion

One user-started step-through in the bench: "Step through lines" walks the strike across the program's deletion lines, one every 1.2 s, then stops. It is finite, has Pause, pauses on hidden tabs, and under reduced motion the button is hidden and the listing shows the selected line at once.

## Copy tone

Plain, short, with denominators. Headings name their setting ("Paper: label inference with delegation", "Our test: deleting one delegation, eval cohort of 32 programs"). The sealed verdict "method failure" is stated as such next to the result, with the reason, never softened.

## References used

1. A printed legal redline (struck clauses, margin notes): decided the strike mark and the margin column.
2. The Viaduct repository's own test layout (`should-pass`, `should-fail`): decided that the bench lists programs by their repository path.
3. Edward Tufte's small multiples: decided the one chart is a strip of per-program runs, not a bar total.
4. Unslop by Damir Sokolovsky, `references/signs.md`: decided one accent, sentence-case labels, no glow, no badge pills, mono figures.
5. The compiler's own error banner (`-- INSECURE DATA FLOW -`): decided to show the notice verbatim in mono inside the bench.
