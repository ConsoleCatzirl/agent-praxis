"""Tests for codecheck.py on scratch trees. Run: python3 -B -I test_codecheck.py"""
import hashlib
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "codecheck.py"
KINDS = ("syntax", "unused-import", "unused-name", "bare-except", "mutable-default", "long-function", "no-test",
         "readme-option", "duplicate-block")


def tree(files):
    """A scratch root with the given files, as `{relative path: text}`; returns the TemporaryDirectory."""
    t = tempfile.TemporaryDirectory()
    for rel, text in files.items():
        f = Path(t.name) / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    return t


def run(root, *args):
    r = subprocess.run([sys.executable, "-B", "-I", str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True)
    found = [m.groups() for m in (re.match(r"(\S+?):(\d+): ([a-z-]+): (.*)", ln) for ln in r.stdout.splitlines()) if m]
    counts = {}
    for ln in r.stdout.splitlines():
        if ln.startswith("Counts: "):
            counts = {k: int(v) for k, v in re.findall(r"([a-z-]+) (\d+)", ln[len("Counts: "):])}
    return r, found, counts


def kinds(found):
    return sorted(k for _, _, k, _ in found)


def snapshot(root):
    return {p.relative_to(root).as_posix(): hashlib.sha1(p.read_bytes()).hexdigest() for p in sorted(Path(root).rglob("*")) if p.is_file()}


CLEAN = "import sys\n\n\ndef main():\n    return sys.argv\n"


class T(unittest.TestCase):
    def test_a_clean_tree_has_no_finding_and_every_kind_is_counted(self):
        t = tree({"factory/scripts/ok/ok.py": CLEAN, "factory/scripts/ok/test_ok.py": CLEAN})
        r, found, counts = run(t.name)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(found, [])
        self.assertEqual(sorted(counts), sorted(KINDS))
        self.assertTrue(all(v == 0 for v in counts.values()))
        self.assertIn("Files: 2", r.stdout)
        self.assertIn("Findings: 0", r.stdout)

    def test_a_file_that_does_not_compile_is_reported_with_its_line(self):
        t = tree({"factory/scripts/s/s.py": "x = 1\ndef f(:\n    pass\n", "factory/scripts/s/test_s.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["syntax"])
        self.assertEqual(found[0][0], "factory/scripts/s/s.py")
        self.assertEqual(found[0][1], "2")
        self.assertEqual(counts["syntax"], 1)

    def test_an_unused_import_is_reported_and_a_used_or_future_one_is_not(self):
        src = "from __future__ import annotations\nimport os\nimport sys\nimport re as regex\nfrom pathlib import Path\n\nprint(sys.argv, Path('.'))\n"
        t = tree({"factory/scripts/s/s.py": src, "factory/scripts/s/test_s.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["unused-import", "unused-import"])
        self.assertEqual(sorted(f[1] for f in found), ["2", "4"])  # os, and regex (an alias is checked by its alias)
        self.assertTrue(all("os" in m or "regex" in m for *_, m in found))

    def test_a_module_used_only_through_an_attribute_counts_as_used(self):
        t = tree({"factory/scripts/s/s.py": "import os\n\nprint(os.path.sep)\n", "factory/scripts/s/test_s.py": ""})
        r, found, _ = run(t.name)
        self.assertEqual((r.returncode, found), (0, []))
        self.assertIn("Files: 2", r.stdout)

    def test_a_name_assigned_and_never_read_in_a_function_is_reported(self):
        src = ("def f():\n    a = 1\n    b = 2\n    _c = 3\n    d, e = 4, 5\n    return b\n\n\n"
               "def g():\n    x = 1\n\n    def inner():\n        return x\n    return inner\n")
        t = tree({"factory/scripts/s/s.py": src, "factory/scripts/s/test_s.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["unused-name"])
        self.assertEqual(found[0][1], "2")  # only `a`: b is read, _c starts with an underscore, d and e are an unpacking, x is read by inner

    def test_a_bare_except_is_reported_and_a_typed_one_is_not(self):
        src = "try:\n    pass\nexcept:\n    pass\ntry:\n    pass\nexcept ValueError:\n    pass\n"
        t = tree({"factory/scripts/s/s.py": src, "factory/scripts/s/test_s.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["bare-except"])
        self.assertEqual(found[0][1], "3")

    def test_a_mutable_default_argument_is_reported_and_none_is_not(self):
        src = "def f(x=[]):\n    return x\n\n\ndef g(x={}):\n    return x\n\n\ndef h(x=set()):\n    return x\n\n\ndef ok(x=None, y=()):\n    return x, y\n"
        t = tree({"factory/scripts/s/s.py": src, "factory/scripts/s/test_s.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["mutable-default"] * 3)
        self.assertEqual(sorted(f[1] for f in found), ["1", "5", "9"])

    def test_a_long_function_is_reported_by_the_bound_and_the_default_is_60(self):
        body = "def f():\n" + "".join(f"    x{i} = {i}\n" for i in range(4)) + "    return x0 + x1 + x2 + x3\n"
        t = tree({"factory/scripts/s/s.py": body, "factory/scripts/s/test_s.py": ""})
        r0, found0, _ = run(t.name)
        self.assertEqual((r0.returncode, found0), (0, []))
        self.assertIn("Files: 2", r0.stdout)
        r, found, counts = run(t.name, "--max-function-lines", "3")
        self.assertEqual(kinds(found), ["long-function"])
        self.assertEqual(found[0][1], "1")

    def test_a_script_directory_with_python_and_no_test_is_reported(self):
        t = tree({"factory/scripts/nt/nt.py": CLEAN, "factory/scripts/doc/README.md": "# only a README\n",
                  "factory/scripts/ok/ok.py": CLEAN, "factory/scripts/ok/test_ok.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["no-test"])
        self.assertEqual(found[0][0], "factory/scripts/nt")

    def test_a_readme_option_the_code_does_not_define_is_reported(self):
        readme = "# Script: ro\n\n## Interface\n\n`ro.py [--present] [--missing]`\n"
        code = "import argparse\n\np = argparse.ArgumentParser()\np.add_argument('--present')\n"
        t = tree({"factory/scripts/ro/README.md": readme, "factory/scripts/ro/ro.py": code, "factory/scripts/ro/test_ro.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["readme-option"])
        self.assertEqual(found[0][0], "factory/scripts/ro/README.md")
        self.assertEqual(found[0][1], "5")
        self.assertIn("--missing", found[0][3])

    # `readme-option` reports an option only when the README gives it as the directory's own: after the directory's script name in a
    # backticked span, or as a backticked option that opens a list item. An option of git or of another script is not its business.
    OWN = {"factory/scripts/ro/ro.py": "import argparse\n\np = argparse.ArgumentParser()\np.add_argument('--present')\n", "factory/scripts/ro/test_ro.py": ""}

    def readme_findings(self, readme, extra=None):
        t = tree({**self.OWN, "factory/scripts/ro/README.md": readme, **(extra or {})})
        r, found, counts = run(t.name)
        self.assertEqual(r.returncode, 0)
        return [x for x in found if x[2] == "readme-option"]

    def test_an_option_of_git_or_of_another_script_is_not_reported(self):
        readme = "# Script: ro\n\n`ro.py [--present]`. Tested apart from `git log --grep`; `other.py --elsewhere` has its own; see `git push --no-verify`.\n"
        self.assertEqual(self.readme_findings(readme), [])

    def test_an_option_that_begins_a_list_item_is_the_directorys_own(self):
        readme = "# Script: ro\n\n`ro.py [--present]`\n- `--ghost TEXT`: the code has no such option.\n- `--present`: it has this one.\n"
        found = self.readme_findings(readme)
        self.assertEqual([(x[1], "--ghost" in x[3]) for x in found], [("4", True)])

    def test_an_option_named_in_prose_inside_a_span_is_not_reported(self):
        readme = "# Script: ro\n\n`ro.py [--present]`. The kind reports an option `--name` that the README names, when it is meant.\n"
        self.assertEqual(self.readme_findings(readme), [])

    def test_a_script_name_inside_a_longer_script_name_does_not_count(self):
        readme = "# Script: ro\n\n`ro.py [--present]`. `praxis-flow-clear-ro.py --dry-run` is another script's.\n"
        extra = {"factory/scripts/ro/README.md": readme}
        t = tree({**self.OWN, "factory/scripts/other/ro.py": "x = 1\n", **extra})  # a directory whose script is `ro.py`
        r, found, counts = run(t.name)
        self.assertEqual([x for x in found if x[2] == "readme-option"], [])

    def test_a_block_written_out_in_two_files_is_reported_once_by_the_bound(self):
        block = "".join(f"    results.append(compute(argument_{i}, option_{i}))\n" for i in range(6))
        a = "def a(compute, results):\n" + block + "    return results\n"
        b = "def b(compute, results):\n    results.clear()\n" + block + "    return len(results)\n"
        t = tree({"factory/scripts/p/p.py": a, "factory/scripts/p/test_p.py": "", "factory/scripts/q/q.py": b, "factory/scripts/q/test_q.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["duplicate-block"])
        self.assertIn("factory/scripts/p/p.py", found[0][0] + found[0][3])
        self.assertIn("factory/scripts/q/q.py", found[0][0] + found[0][3])
        r2, found2, _ = run(t.name, "--min-duplicate-lines", "7")
        self.assertEqual(found2, [])

    def test_a_longer_block_is_one_finding_of_its_full_length(self):
        block = "".join(f"    results.append(compute(argument_{i}, option_{i}))\n" for i in range(9))
        a = "def a(compute, results):\n" + block + "    return results\n"
        b = "def b(compute, results):\n    results.clear()\n" + block + "    return len(results)\n"
        t = tree({"factory/scripts/p/p.py": a, "factory/scripts/p/test_p.py": "", "factory/scripts/q/q.py": b, "factory/scripts/q/test_q.py": ""})
        r, found, counts = run(t.name)
        self.assertEqual(kinds(found), ["duplicate-block"])
        self.assertIn("9 lines also in factory/scripts/q/q.py:3", found[0][3])
        self.assertEqual(found[0][1], "2")

    def test_a_function_exactly_at_the_bound_is_not_reported(self):
        body = "def f():\n" + "".join(f"    x{i} = {i}\n" for i in range(4)) + "    return x0 + x1 + x2 + x3\n"
        t = tree({"factory/scripts/s/s.py": body, "factory/scripts/s/test_s.py": ""})
        r, found, counts = run(t.name, "--max-function-lines", "6")
        self.assertEqual((r.returncode, found), (0, []))
        self.assertIn("Files: 2", r.stdout)

    def test_given_paths_limit_the_files_read(self):
        t = tree({"factory/scripts/s/s.py": "def f(:\n", "factory/scripts/s/test_s.py": "", "factory/scripts/u/u.py": "import os\n", "factory/scripts/u/test_u.py": ""})
        r, found, counts = run(t.name, str(Path(t.name) / "factory/scripts/u/u.py"))
        self.assertEqual(kinds(found), ["unused-import"])
        self.assertIn("Files: 1", r.stdout)

    def test_bytecode_directories_are_not_read(self):
        t = tree({"factory/scripts/s/s.py": CLEAN, "factory/scripts/s/test_s.py": "", "factory/scripts/s/__pycache__/junk.py": "def f(:\n"})
        r, found, _ = run(t.name)
        self.assertEqual((r.returncode, found), (0, []))
        self.assertIn("Files: 2", r.stdout)  # the two files outside __pycache__

    def test_it_writes_nothing_and_exits_0_with_findings(self):
        t = tree({"factory/scripts/s/s.py": "import os\ntry:\n    pass\nexcept:\n    pass\n"})
        before = snapshot(t.name)
        r, found, counts = run(t.name)
        self.assertEqual(r.returncode, 0)
        self.assertTrue(found)
        self.assertEqual(snapshot(t.name), before)


if __name__ == "__main__":
    unittest.main()
