"""Single-delegation deletion mutants of Viaduct programs, and the duplicated-line control."""
import hashlib
import os
import re

ASSUME = re.compile(r"^\s*assume\b")

INFORMATION_FLOW_CATEGORIES = (
    "Insecure Data Flow",
    "Insecure Control Flow",
    "Malleable Downgrade",
    "Endorsement Changes Confidentiality",
    "Declassify Changes Integrity",
    "Information Flow Label Mismatch",
)

# Every CompilationError category at commit 34b7a4d, so a rejection can be named exactly.
OTHER_CATEGORIES = (
    "Parse Error", "Name Clash", "Naming Error", "Type Mismatch", "Too Many Arguments",
    "Too Few Arguments", "Extra Argument", "Unknown Method", "Unknown Datatype", "No Main", "No Hosts",
    "Parameter Direction Mismatch", "Out Parameter Initialization Error", "Control Error",
    "Invalid Constructor Call", "Malformed Protocol Annotation", "Invalid Protocol Annotation",
    "No Protocol Annotation", "No Applicable Protocol", "Protocol Selection",
)

# Protocol selection keeps only protocols whose authority acts for the required label under the host trust
# configuration built from the delegations (selection/SelectionConstraintGenerator.kt:78 at 34b7a4d).
AUTHORITY_CATEGORIES = INFORMATION_FLOW_CATEGORIES + ("No Applicable Protocol", "Protocol Selection")

# Smallest evaluation cohort clearing a 0.15 half-width: ceil(1.96^2 * 0.25 / 0.15^2 * 1.631) with the
# development-slice design effect 1.631.
MIN_EVAL_DELETIONS = 70

DEV_SLICE = ("compiler/tests/should-pass/polymorphism",)
EVAL_ROOTS = ("compiler/tests/should-pass", "benchmarks/benchmarks", "benchmarks/examples")


def delegation_lines(text):
    return [i for i, line in enumerate(text.splitlines(keepends=True)) if ASSUME.match(line)]


def delete_line(text, index):
    lines = text.splitlines(keepends=True)
    return "".join(lines[:index] + lines[index + 1:])


def duplicate_line(text, index):
    lines = text.splitlines(keepends=True)
    line = lines[index] if lines[index].endswith("\n") else lines[index] + "\n"
    return "".join(lines[:index] + [line, line] + lines[index + 1:])


def _via_files(repo, root):
    base = os.path.join(repo, root)
    out = []
    for d, _, files in os.walk(base):
        out += [os.path.relpath(os.path.join(d, f), repo) for f in files if f.endswith(".via")]
    return sorted(out)


def cohort(repo, slice_name):
    """Programs with at least one delegation line, deduplicated by content (first sorted path wins)."""
    if slice_name == "dev":
        paths = [p for r in DEV_SLICE for p in _via_files(repo, r)]
    elif slice_name == "eval":
        paths = [p for r in EVAL_ROOTS for p in _via_files(repo, r)
                 if not any(p.startswith(d + "/") for d in DEV_SLICE)]
    else:
        raise ValueError(slice_name)
    dev_hashes = set()
    if slice_name == "eval":
        for p in (q for r in DEV_SLICE for q in _via_files(repo, r)):
            with open(os.path.join(repo, p), encoding="utf-8") as f:
                dev_hashes.add(hashlib.sha256(f.read().encode()).hexdigest())
    seen, chosen = set(dev_hashes), []
    for p in paths:
        with open(os.path.join(repo, p), encoding="utf-8") as f:
            text = f.read()
        digest = hashlib.sha256(text.encode()).hexdigest()
        if digest in seen or not delegation_lines(text):
            continue
        seen.add(digest)
        chosen.append(p)
    return chosen


def evaluation_cohort(repo, min_deletions=MIN_EVAL_DELETIONS):
    """Eval programs in sha256(path) order, taken whole until the deletion count reaches the floor."""
    chosen, total = [], 0
    for p in sorted(cohort(repo, "eval"), key=lambda q: hashlib.sha256(q.encode()).hexdigest()):
        if total >= min_deletions:
            break
        with open(os.path.join(repo, p), encoding="utf-8") as f:
            total += len(delegation_lines(f.read()))
        chosen.append(p)
    return chosen


def mutants(repo, paths):
    """Yield (program, kind, line_index, text); kind is original, delete or duplicate."""
    for p in paths:
        with open(os.path.join(repo, p), encoding="utf-8") as f:
            text = f.read()
        yield p, "original", None, text
        for i in delegation_lines(text):
            yield p, "delete", i, delete_line(text, i)
            yield p, "duplicate", i, duplicate_line(text, i)


def classify(returncode, timed_out, stderr):
    """accept, reject-ifc:<category>, reject-other:<category>, crash, or timeout."""
    if timed_out:
        return "timeout"
    if returncode == 0:
        return "accept"
    if returncode == 1:
        low = stderr.lower()
        for c in INFORMATION_FLOW_CATEGORIES:
            if c.lower() in low:
                return "reject-ifc:" + c
        for c in OTHER_CATEGORIES:
            if c.lower() in low:
                return "reject-other:" + c
        return "reject-other:unrecognized"
    return "crash"
