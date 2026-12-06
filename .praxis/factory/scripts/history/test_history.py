"""Tests for history.py on scratch repositories. Run: python3 -I test_history.py"""
import importlib.util, subprocess, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("history", HERE / "history.py"); H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True, check=True).stdout.strip()


def put(repo, path, text):
    f = Path(repo) / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = Path(self.t.name)

    def tearDown(self):
        self.t.cleanup()

    def test_praxis_is_the_repository(self):
        repo = self.d / ".praxis"; repo.mkdir(); git(repo, "init", "-q")
        put(repo, "state/plans.md", "one\n"); put(repo, "domains/a.md", "a\n"); git(repo, "add", "-A"); git(repo, "commit", "-qm", "c1")
        put(repo, "state/plans.md", "two\n"); git(repo, "commit", "-qam", "c2")
        h = H.History(repo)
        self.assertEqual(h.prefix, ""); self.assertEqual(h.at("HEAD"), ""); self.assertEqual(h.at("HEAD~1"), "")
        self.assertEqual(h.show("HEAD~1", "state/plans.md"), "one\n"); self.assertEqual(h.show("HEAD", "state/plans.md"), "two\n")
        self.assertEqual(sorted(h.ls("HEAD", "state/", "domains/")), ["domains/a.md", "state/plans.md"])
        self.assertEqual(h.pathspecs("state"), ["state"]); self.assertEqual(h.show("HEAD", "no/such.md"), "")

    def test_praxis_is_a_directory_of_the_project(self):
        repo = self.d; git(repo, "init", "-q"); (repo / ".praxis").mkdir()
        put(repo, ".praxis/state/plans.md", "one\n"); put(repo, "CLAUDE.md", "c\n"); git(repo, "add", "-A"); git(repo, "commit", "-qm", "c1")
        put(repo, ".praxis/state/plans.md", "two\n"); git(repo, "commit", "-qam", "c2")
        h = H.History(repo / ".praxis")
        self.assertEqual(h.prefix, ".praxis/"); self.assertEqual(h.at("HEAD~1"), ".praxis/"); self.assertEqual(h.top, repo.resolve())
        self.assertEqual(h.show("HEAD~1", "state/plans.md"), "one\n"); self.assertEqual(h.ls("HEAD", "state/"), ["state/plans.md"])
        self.assertEqual(h.pathspecs("state"), [".praxis/state", "state"])

    def test_the_files_moved_under_praxis_in_one_commit(self):
        repo = self.d; git(repo, "init", "-q")
        put(repo, "state/plans.md", "old\n"); put(repo, "domains/a.md", "a\n"); git(repo, "add", "-A"); git(repo, "commit", "-qm", "before")
        (repo / ".praxis").mkdir(); git(repo, "mv", "state", ".praxis/state"); git(repo, "mv", "domains", ".praxis/domains"); git(repo, "commit", "-qm", "Meta refactor")
        put(repo, ".praxis/state/plans.md", "new\n"); git(repo, "commit", "-qam", "after")
        h = H.History(repo / ".praxis")
        self.assertEqual(h.at("HEAD~2"), ""); self.assertEqual(h.at("HEAD~1"), ".praxis/"); self.assertEqual(h.at("HEAD"), ".praxis/")
        self.assertEqual(h.show("HEAD~2", "state/plans.md"), "old\n"); self.assertEqual(h.show("HEAD~1", "state/plans.md"), "old\n")
        self.assertEqual(h.show("HEAD", "state/plans.md"), "new\n")
        self.assertEqual(sorted(h.ls("HEAD~2", "state/", "domains/")), ["domains/a.md", "state/plans.md"])
        self.assertEqual(sorted(h.ls("HEAD", "state/", "domains/")), ["domains/a.md", "state/plans.md"])  # the same relative paths in both
        log = h.git("log", "--format=%s", "--", *h.pathspecs("state/plans.md")).split("\n")
        self.assertEqual([s for s in log if s], ["after", "Meta refactor", "before"])  # one log over both layouts

    def test_another_file_under_praxis_does_not_make_the_layout(self):
        repo = self.d; git(repo, "init", "-q"); put(repo, "state/plans.md", "old\n"); put(repo, ".praxis/templates/t.md", "t\n")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "c1")
        h = H.History(repo / ".praxis")
        self.assertEqual(h.at("HEAD"), ""); self.assertEqual(h.show("HEAD", "state/plans.md"), "old\n")  # templates alone are not the layout

    def test_a_missing_commit_and_a_repository_with_no_commits(self):
        repo = self.d; git(repo, "init", "-q"); (repo / ".praxis").mkdir(); put(repo, ".praxis/x.md", "x\n")
        h = H.History(repo / ".praxis")
        self.assertEqual(h.at("deadbeef"), ".praxis/"); self.assertEqual(h.show("HEAD", "x.md"), ""); self.assertEqual(h.ls("HEAD", "x.md"), [])

    # A shallow clone lacks the history these scripts count from: they refuse it, and say why, instead of counting what is left.
    def shallow_clone(self):
        """A scratch workspace (`.praxis` a directory of it) with three commits, the last a `Clear state`, and a depth-1 clone of it."""
        src = self.d / "src"; src.mkdir(); git(src, "init", "-q")
        put(src, ".praxis/state/plans.md", "one\n"); git(src, "add", "-A"); git(src, "commit", "-qm", "c1")
        put(src, ".praxis/state/plans.md", "two\n"); git(src, "commit", "-qam", "c2")
        put(src, ".praxis/state/plans.md", "three\n"); git(src, "commit", "-qam", "Clear state")
        dst = self.d / "dst"
        subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{src}", str(dst)], check=True, capture_output=True)
        return src, dst

    def test_a_shallow_repository_is_refused(self):
        src, dst = self.shallow_clone()
        h = H.History(src / ".praxis")  # the full repository is read as before
        self.assertEqual(h.show("HEAD~1", "state/plans.md"), "two\n"); self.assertEqual(h.show("HEAD", "no/such.md"), "")
        with self.assertRaises(SystemExit) as e:
            H.History(dst / ".praxis")
        self.assertIn("shallow", str(e.exception))

    def script(self, name, root, *args):
        return subprocess.run(["python3", "-B", "-I", str(HERE.parent / name / f"{name}.py"), "--root", str(root / ".praxis"), *args], capture_output=True, text=True)

    def test_the_scripts_that_count_from_history_refuse_a_shallow_clone_before_reading_anything(self):
        src, dst = self.shallow_clone()
        for name, args in (("plan-counts", ("--current",)), ("plan-counts", ("--current", "--write")), ("flow-signals", ("--current",))):
            r = self.script(name, dst, *args)
            self.assertEqual(r.returncode, 1, (name, args, r.stdout, r.stderr))
            self.assertIn("shallow", r.stderr, (name, args)); self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(git(dst, "status", "--porcelain"), "")  # --write wrote nothing

    def test_complexitycheck_treats_a_refused_history_as_no_start_of_run(self):
        src, dst = self.shallow_clone()
        spec = importlib.util.spec_from_file_location("cc", HERE.parent / "complexitycheck" / "complexitycheck.py")
        cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
        self.assertIsNone(cc.skills_at_start(dst / ".praxis"))  # the gate goes on, as it does when there is no `Clear state` commit


if __name__ == "__main__":
    unittest.main()


if __name__ == "__main__":
    unittest.main()
