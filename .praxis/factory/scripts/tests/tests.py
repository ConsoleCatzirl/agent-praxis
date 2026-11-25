"""tests.py: run the tests of every factory script, in parallel, and count the failures.

Usage (run as `python3 -I`): tests.py [--scripts DIR] [--jobs N]
Runs each `DIR/*/test_*.py` (DIR defaults to `.praxis/factory/scripts`) with `python3 -I`, at most N at a time (default: the
number of CPUs). A test fails when it exits non-zero or runs longer than 300 s. Prints, for each failing test, its path and the
last lines of its output, then `Tests: P passed, F failed` and `Findings: F`; exit 1 if any failed. `checks.py` runs it.
Read only; never commits.
"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(test):
    try:
        r = subprocess.run([sys.executable, "-I", str(test)], capture_output=True, text=True, timeout=300, cwd=test.parent)
        return test, r.returncode == 0, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        return test, False, "timed out after 300 s"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--scripts", default=str(HERE.parent)); ap.add_argument("--jobs", type=int, default=os.cpu_count() or 4)
    a = ap.parse_args(); scripts = Path(a.scripts)
    tests = sorted(scripts.glob("*/test_*.py"))  # this script's own test runs it on fake directories, so no recursion
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        results = list(ex.map(run, tests))
    failed = [(t, out) for t, ok, out in results if not ok]
    for t, out in failed:
        tail = "\n".join(out.rstrip().splitlines()[-8:])
        print(f"FAIL {t.relative_to(scripts)}\n{tail}\n")
    print(f"Tests: {len(results) - len(failed)} passed, {len(failed)} failed")
    print(f"Findings: {len(failed)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
