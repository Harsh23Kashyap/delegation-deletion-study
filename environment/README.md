# Environment setup on a fresh machine

1. Install a JDK 17 (any vendor) and note its home directory.
2. Clone the compiler at the pinned commit:
   `git clone https://github.com/apl-cornell/viaduct cache/viaduct-34b7a4d && git -C cache/viaduct-34b7a4d checkout 34b7a4df04ca7230abf62ad9f3abd17092a74d5c`
3. Build the CLI and run the baseline tests (needs network for Maven Central, about 4 minutes):
   `cd cache/viaduct-34b7a4d && JAVA_HOME=<jdk17> ./gradlew --no-daemon :compiler:test --tests "*InformationFlowAnalysisTest" --tests "*errors.ErrorsTest" :cli:installDist`
4. Compare `cli/build/install/cli/lib/*.jar` against `viaduct-cli-jars.sha256` with `shasum -a 256 -c`, run from that lib directory.
5. Python side: `cd environment && uv sync`, then `environment/.venv/bin/python -m pytest -q tests` from the package root.
6. The runner `scripts/run_mutants.py` hard-codes the Corretto 17 path in `JAVA_HOME`; change that constant on another machine (this changes a sealed file, so record it as an amendment).
