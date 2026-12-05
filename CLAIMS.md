# Claims

Every sentence and number for the site or the email. Machine copy with evidence pointers: claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | Deleting one assume ... trusts ... line made the Viaduct compiler reject the program in 63 of 70 deletion mutants (0.900), across 32 programs. | actual local execution | results/eval-run/analysis.json, results/eval-validation.json |
| C2 | The 95% cluster bootstrap interval is 0.8219 to 0.9697; the Wilson interval is 0.8077 to 0.9507. | actual local execution | results/eval-run/analysis.json, results/eval-validation.json |
| C3 | 70 of 70 duplicate controls and 32 of 32 unmodified originals were accepted, giving 63 discordant pairs. | actual local execution | results/eval-run/analysis.json |
| C4 | The sealed verdict is method failure: 52 of 63 rejections (0.8254) carried an authority-dependent category, under the sealed 90% threshold; the other 11 were Invalid Protocol Annotation, from 5 programs. | actual local execution | results/eval-run/analysis.json, PROTOCOL.md |
| C5 | Rejections by category: Insecure Data Flow 46, Insecure Control Flow 1, Invalid Protocol Annotation 11, No Applicable Protocol 5; information flow rejections were 47 of 70 (0.6714). | actual local execution | results/eval-run/analysis.json |
| C6 | An independent validator recomputed every count from 172 compile receipts, all matched, and it rejected 8 of 8 corrupted copies. | separately implemented local validation | results/eval-validation.json |
| C7 | The clean rerun did not match on compiled output for 7 of 172 accepted compiles, while 172 of 172 accept or reject outcomes matched. | clean rerun | results/rerun.json, results/rerun-disposition.json, results/rerun-validation.json |
| C8 | The paper's 300 ms label inference bound was not checked. | unrun | PROTOCOL.md, SOURCES.md |
| C9 | Replaying the authors' released expectations at commit 34b7a4d, InformationFlowAnalysisTest passed 130 of 130 cases (65 should-pass programs) and ErrorsTest passed 118 of 118 cases (59 should-fail programs); 1 test disabled upstream was skipped. | released-output replay | BASELINE_FIDELITY.md, results/baseline/ |

No claim is labelled fresh reproduced.
