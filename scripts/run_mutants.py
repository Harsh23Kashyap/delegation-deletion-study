"""Compile every original, deletion and duplicate mutant with the Viaduct CLI and record the outcome.

Usage: python3 scripts/run_mutants.py --slice dev|eval [--timeout S]
The eval slice refuses to start unless the seal in results/freeze.json is intact.
"""
import argparse
import json
import os
import sys
import time

CODE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(CODE))
PKG = os.environ.get("STUDY_PKG_OVERRIDE", CODE)
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
sys.path.insert(0, os.path.join(CODE, "src"))

from prt import integrity  # noqa: E402
import delegation_mutants as dm  # noqa: E402

REPO = os.path.join(ROOT, "cache", "viaduct-34b7a4d")
CLI = os.path.join(REPO, "cli", "build", "install", "cli", "bin", "cli")
JAVA_HOME = "/Library/Java/JavaVirtualMachines/amazon-corretto-17.jdk/Contents/Home"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slice", choices=("dev", "eval"), required=True)
    ap.add_argument("--timeout", type=int, default=300)
    a = ap.parse_args()

    if a.slice == "eval":
        if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
            sys.exit("no seal: run prt seal first")
        changed = integrity.check_seal(PKG)
        if changed:
            sys.exit("seal broken: " + "; ".join(changed))

    out_dir = os.path.join(PKG, "results", f"{a.slice}-run")
    if os.path.exists(out_dir):
        sys.exit(f"{out_dir} exists; results are never overwritten")
    os.makedirs(os.path.join(out_dir, "mutants"))
    os.makedirs(os.path.join(out_dir, "receipts"))
    progress = os.path.join(out_dir, "progress.jsonl")

    env = {"PATH": "/usr/bin:/bin", "JAVA_HOME": JAVA_HOME, "HOME": os.environ.get("HOME", "/tmp")}
    programs = dm.cohort(REPO, "dev") if a.slice == "dev" else dm.evaluation_cohort(REPO)
    with integrity.open_new(os.path.join(out_dir, "cohort.json"), "x") as f:
        json.dump(programs, f, indent=1)

    for n, (prog, kind, line, text) in enumerate(dm.mutants(REPO, programs)):
        name = f"{n:04d}-{kind}-{os.path.basename(prog)}"
        src = os.path.join(out_dir, "mutants", name)
        with integrity.open_new(src, "x") as f:
            f.write(text)
        receipt = integrity.run_with_receipt(
            [CLI, "compile", src], os.path.join(out_dir, "receipts", name + ".json.gz"),
            cwd=REPO, timeout=a.timeout, env=env, inputs=(src,))
        integrity.append_progress(progress, {
            "n": n, "program": prog, "kind": kind, "line_index": line,
            "outcome": dm.classify(receipt["returncode"], receipt["timed_out"], receipt["stderr"]),
            "returncode": receipt["returncode"], "seconds": receipt["seconds"], "at": time.time(),
        })
    print(f"done: {n + 1} compiles, progress in {progress}")


if __name__ == "__main__":
    main()
