"""Tests for checks.py with fake check scripts in a temporary directory. Run: python3 -I test_checks.py"""
import subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import importlib.util
spec = importlib.util.spec_from_file_location("checks", HERE / "checks.py"); checks = importlib.util.module_from_spec(spec); spec.loader.exec_module(checks)


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = Path(self.t.name); self.base = self.d / "baseline.csv"
        for n in checks.CHECKS:
            self.fake(n, "Findings: 0" if n != "links" else "link problems 0")

    def tearDown(self):
        self.t.cleanup()

    def fake(self, name, last, code=0):
        (self.d / name).mkdir(exist_ok=True)
        (self.d / name / f"{name}.py").write_text(f"import sys\nprint('{name}: some finding')\nprint('{last}')\nsys.exit({code})\n")

    def run_checks(self, *a):
        return subprocess.run([sys.executable, "-I", str(HERE / "checks.py"), "--scripts", str(self.d), "--baseline", str(self.base), *a],
                              capture_output=True, text=True)

    def test_all_clean(self):
        r = self.run_checks(); self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(len(r.stdout.splitlines()), len(checks.CHECKS)); self.assertIn("links 0", r.stdout)

    def test_above_baseline_prints_the_checks_output(self):
        self.fake("refcheck", "Findings: 3", 1); self.base.write_text("check,count\nrefcheck,2\n")
        r = self.run_checks(); self.assertEqual(r.returncode, 1)
        self.assertIn("refcheck 3 (baseline 2) ABOVE BASELINE", r.stdout); self.assertIn("--- refcheck\nrefcheck: some finding", r.stdout)

    def test_at_baseline_passes(self):
        self.fake("refcheck", "Findings: 2", 1); self.base.write_text("check,count\nrefcheck,2\n")
        r = self.run_checks(); self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("refcheck 2 (baseline 2)", r.stdout)

    def test_a_check_that_prints_no_count_is_an_error(self):
        (self.d / "hygiene" / "hygiene.py").write_text("raise SystemExit('boom')\n")
        r = self.run_checks(); self.assertEqual(r.returncode, 1); self.assertIn("hygiene - ERROR", r.stdout); self.assertIn("boom", r.stdout)

    def test_only_and_unknown(self):
        r = self.run_checks("--only", "hygiene,links"); self.assertEqual(r.stdout.split(), ["hygiene", "0", "links", "0"])
        self.assertEqual(self.run_checks("--only", "nope").returncode, 2)

    def test_update_baseline(self):
        self.fake("refcheck", "Findings: 5", 1)
        r = self.run_checks("--update-baseline"); self.assertEqual(r.returncode, 1)  # still reported above the old baseline
        self.assertEqual(self.base.read_text(), "check,count\nrefcheck,5\n")
        self.assertEqual(self.run_checks().returncode, 0)


if __name__ == "__main__":
    unittest.main()
