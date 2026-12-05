"""Compare the clean rerun with the first eval run under the PROTOCOL.md rerun rules.

Exact: every per-mutant record except timings, cohort.json, mutant file bytes, receipt
returncode, timed_out, stderr and stdout with the run directory path masked, and every
analysis.json field (the bootstrap interval is stored to 4 decimal places).
Excluded: seconds, wall-clock stamps and absolute paths.

Usage: python3 -B validate/compare_rerun.py results/eval-run results/rerun-clean/results/eval-run results/rerun.json
"""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(run):
    with open(os.path.join(run, "progress.jsonl")) as f:
        recs = [json.loads(x) for x in f if x.strip()]
    rc = {}
    for fn in sorted(os.listdir(os.path.join(run, "receipts"))):
        with gzip.open(os.path.join(run, "receipts", fn)) as f:
            r = json.load(f)
        rc[fn] = {k: r[k].replace(run, "<RUN>") if isinstance(r[k], str) else r[k]
                  for k in ("returncode", "timed_out", "stderr", "stdout")}
    mut = {}
    for fn in sorted(os.listdir(os.path.join(run, "mutants"))):
        with open(os.path.join(run, "mutants", fn), "rb") as f:
            mut[fn] = f.read()
    with open(os.path.join(run, "cohort.json")) as f:
        cohort = json.load(f)
    with open(os.path.join(run, "analysis.json")) as f:
        analysis = json.load(f)
    return recs, rc, mut, cohort, analysis


def main():
    a_dir, b_dir, out = (os.path.join(PKG, x) for x in sys.argv[1:4])
    if os.path.exists(out):
        sys.exit(f"{out} exists; rerun records are never overwritten")
    A, B = load(a_dir), load(b_dir)
    diffs = []
    ra, rb = A[0], B[0]
    if len(ra) != len(rb):
        diffs.append(f"record count {len(ra)} vs {len(rb)}")
    for x, y in zip(ra, rb):
        for k in ("n", "program", "kind", "line_index", "outcome", "returncode"):
            if x[k] != y[k]:
                diffs.append(f"progress n={x['n']} {k}: {x[k]} vs {y[k]}")
    for name in sorted(set(A[1]) | set(B[1])):
        if A[1].get(name) != B[1].get(name):
            diffs.append(f"receipt {name} differs")
    for name in sorted(set(A[2]) | set(B[2])):
        if A[2].get(name) != B[2].get(name):
            diffs.append(f"mutant {name} differs")
    if A[3] != B[3]:
        diffs.append("cohort.json differs")
    for k in sorted(set(A[4]) | set(B[4])):
        if A[4].get(k) != B[4].get(k):
            diffs.append(f"analysis.{k}: {A[4].get(k)} vs {B[4].get(k)}")
    rec = {
        "label": "clean rerun",
        "environment": ("same locked environment (environment/.venv from uv.lock, JDK 17 Corretto, "
                        "CLI build already in cache, no rebuild); PYTHONDONTWRITEBYTECODE=1, python -B, "
                        "PYTHONNOUSERSITE=1; new run directory results/rerun-clean/results/eval-run; "
                        "seal re-checked on copies of the 8 sealed files"),
        "commands": [
            "cd toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "
            "STUDY_PKG_OVERRIDE=<pkg>/results/rerun-clean ../projects/study-110/environment/.venv/bin/python -B "
            "../projects/study-110/scripts/run_mutants.py --slice eval",
            "environment/.venv/bin/python -B scripts/analyze.py results/rerun-clean/results/eval-run",
            "python3 -B validate/compare_rerun.py results/eval-run results/rerun-clean/results/eval-run results/rerun.json"],
        "compared": ["progress.jsonl[].{n,program,kind,line_index,outcome,returncode}",
                     "receipts[].{returncode,timed_out,stderr,stdout} with run path masked",
                     "mutants/* bytes", "cohort.json", "analysis.json (all fields)"],
        "excluded_fields": ["progress.jsonl[].seconds", "progress.jsonl[].at", "receipts[].seconds",
                            "receipts[].cmd and cwd and input_sha256 keys (absolute paths)"],
        "tolerances": {"per-mutant outcomes": "exact", "cluster_bootstrap95": "exact to 4 decimal places",
                       "all other analysis fields": "exact"},
        "compiles": {"first": len(ra), "rerun": len(rb)},
        "matched": not diffs,
        "differences": diffs[:50],
    }
    with open(out, "x") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False)
    print(json.dumps({"matched": rec["matched"], "n_differences": len(diffs), "first": diffs[:10]}, indent=1))


if __name__ == "__main__":
    main()
