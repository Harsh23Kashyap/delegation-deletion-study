"""Primary endpoint and checks from a run's progress.jsonl.

Usage: python3 scripts/analyze.py results/<slice>-run
Writes results/<slice>-run/analysis.json and refuses to overwrite it.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import delegation_mutants as dm  # noqa: E402

SEED = 20261202
BOOTSTRAP = 10000


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def cluster_bootstrap(by_program, seed=SEED, reps=BOOTSTRAP):
    """95% percentile interval of the pooled rejection rate, resampling programs."""
    rng = random.Random(seed)
    keys = sorted(by_program)
    if not keys:
        return None
    rates = []
    for _ in range(reps):
        k = n = 0
        for _ in keys:
            r, t = by_program[rng.choice(keys)]
            k, n = k + r, n + t
        rates.append(k / n)
    rates.sort()
    return [round(rates[int(0.025 * reps)], 4), round(rates[int(0.975 * reps) - 1], 4)]


def design_effect(by_program):
    """Kish design effect from the variance of per-program rejection rates (ratio estimator)."""
    keys = sorted(by_program)
    n = sum(by_program[k][1] for k in keys)
    if n == 0 or len(keys) < 2:
        return None
    p = sum(by_program[k][0] for k in keys) / n
    if p in (0, 1):
        return 1.0
    m = n / len(keys)
    var_ratio = sum((by_program[k][0] - p * by_program[k][1]) ** 2 for k in keys) / ((len(keys) - 1) * m * m * len(keys))
    return round(var_ratio / (p * (1 - p) / n), 3)


def summarize(rows):
    deletes = [r for r in rows if r["kind"] == "delete"]
    by_program = {}
    for r in deletes:
        k, t = by_program.get(r["program"], (0, 0))
        by_program[r["program"]] = (k + (r["outcome"] != "accept"), t + 1)
    rejected = [r for r in deletes if r["outcome"] != "accept"]
    ifc = [r for r in rejected if r["outcome"].startswith("reject-ifc:")]
    authority = [r for r in rejected if r["outcome"].split(":", 1)[-1] in dm.AUTHORITY_CATEGORIES]
    originals = [r for r in rows if r["kind"] == "original"]
    dups = [r for r in rows if r["kind"] == "duplicate"]
    k, n = len(rejected), len(deletes)
    dup_ok = {(r["program"], r.get("line_index")) for r in dups if r["outcome"] == "accept"}
    discordant = sum((r["program"], r.get("line_index")) in dup_ok for r in rejected)
    return {
        "discordant_pairs": discordant,
        "programs": len(originals),
        "originals_accepted": sum(r["outcome"] == "accept" for r in originals),
        "duplicate_controls": len(dups),
        "duplicate_controls_accepted": sum(r["outcome"] == "accept" for r in dups),
        "delete_mutants": n,
        "delete_rejected": k,
        "rejection_rate": round(k / n, 4) if n else None,
        "wilson95": wilson(k, n),
        "cluster_bootstrap95": cluster_bootstrap(by_program),
        "design_effect": design_effect(by_program),
        "rejected_with_ifc_category": len(ifc),
        "ifc_rejection_rate": round(len(ifc) / n, 4) if n else None,
        "rejected_with_authority_category": len(authority),
        "authority_share_of_rejections": round(len(authority) / k, 4) if k else None,
        "ifc_share_of_rejections": round(len(ifc) / k, 4) if k else None,
        "outcome_counts": {o: sum(r["outcome"] == o for r in rows) for o in sorted({r["outcome"] for r in rows})},
        "timeouts_or_crashes": sum(r["outcome"] in ("timeout", "crash") for r in rows),
    }


def verdict(s):
    if s["originals_accepted"] != s["programs"] or s["duplicate_controls_accepted"] != s["duplicate_controls"]:
        return "method failure: an original or duplicate control was not accepted"
    lo, hi = s["cluster_bootstrap95"] or (None, None)
    if lo is None:
        return "inconclusive: no deletion mutants"
    if (s["authority_share_of_rejections"] or 0) < 0.9 and s["delete_rejected"]:
        return "method failure: under 90% of rejections carry an authority-dependent category"
    if lo >= 0.5 and s["discordant_pairs"] >= 10:
        return "supported: delegations load-bearing"
    if hi < 0.2:
        return "refuted: delegations mostly redundant"
    return "inconclusive"


def main():
    run = sys.argv[1]
    with open(os.path.join(run, "progress.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    s = summarize(rows)
    s["verdict"] = verdict(s)
    with open(os.path.join(run, "analysis.json"), "x") as f:
        json.dump(s, f, indent=1)
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
