"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUN = os.path.join(PKG, "results", "eval-run")
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim id set differs from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src or src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")

    analysis = json.load(open(os.path.join(RUN, "analysis.json")))
    for k, v in data["analysis"].items():
        if analysis.get(k) != v:
            problems.append(f"analysis.{k} differs from results")

    rows = [json.loads(line) for line in open(os.path.join(RUN, "progress.jsonl"))]
    by_n = {r["n"]: r for r in rows}
    cohort = json.load(open(os.path.join(RUN, "cohort.json")))
    if [c["program"] for c in data["cases"]] != cohort:
        problems.append("case list differs from cohort.json")
    strikes = [s for c in data["cases"] for s in c["strikes"]]
    deletes = [r for r in rows if r["kind"] == "delete"]
    if len(strikes) != len(deletes):
        problems.append(f"{len(strikes)} strikes vs {len(deletes)} delete rows")
    for case in data["cases"]:
        mutants = sorted(os.listdir(os.path.join(RUN, "mutants")))
        for s in case["strikes"]:
            d, dup = by_n[s["delete_n"]], by_n[s["duplicate_n"]]
            if d["program"] != case["program"] or d["kind"] != "delete" or d["line_index"] + 1 != s["line"]:
                problems.append(f"{case['name']} line {s['line']}: delete row mismatch")
            if (s["outcome"] == "reject") != d["outcome"].startswith("reject") or (s["category"] or None) != (d["outcome"].split(":", 1)[1] if ":" in d["outcome"] else None):
                problems.append(f"{case['name']} line {s['line']}: outcome mismatch")
            if dup["kind"] != "duplicate" or dup["line_index"] != d["line_index"] or (s["control"] == "accept") != (dup["outcome"] == "accept"):
                problems.append(f"{case['name']} line {s['line']}: control mismatch")
            original = open(os.path.join(RUN, "mutants", mutants[[r for r in rows if r["program"] == case["program"] and r["kind"] == "original"][0]["n"]]), encoding="utf-8").read().splitlines()
            deleted = open(os.path.join(RUN, "mutants", mutants[d["n"]]), encoding="utf-8").read().splitlines()
            if original[:d["line_index"]] + original[d["line_index"] + 1:] != deleted or original[d["line_index"]].strip() != s["text"]:
                problems.append(f"{case['name']} line {s['line']}: struck text does not match the mutant file")
    rejected = sum(s["outcome"] == "reject" for s in strikes)
    if rejected != analysis["delete_rejected"] or len(strikes) != analysis["delete_mutants"]:
        problems.append(f"strikes give {rejected} of {len(strikes)}, analysis gives {analysis['delete_rejected']} of {analysis['delete_mutants']}")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['cases'])} cases, {len(strikes)} strikes)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
