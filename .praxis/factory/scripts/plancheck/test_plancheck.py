"""Tests for plancheck.py on a scratch .praxis: a missing path is reported, a template or Claude branch name, with or without a remote `origin/`, is not.
Run: python3 -I test_plancheck.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

PLAN = """# Plan: Scratch

Plan Status: Proposed

Plan Procedure:
1. Pattern: X — Skill: y (work on `feature/one`, `origin/feature/one` and `feature/two`; read `nosuch/dir.md`, `spec/compose` and `state/plans/scratch.md`)

Notes:
none
"""


def main():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / ".praxis"
        (root / "state/plans").mkdir(parents=True)
        (root / "state/plans/scratch.md").write_text(PLAN)
        out = subprocess.run([sys.executable, "-I", str(HERE / "plancheck.py"), "--root", str(root)],
                             capture_output=True, text=True).stdout
        assert "path does not resolve: nosuch/dir.md" in out, out
        assert "path does not resolve: spec/compose" in out, out  # only the template and claude prefixes are branch names
        for name in ("feature/one", "origin/feature/one", "feature/two", "state/plans/scratch.md"):
            assert f"resolve: {name}\n" not in out, (name, out)
        assert "Findings: 2" in out, out
    print("ok")


if __name__ == "__main__":
    main()
