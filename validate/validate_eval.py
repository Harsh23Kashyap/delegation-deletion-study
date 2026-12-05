"""Independent validator for the single-delegation deletion run.

Reads only raw outputs (progress.jsonl, gzip receipts, mutant files, cohort.json),
the Viaduct clone and PROTOCOL.md rules. Does not import src/ or scripts/.

Usage: python3 -B validate/validate_eval.py results/eval-run results/eval-validation.json
"""
import copy
import gzip
import hashlib
import json
import math
import os
import random
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "viaduct-34b7a4d")

# The 6 subclasses of InformationFlowError in compiler/src/main/.../errors at commit 34b7a4d.
IFC = {"Insecure Data Flow", "Insecure Control Flow", "Information Flow Label Mismatch",
       "Malleable Downgrade", "Declassify Changes Integrity", "Endorsement Changes Confidentiality"}
AUTHORITY = IFC | {"No Applicable Protocol", "Protocol Selection"}
# Every category string defined in the compiler's errors package.
ALL_CATEGORIES = AUTHORITY | {
    "Control Error", "Extra Argument", "Interpreter Error", "Invalid Protocol Annotation",
    "Malformed Protocol Annotation", "Name Clash", "Naming Error", "No Hosts", "No Main",
    "No Protocol Annotation", "Out Parameter Initialization Error", "Parameter Direction Mismatch",
    "Parse Error", "Runtime Error", "Type Mismatch", "Unknown Datatype", "Unknown Method"}
POOL_DIRS = ("compiler/tests/should-pass", "benchmarks/benchmarks", "benchmarks/examples")
DEV_DIR = "compiler/tests/should-pass/polymorphism"
ASSUME = re.compile(r"^\s*assume\b")
SEED, REPS = 20261202, 10000


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    with open(p, "rb") as f:
        return sha_bytes(f.read())


def category_from_stderr(stderr):
    m = re.search(r"^-- (.+?) - ", stderr, re.M)
    if not m:
        return None
    head = m.group(1).strip().lower()
    for c in ALL_CATEGORIES:
        if c.lower() == head:
            return c
    return "UNKNOWN:" + m.group(1)


def outcome_from_receipt(r):
    if r["timed_out"]:
        return "timeout"
    if r["returncode"] == 0:
        return "accept"
    if r["returncode"] == 1:
        return "reject:" + str(category_from_stderr(r["stderr"]))
    return "crash"


def eval_cohort_independent():
    """PROTOCOL.md cohort rule, reimplemented from the text."""
    seen, pool, dev_hashes = set(), [], set()
    for root, _, files in os.walk(os.path.join(REPO, DEV_DIR)):
        for fn in files:
            if fn.endswith(".via"):
                dev_hashes.add(sha_file(os.path.join(root, fn)))
    paths = []
    for d in POOL_DIRS:
        for root, _, files in os.walk(os.path.join(REPO, d)):
            for fn in files:
                if fn.endswith(".via"):
                    paths.append(os.path.relpath(os.path.join(root, fn), REPO))
    for rel in sorted(paths):
        with open(os.path.join(REPO, rel), "rb") as f:
            data = f.read()
        lines = data.decode().split("\n")
        if not any(ASSUME.match(x) for x in lines):
            continue
        h = sha_bytes(data)
        if h in seen:
            continue
        seen.add(h)
        if rel.startswith(DEV_DIR + "/") or h in dev_hashes:
            continue
        pool.append((rel, sum(1 for x in lines if ASSUME.match(x))))
    pool.sort(key=lambda t: sha_bytes(t[0].encode()))
    cohort, total = [], 0
    for rel, k in pool:
        if total >= 70:
            break
        cohort.append(rel)
        total += k
    return len(pool), sum(k for _, k in pool), cohort, total


def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(c - h, 4), round(c + h, 4)]


def cluster_bootstrap(per_prog):
    rng = random.Random(SEED)
    keys = sorted(per_prog)
    rates = []
    for _ in range(REPS):
        k = n = 0
        for _ in keys:
            r, m = per_prog[rng.choice(keys)]
            k += r
            n += m
        rates.append(k / n)
    rates.sort()
    lo, hi = rates[int(0.025 * REPS)], rates[int(0.975 * REPS) - 1]
    mean = sum(rates) / REPS
    var = sum((x - mean) ** 2 for x in rates) / (REPS - 1)
    return [round(lo, 4), round(hi, 4)], var


def run_checks(records, receipts, mutants, cohort, analysis):
    """Return (checks, recomputed). receipts and mutants are name -> object/bytes."""
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    check("record count 172", len(records) == 172, f"{len(records)} records")
    check("n is 0..N-1 in file order", [r["n"] for r in records] == list(range(len(records))))
    names = [f"{r['n']:04d}-{r['kind']}-{os.path.basename(r['program'])}" for r in records]
    check("one receipt and one mutant per record, no extras",
          set(names) == set(receipts) == set(mutants) and len(set(names)) == len(names),
          f"{len(receipts)} receipts, {len(mutants)} mutants")

    # Cohort membership against the protocol rule.
    pool_n, pool_lines, cohort_ind, del_ind = eval_cohort_independent()
    check("evaluation pool 57 programs, 123 delegation lines", (pool_n, pool_lines) == (57, 123),
          f"{pool_n} programs, {pool_lines} lines")
    check("cohort.json equals independent cohort rule", cohort == cohort_ind,
          f"independent: {len(cohort_ind)} programs, {del_ind} deletions")
    progs_in_records = []
    for r in records:
        if r["program"] not in progs_in_records:
            progs_in_records.append(r["program"])
    check("record programs equal cohort, in order", progs_in_records == cohort)

    # Per-record identities: mutant text, receipt binding, outcome.
    bad_text, bad_bind, bad_out, bad_struct = [], [], [], []
    for r, name in zip(records, names):
        if name not in receipts or name not in mutants:
            bad_bind.append(name)
            continue
        with open(os.path.join(REPO, r["program"]), "rb") as f:
            src = f.read().decode()
        lines = src.split("\n")
        text = mutants[name].decode()
        if r["kind"] == "original":
            want = src
        elif r["line_index"] is None or not ASSUME.match(lines[r["line_index"]]):
            bad_struct.append(name)
            continue
        elif r["kind"] == "delete":
            want = "\n".join(lines[:r["line_index"]] + lines[r["line_index"] + 1:])
        elif r["kind"] == "duplicate":
            i = r["line_index"]
            want = "\n".join(lines[:i + 1] + [lines[i]] + lines[i + 1:])
        else:
            bad_struct.append(name)
            continue
        # Compare logical lines: the protocol defines the edit per line, and a file whose
        # last line has no newline may gain one after a deletion (2 programs here).
        if text.splitlines() != want.splitlines():
            bad_text.append(name)
        rc = receipts[name]
        digests = list(rc.get("input_sha256", {}).values())
        if digests != [sha_bytes(mutants[name])] or not rc["cmd"][-1].endswith("/" + name):
            bad_bind.append(name)
        o = outcome_from_receipt(rc)
        recorded = r["outcome"]
        rec_norm = recorded.replace("reject-ifc:", "reject:").replace("reject-other:", "reject:")
        if o != rec_norm or rc["returncode"] != r["returncode"]:
            bad_out.append(f"{name}: receipt {o}, record {recorded}")
        if o.startswith("reject:") and recorded.startswith("reject-ifc:") != (o[7:] in IFC):
            bad_out.append(f"{name}: ifc tag mismatch")
    check("mutant lines equal rule applied to repo file", not bad_text, "; ".join(bad_text[:5]))
    check("line_index points at an assume line; kinds valid", not bad_struct, "; ".join(bad_struct[:5]))
    check("receipt hash and command bound to mutant file", not bad_bind, "; ".join(bad_bind[:5]))
    check("recorded outcome equals outcome from receipt", not bad_out, "; ".join(bad_out[:5]))
    per = {}
    for r in records:
        per.setdefault(r["program"], {"original": 0, "delete": 0, "duplicate": 0})[r["kind"]] += 1
    check("each program: 1 original, deletes equal duplicates",
          all(v["original"] == 1 and v["delete"] == v["duplicate"] >= 1 for v in per.values()))

    # Recompute from receipts only.
    outs = {name: outcome_from_receipt(receipts[name]) for name in names if name in receipts}
    kinds = {name: r for name, r in zip(names, records)}
    orig = [n for n in outs if kinds[n]["kind"] == "original"]
    dup = [n for n in outs if kinds[n]["kind"] == "duplicate"]
    dele = [n for n in outs if kinds[n]["kind"] == "delete"]
    rej = [n for n in dele if outs[n] != "accept"]
    cats = {}
    for n in outs:
        cats[outs[n]] = cats.get(outs[n], 0) + 1
    ifc_rej = [n for n in rej if outs[n][7:] in IFC]
    auth_rej = [n for n in rej if outs[n][7:] in AUTHORITY]
    dup_by_key = {(kinds[n]["program"], kinds[n]["line_index"]): outs[n] for n in dup}
    discordant = sum(1 for n in rej
                     if dup_by_key.get((kinds[n]["program"], kinds[n]["line_index"])) == "accept")
    per_prog = {}
    for n in dele:
        k, m = per_prog.get(kinds[n]["program"], (0, 0))
        per_prog[kinds[n]["program"]] = (k + (outs[n] != "accept"), m + 1)
    rate = len(rej) / len(dele) if dele else float("nan")
    boot, var_boot = cluster_bootstrap(per_prog) if dele else ([None, None], None)
    deff = var_boot / (rate * (1 - rate) / len(dele)) if dele and 0 < rate < 1 else None
    tmo = sum(1 for n in outs if outs[n] in ("timeout", "crash"))
    orig_ok = sum(1 for n in orig if outs[n] == "accept")
    dup_ok = sum(1 for n in dup if outs[n] == "accept")
    auth_share = len(auth_rej) / len(rej) if rej else 0
    if orig_ok < len(orig) or dup_ok < len(dup) or auth_share < 0.9:
        verdict = "method failure"
    elif boot[0] >= 0.5 and discordant >= 10:
        verdict = "supported"
    elif boot[1] < 0.2:
        verdict = "refuted"
    else:
        verdict = "inconclusive"
    recomputed = {
        "primary_endpoint": round(rate, 4), "delete_rejected": len(rej), "delete_mutants": len(dele),
        "originals_accepted": orig_ok, "originals": len(orig),
        "duplicate_controls_accepted": dup_ok, "duplicate_controls": len(dup),
        "discordant_pairs": discordant, "wilson95": wilson(len(rej), len(dele)) if dele else None,
        "cluster_bootstrap95_independent_rng": boot, "design_effect_independent": round(deff, 3) if deff else None,
        "rejected_with_ifc_category": len(ifc_rej), "rejected_with_authority_category": len(auth_rej),
        "authority_share_of_rejections": round(auth_share, 4), "timeouts_or_crashes": tmo,
        "outcome_counts": dict(sorted(cats.items())), "verdict": verdict}

    a = analysis
    exact = [("delete_rejected", "delete_rejected"), ("delete_mutants", "delete_mutants"),
             ("originals_accepted", "originals_accepted"), ("duplicate_controls", "duplicate_controls"),
             ("duplicate_controls_accepted", "duplicate_controls_accepted"),
             ("discordant_pairs", "discordant_pairs"), ("rejected_with_ifc_category", "rejected_with_ifc_category"),
             ("rejected_with_authority_category", "rejected_with_authority_category"),
             ("timeouts_or_crashes", "timeouts_or_crashes"), ("primary_endpoint", "rejection_rate"),
             ("authority_share_of_rejections", "authority_share_of_rejections"), ("wilson95", "wilson95")]
    for mine, theirs in exact:
        check(f"analysis.{theirs} equals recomputed", recomputed[mine] == a.get(theirs),
              f"recomputed {recomputed[mine]}, reported {a.get(theirs)}")
    check("analysis.programs equals cohort size", a.get("programs") == len(per) == len(cohort))
    rep_counts = {k.replace("reject-ifc:", "reject:").replace("reject-other:", "reject:"): v
                  for k, v in a.get("outcome_counts", {}).items()}
    check("analysis.outcome_counts equals receipt counts", rep_counts == recomputed["outcome_counts"])
    rb = a.get("cluster_bootstrap95") or [None, None]
    ok_boot = None not in boot and None not in rb and all(abs(x - y) <= 0.02 for x, y in zip(boot, rb))
    check("cluster bootstrap within 0.02 of reported (independent RNG; Monte Carlo tolerance)",
          ok_boot, f"independent {boot}, reported {rb}")
    check("verdict class equals reported", str(a.get("verdict", "")).startswith(verdict),
          f"recomputed {verdict}")
    return checks, recomputed


def load(run):
    with open(os.path.join(run, "progress.jsonl")) as f:
        records = [json.loads(x) for x in f if x.strip()]
    receipts = {}
    for fn in os.listdir(os.path.join(run, "receipts")):
        with gzip.open(os.path.join(run, "receipts", fn)) as f:
            receipts[fn[:-len(".json.gz")]] = json.load(f)
    mutants = {}
    for fn in os.listdir(os.path.join(run, "mutants")):
        with open(os.path.join(run, "mutants", fn), "rb") as f:
            mutants[fn] = f.read()
    with open(os.path.join(run, "cohort.json")) as f:
        cohort = json.load(f)
    with open(os.path.join(run, "analysis.json")) as f:
        analysis = json.load(f)
    return records, receipts, mutants, cohort, analysis


def corruptions(data):
    records, receipts, mutants, cohort, analysis = data
    out = []

    def case(name, fn):
        d = copy.deepcopy((records, receipts, mutants, cohort, analysis))
        fn(*d)
        checks, _ = run_checks(*d)
        failed = [c["name"] for c in checks if not c["ok"]]
        out.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})

    def reorder(r, *_):
        r[1], r[2] = r[2], r[1]

    def score_change(r, rc, *_):
        i = next(j for j, x in enumerate(r) if x["kind"] == "delete" and x["outcome"] != "accept")
        r[i]["outcome"] = "accept"
        r[i]["returncode"] = 0

    def receipt_score_change(r, rc, *_):
        name = next(n for n in sorted(rc) if "-delete-" in n and rc[n]["returncode"] == 1)
        rc[name]["returncode"] = 0
        rc[name]["stderr"] = ""

    def membership_drop(r, rc, m, *_):
        x = r.pop()
        name = f"{x['n']:04d}-{x['kind']}-{os.path.basename(x['program'])}"
        rc.pop(name)
        m.pop(name)

    def membership_swap(r, rc, m, c, a):
        c[0] = "compiler/tests/should-pass/polymorphism/Average.via"

    def label_flip(r, *_):
        i = next(j for j, x in enumerate(r) if x["kind"] == "delete")
        r[i]["kind"] = "duplicate"
        r[i + 1]["kind"] = "delete"

    def category_flip(r, rc, *_):
        name = next(n for n in sorted(rc) if "NO APPLICABLE PROTOCOL" in rc[n]["stderr"])
        rc[name]["stderr"] = rc[name]["stderr"].replace("NO APPLICABLE PROTOCOL", "INVALID PROTOCOL ANNOTATION")

    def hash_change(r, rc, m, *_):
        name = sorted(m)[5]
        m[name] = m[name] + b"\n"

    for n, fn in [("reorder two records", reorder), ("score change in progress.jsonl", score_change),
                  ("score change in a receipt", receipt_score_change),
                  ("membership change: drop last compile", membership_drop),
                  ("membership change: dev program in cohort", membership_swap),
                  ("label flip delete/duplicate", label_flip),
                  ("category flip in receipt stderr", category_flip),
                  ("mutant file bytes changed (hash)", hash_change)]:
        case(n, fn)
    return out


def main():
    run = os.path.join(PKG, sys.argv[1] if len(sys.argv) > 1 else "results/eval-run")
    out = os.path.join(PKG, sys.argv[2] if len(sys.argv) > 2 else "results/eval-validation.json")
    if os.path.exists(out):
        sys.exit(f"{out} exists; validation records are never overwritten")
    data = load(run)
    checks, recomputed = run_checks(*data)
    corr = corruptions(data)
    inputs = {}
    for rel in ["progress.jsonl", "cohort.json", "analysis.json"]:
        inputs[os.path.relpath(os.path.join(run, rel), PKG)] = sha_file(os.path.join(run, rel))
    inputs[os.path.relpath(os.path.join(run, "receipts"), PKG) + "/ (concatenated sha256)"] = sha_bytes(
        "".join(sha_file(os.path.join(run, "receipts", f)) for f in sorted(os.listdir(os.path.join(run, "receipts")))).encode())
    inputs["PROTOCOL.md"] = sha_file(os.path.join(PKG, "PROTOCOL.md"))
    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in corr)
    rec = {"validator": "validate/validate_eval.py", "inputs": inputs, "passed": passed,
           "checks": checks, "corruption_tests": corr, "recomputed": recomputed}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False)
    print(json.dumps({"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_missed": [c["name"] for c in corr if not c["rejected"]],
                      "recomputed": recomputed}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
