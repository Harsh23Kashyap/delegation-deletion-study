import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyze  # noqa: E402
import delegation_mutants as dm  # noqa: E402

PROG = "host alice\nhost bob\nassume for <- alice trusts bob\n  assume for -> bob trusts alice\nfun main() {}\n/* assume nothing */\n"


def test_delegation_lines_skip_comments():
    assert dm.delegation_lines(PROG) == [2, 3]


def test_delete_and_duplicate():
    assert "alice trusts bob" not in dm.delete_line(PROG, 2)
    assert dm.duplicate_line(PROG, 2).count("assume for <- alice trusts bob\n") == 2
    assert dm.duplicate_line("assume x", 0) == "assume x\nassume x\n"


def test_classify():
    assert dm.classify(0, False, "") == "accept"
    assert dm.classify(1, False, "-- INSECURE DATA FLOW --") == "reject-ifc:Insecure Data Flow"
    assert dm.classify(1, False, "Naming Error") == "reject-other:Naming Error"
    assert dm.classify(2, False, "trace") == "crash"
    assert dm.classify(None, True, "") == "timeout"


def test_cohort_excludes_dev_and_duplicates(tmp_path):
    for rel, text in [("compiler/tests/should-pass/polymorphism/A.via", PROG),
                      ("compiler/tests/should-pass/B.via", PROG),
                      ("compiler/tests/should-pass/C.via", PROG + "\n"),
                      ("benchmarks/benchmarks/D.via", "fun main() {}\n")]:
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    assert dm.cohort(str(tmp_path), "dev") == ["compiler/tests/should-pass/polymorphism/A.via"]
    assert dm.cohort(str(tmp_path), "eval") == ["compiler/tests/should-pass/C.via"]


def test_evaluation_cohort_stops_at_floor(tmp_path):
    for i in range(10):
        p = tmp_path / "benchmarks" / "benchmarks" / f"P{i}.via"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(PROG + f"/* {i} */\n")
    chosen = dm.evaluation_cohort(str(tmp_path), min_deletions=5)
    assert len(chosen) == 3
    assert chosen == dm.evaluation_cohort(str(tmp_path), min_deletions=5)


def test_wilson_and_verdict():
    assert analyze.wilson(0, 10)[0] == 0.0
    rows = [{"program": "p", "kind": "original", "outcome": "accept"}]
    rows += [{"program": f"p{i}", "kind": "delete", "line_index": 0, "outcome": "reject-ifc:Insecure Data Flow"}
             for i in range(40)]
    rows += [{"program": f"p{i}", "kind": "duplicate", "line_index": 0, "outcome": "accept"} for i in range(40)]
    s = analyze.summarize(rows)
    assert s["rejection_rate"] == 1.0 and s["discordant_pairs"] == 40
    assert analyze.verdict(s).startswith("supported")
    assert analyze.verdict(analyze.summarize(rows[:6] + rows[41:46])) == "inconclusive"
    rows[-1]["outcome"] = "reject-other:Parse Error"
    assert analyze.verdict(analyze.summarize(rows)).startswith("method failure")
    rows[-1]["outcome"] = "accept"
    for r in rows[1:30]:
        r["outcome"] = "reject-other:Naming Error"
    assert "authority" in analyze.verdict(analyze.summarize(rows))
    for r in rows[1:30]:
        r["outcome"] = "reject-other:No Applicable Protocol"
    assert analyze.verdict(analyze.summarize(rows)).startswith("supported")


def _runner(pkg):
    env = dict(os.environ, STUDY_PKG_OVERRIDE=str(pkg))
    return subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_mutants.py"), "--slice", "eval"],
                          capture_output=True, text=True, env=env)


def test_runner_refuses_without_seal(tmp_path):
    r = _runner(tmp_path)
    assert r.returncode != 0 and "no seal" in r.stderr


def test_runner_refuses_broken_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text('{"files": {"PROTOCOL.md": "0"}}')
    r = _runner(tmp_path)
    assert r.returncode != 0 and "seal broken" in r.stderr


def test_runner_refuses_overwrite(tmp_path):
    (tmp_path / "results" / "eval-run").mkdir(parents=True)
    (tmp_path / "results" / "freeze.json").write_text('{"files": {}}')
    r = _runner(tmp_path)
    assert r.returncode != 0 and "never overwritten" in r.stderr
