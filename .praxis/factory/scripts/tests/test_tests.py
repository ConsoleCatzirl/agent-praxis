"""Tests for tests.py with fake test files. Run: python3 -I test_tests.py"""
import subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class T(unittest.TestCase):
    def run_t(self, files):
        with tempfile.TemporaryDirectory() as d:
            for rel, body in files.items():
                (Path(d) / rel).parent.mkdir(parents=True, exist_ok=True); (Path(d) / rel).write_text(body)
            r = subprocess.run([sys.executable, "-I", str(HERE / "tests.py"), "--scripts", d, "--jobs", "2"], capture_output=True, text=True)
            return r.returncode, r.stdout

    def test_all_pass(self):
        code, out = self.run_t({"a/test_a.py": "print('ok')\n", "b/test_b.py": "pass\n", "b/b.py": "raise SystemExit(1)\n"})
        self.assertEqual(code, 0, out); self.assertIn("Tests: 2 passed, 0 failed", out); self.assertIn("Findings: 0", out)

    def test_a_failure_is_counted_with_its_output(self):
        code, out = self.run_t({"a/test_a.py": "print('fine')\n", "b/test_b.py": "print('context line')\nassert 1 == 2, 'broken'\n"})
        self.assertEqual(code, 1); self.assertIn("FAIL b/test_b.py", out); self.assertIn("broken", out); self.assertIn("Findings: 1", out)

    def test_none(self):
        code, out = self.run_t({"a/a.py": "pass\n"})
        self.assertEqual(code, 0); self.assertIn("Tests: 0 passed, 0 failed", out)


if __name__ == "__main__":
    unittest.main()
