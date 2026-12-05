# Data and licenses

| Item | Source | License | Where used |
|---|---|---|---|
| Viaduct compiler and its test and benchmark programs | https://github.com/apl-cornell/viaduct, commit 34b7a4df04ca7230abf62ad9f3abd17092a74d5c | MIT | compiled locally; program listings and mutants in results/eval-run/mutants and website/public/data.json |
| Paper arXiv 2504.20432v2 | https://arxiv.org/abs/2504.20432 | authors hold copyright, arXiv distribution | read only; not redistributed here |
| Compile receipts, progress logs, analysis outputs | produced by this project | MIT, with the Viaduct notice for any program text they quote | results/ |
| Our code (src, scripts, tests, validate, website source) | this project | MIT (LICENSE) | whole package |
| Python and npm dependencies | PyPI (pytest 8.3.4, pinned in environment/uv.lock), npm (Vite, TypeScript, pinned in website/package-lock.json) | MIT or Apache 2.0 | dev only |

No personal data is used. The Viaduct clone itself is not included; environment/README.md gives the clone and build commands, and environment/viaduct-cli-jars.sha256 pins the 54 CLI jars.
