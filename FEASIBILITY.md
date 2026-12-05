# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, Darwin 25.6.0).

## Tools and versions

- JDK: Amazon Corretto 17.0.20 (arm64), selected through `JAVA_HOME`; the build requests a Java 17 toolchain. JDK 25 is the system default and is not used.
- Gradle 8.14.3 from the repository wrapper (`gradle-wrapper.properties` sha256 e7b4d7f2edf511cac799802e08d0ac9ea3fd8f309fad984bdec6b40c2a796e94, distribution sha256 bd71102213493060956ec229d946beee57158dbd89d0e62b91bca0fa2c5f3531 as pinned in that file).
- Kotlin 1.9.24, clikt 4.4.0 and z3-turnkey 4.13.0, pinned by the repository version catalog `gradle/libs.versions.toml` (sha256 9868b8a354d7646271668a6b78014a1384645df6eda5517eb8c812daddd8626c). This catalog is the JVM lock; Maven Central resolved every dependency, and the 54 jars in the installed CLI are hashed in `environment/viaduct-cli-jars.sha256`.
- Python 3.13.14 through uv 0.11.31, with pytest 8.3.4 only. Lockfile: `environment/uv.lock`.
- No npm and no release binaries are needed.

## Pinned inputs

- Viaduct, https://github.com/apl-cornell/viaduct, commit 34b7a4df04ca7230abf62ad9f3abd17092a74d5c, MIT, cloned to `cache/viaduct-34b7a4d` (140 MB after the build).
- Installed CLI: `cli/build/install/cli/bin/cli`; `compiler-34b7a4d.jar` sha256 c2f87b5c066a9f92f9f326f18a39db920110d7dac0841528240f3ca8b3fdcf2b, `cli-34b7a4d.jar` sha256 a52325f47c745bc4bca2711384b1efc869b77cc8fb662151535d66db27bed62c.

## Commands actually used

```
cd toolkit && JAVA_HOME=/Library/Java/JavaVirtualMachines/amazon-corretto-17.jdk/Contents/Home \
  python3 -m prt heavy -- bash -c 'cd ../cache/viaduct-34b7a4d && ./gradlew --no-daemon \
  :compiler:test --tests "*InformationFlowAnalysisTest" --tests "*errors.ErrorsTest" :cli:installDist'
cd projects/study-110/environment && uv lock && uv sync
environment/.venv/bin/python -m pytest -q tests
```

## Preflight results

- Gradle build and the two baseline test classes: BUILD SUCCESSFUL in 4 min 18 s, exit 0 (log in `results/logs/baseline-gradle.log`).
- Package unit tests: 8 of 8 passed.
- One CLI compile of one program takes about 4 to 5 s, mostly JVM start and protocol selection. The development slice needs 73 compiles; the evaluation cohort needs 303 (about 25 minutes).
- No network access is needed after the build. No credentials are used; the runner passes only `PATH`, `JAVA_HOME` and `HOME` to the compiler.
