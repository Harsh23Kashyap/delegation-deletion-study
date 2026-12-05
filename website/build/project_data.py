"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import gzip
import hashlib
import json
import os
import re

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUN = os.path.join(PKG, "results", "eval-run")
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
NOTICE_LINES = 12


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def receipts_digest(folder):
    joined = "".join(sha256(os.path.join(folder, f)) for f in sorted(os.listdir(folder)))
    return hashlib.sha256(joined.encode()).hexdigest()


def check_validations():
    names = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert names, "no validation results"
    for name in names:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            if rel.endswith("/ (concatenated sha256)"):
                got = receipts_digest(os.path.join(PKG, rel.split("/ (")[0]))
            else:
                got = sha256(os.path.join(PKG, rel))
            assert got == digest, f"{rel} changed after {name}"


def notice(stderr):
    """First lines of the compiler message, with local paths reduced to the mutant file name."""
    text = re.sub(r"/\S*/mutants/(\S+)", r"\1", stderr)
    text = re.sub(r"/(Users|home)/\S+", "<path>", text)
    return "\n".join(text.rstrip().splitlines()[:NOTICE_LINES])


def category(outcome):
    return outcome.split(":", 1)[1] if ":" in outcome else ""


def build_cases():
    rows = [json.loads(line) for line in open(os.path.join(RUN, "progress.jsonl"))]
    receipts = sorted(os.listdir(os.path.join(RUN, "receipts")))
    mutants = sorted(os.listdir(os.path.join(RUN, "mutants")))
    by_program = {}
    for row in rows:
        by_program.setdefault(row["program"], []).append(row)
    cases = []
    for program in json.load(open(os.path.join(RUN, "cohort.json"))):
        group = by_program[program]
        original = next(r for r in group if r["kind"] == "original")
        src_name = mutants[original["n"]]
        lines = open(os.path.join(RUN, "mutants", src_name), encoding="utf-8").read().splitlines()
        strikes = []
        for d in (r for r in group if r["kind"] == "delete"):
            dup = next(r for r in group if r["kind"] == "duplicate" and r["line_index"] == d["line_index"])
            rec = json.load(gzip.open(os.path.join(RUN, "receipts", receipts[d["n"]])))
            strikes.append({
                "line": d["line_index"] + 1,
                "text": lines[d["line_index"]].strip(),
                "outcome": "reject" if d["outcome"].startswith("reject") else "accept",
                "category": category(d["outcome"]),
                "notice": notice(rec["stderr"]) if d["outcome"].startswith("reject") else "",
                "control": "accept" if dup["outcome"] == "accept" else "reject",
                "delete_n": d["n"],
                "duplicate_n": dup["n"],
            })
        cases.append({"program": program, "name": os.path.basename(program), "original": original["outcome"], "source": lines, "strikes": strikes})
    return cases


def main():
    check_validations()
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    analysis = json.load(open(os.path.join(RUN, "analysis.json")))
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "analysis": {k: analysis[k] for k in ("delete_mutants", "delete_rejected", "programs", "outcome_counts", "verdict")},
        "source_commit": "34b7a4d",
        "cases": build_cases(),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
