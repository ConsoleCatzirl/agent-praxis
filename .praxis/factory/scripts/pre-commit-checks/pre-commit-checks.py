#!/usr/bin/env python3
"""pre-commit-checks.py [--root ROOT] [--all-tests]

The checks to pass before a commit to the `.praxis` repository: every check of `checks.py` but
the full test run (about 1 s instead of 17 s), then the tests of each factory script that has a
staged file (`factory/scripts/<name>/test_*.py`), or every script's tests with --all-tests.
Exit 0 to commit; 1 when a check is above its baseline or a test fails, with the reason printed.

Supervised: run by its path from the Flow's commit steps, not installed as a git hook, until it is
Stable. It reads the working tree, so stage what you check. It fails open:
if it cannot run the checks at all (a missing `checks.py`), it says so and exits 0.
"""
import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--all-tests", action="store_true")
    a = ap.parse_args(argv); root = Path(a.root)
    checks = root / "factory/scripts/checks/checks.py"
    if not checks.exists():
        print(f"pre-commit-checks: {checks} not found; not checked (fails open)")
        return 0
    spec = importlib.util.spec_from_file_location("checks", checks)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    names = [n for n in mod.CHECKS if n != "tests"] if not a.all_tests else list(mod.CHECKS)
    r = subprocess.run([sys.executable, "-I", str(checks), "--only", ",".join(names)], capture_output=True, text=True)
    failed = r.returncode != 0
    print(r.stdout.rstrip())
    if not a.all_tests:
        staged = subprocess.run(["git", "-C", str(root), "diff", "--cached", "--name-only", "--relative"],
                                capture_output=True, text=True).stdout.split()
        dirs = sorted({Path(*Path(p).parts[:3]) for p in staged if p.startswith("factory/scripts/") and len(Path(p).parts) > 3})
        for d in dirs:
            for t in sorted((root / d).glob("test_*.py")):
                tr = subprocess.run([sys.executable, "-I", str(t)], capture_output=True, text=True, timeout=300)
                rel = t.relative_to(root)
                if tr.returncode:
                    failed = True
                    tail = "\n".join((tr.stdout + tr.stderr).rstrip().splitlines()[-8:])
                    print(f"test FAILED {rel}\n{tail}")
                else:
                    print(f"test ok {rel}")
    print("pre-commit-checks: " + ("FAIL: do not commit" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
