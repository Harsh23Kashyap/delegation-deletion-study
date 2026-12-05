"""Accept a strike record exported by the site only if it ties back to the shipped data and to the compile log.

Usage: python3 website/tools/check_export.py <exported.json>
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REQUIRED = ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "program", "line", "struck_text", "outcome", "category", "control")


def main(path):
    rec = json.load(open(path))
    problems = [f"missing field {k}" for k in REQUIRED if k not in rec]
    if problems:
        return problems
    data_path = next((p for p in (os.path.join(PKG, "website", "dist", "data.json"), os.path.join(PKG, "website", "public", "data.json")) if os.path.exists(p)), None)
    if not data_path:
        return ["no shipped data.json to check against"]
    data = json.load(open(data_path))
    if rec["data_sha256"] != data["data_sha256"]:
        problems.append("data_sha256 does not match the shipped data")
    if rec["package_version"] != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not rec["claim_ids"] or not set(rec["claim_ids"]) <= known:
        problems.append(f"unknown claim ids {sorted(set(rec['claim_ids']) - known)}")
    case = next((c for c in data["cases"] if c["program"] == rec["program"]), None)
    strike = case and next((s for s in case["strikes"] if s["line"] == rec["line"]), None)
    if not strike:
        return problems + [f"no strike at {rec['program']} line {rec['line']}"]
    for field, key in (("struck_text", "text"), ("outcome", "outcome"), ("category", "category"), ("control", "control")):
        if rec[field] != strike[key]:
            problems.append(f"{field} {rec[field]!r} differs from shipped {strike[key]!r}")
    rows = {}
    for line in open(os.path.join(PKG, "results", "eval-run", "progress.jsonl")):
        r = json.loads(line)
        rows[r["n"]] = r
    d = rows.get(strike["delete_n"], {})
    if d.get("program") != rec["program"] or d.get("line_index", -2) + 1 != rec["line"] or d.get("outcome", "").startswith("reject") != (rec["outcome"] == "reject"):
        problems.append("record disagrees with results/eval-run/progress.jsonl")
    if "compare" in rec and rec["compare"] is not None:
        other = next((s for s in case["strikes"] if s["line"] == rec["compare"].get("line")), None)
        if not other or other["outcome"] != rec["compare"].get("outcome"):
            problems.append("compare entry does not match a strike in the same program")
    return problems


if __name__ == "__main__":
    found = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
