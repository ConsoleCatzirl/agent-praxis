#!/usr/bin/env python3
"""Tests for pre-commit-checks.py on a scratch .praxis: a fake checks.py that passes or fails on a
flag file, and a script with a staged test that passes or fails."""
import contextlib
import importlib.util
import io
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pcc", HERE / "pre-commit-checks.py")
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)

FAKE_CHECKS = '''import sys
from pathlib import Path
CHECKS = ["hygiene", "tests"]
if __name__ == "__main__":
    assert "tests" not in sys.argv[-1] or "--only" not in sys.argv, "the hook must leave out the full test run"
    bad = (Path(__file__).resolve().parents[3] / "BAD").exists()
    print("hygiene 1 ABOVE BASELINE" if bad else "hygiene 0")
    sys.exit(1 if bad else 0)
'''


def run(root, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = P.main(["--root", str(root), *args])
    return code, out.getvalue()


def main():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        g = lambda *a: subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True)
        g("init", "-q")
        # Fails open with no checks.py.
        code, out = run(root); assert code == 0 and "fails open" in out, out
        (root / "factory/scripts/checks").mkdir(parents=True)
        (root / "factory/scripts/checks/checks.py").write_text(FAKE_CHECKS)
        # Clean tree, nothing staged: ok.
        code, out = run(root); assert code == 0 and "hygiene 0" in out and out.rstrip().endswith("ok"), out
        # A check above its baseline: refused.
        (root / "BAD").write_text("x")
        code, out = run(root); assert code == 1 and "ABOVE BASELINE" in out and "FAIL" in out, out
        (root / "BAD").unlink()
        # A staged script whose test fails: refused; when it passes: ok.
        s = root / "factory/scripts/demo"; s.mkdir()
        (s / "demo.py").write_text("print(1)\n")
        (s / "test_demo.py").write_text("import sys; print('broken'); sys.exit(1)\n")
        g("add", "factory/scripts/demo/demo.py")
        code, out = run(root); assert code == 1 and "test FAILED factory/scripts/demo/test_demo.py" in out and "broken" in out, out
        (s / "test_demo.py").write_text("print('fine')\n")
        code, out = run(root); assert code == 0 and "test ok factory/scripts/demo/test_demo.py" in out, out
        # An unstaged script's failing test is not run.
        g("reset", "-q")
        (s / "test_demo.py").write_text("import sys; sys.exit(1)\n")
        code, out = run(root); assert code == 0 and "test_demo" not in out, out
    # The project layout: the git repository is the parent of .praxis, so staged names begin with `.praxis/`.
    with tempfile.TemporaryDirectory() as d:
        ws = Path(d); root = ws / ".praxis"
        subprocess.run(["git", "-C", str(ws), "init", "-q"], check=True, capture_output=True)
        (root / "factory/scripts/checks").mkdir(parents=True)
        (root / "factory/scripts/checks/checks.py").write_text(FAKE_CHECKS)
        s = root / "factory/scripts/demo"; s.mkdir()
        (s / "demo.py").write_text("print(1)\n")
        (s / "test_demo.py").write_text("import sys; print('broken'); sys.exit(1)\n")
        subprocess.run(["git", "-C", str(ws), "add", ".praxis/factory/scripts/demo/demo.py"], check=True, capture_output=True)
        code, out = run(root); assert code == 1 and "test FAILED factory/scripts/demo/test_demo.py" in out and "broken" in out, out
    print("ok: fails open, clean, check above baseline, staged test failing and passing, unstaged test skipped, project layout")


if __name__ == "__main__":
    main()
