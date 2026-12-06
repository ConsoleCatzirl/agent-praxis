"""Tests for praxis-flow-clear-state.py on temporary git repositories with copies of the real lifecycles and templates.
Run: python3 -I test_praxis-flow-clear-state.py"""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRAXIS = HERE.parents[2]
SCRIPT = HERE / "praxis-flow-clear-state.py"
STATE = PRAXIS / "factory/scripts/state/state.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
KINDS = {"tasks": "Task", "plans": "Plan", "predictions": "Prediction", "outcomes": "Outcome", "analyses": "Analysis", "learnings": "Learning"}


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.root = Path(self.t.name)
        for sub in ("lifecycles", "templates"):
            shutil.copytree(PRAXIS / sub, self.root / sub)
        for d, k in KINDS.items():
            (self.root / "state" / d).mkdir(parents=True); (self.root / "state" / d / "README.md").write_text(f"# {d}\n")
            (self.root / "state" / f"{d}.md").write_text(f"# {d}\n\n* [{k}](./{d}/{k.lower()}-name.md)\n")
        self.git("init", "-q"); self.commit("base")

    def tearDown(self):
        self.t.cleanup()

    def git(self, *a):
        return subprocess.run(["git", "-C", str(self.root), *a], capture_output=True, text=True, env=ENV, check=True).stdout

    def commit(self, msg):
        self.git("add", "-A"); self.git("commit", "-qm", msg)

    def run_script(self, *a, stdin=None):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(self.root), *a], capture_output=True, text=True,
                              env=ENV, input=stdin)

    def st(self, *a):
        r = subprocess.run([sys.executable, "-I", str(STATE), "--root", str(self.root), *a], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, (a, r.stderr))

    def full_run(self):
        self.st("new", "task", "T"); self.st("new", "plan", "P")
        f = self.root / "state/plans/p.md"
        f.write_text(f.read_text().replace("- [ list of short Task names this Plan completes ]", "- T"))
        for a in (("set", "task", "T", "Approved"), ("set", "plan", "P", "Approved"), ("new", "prediction", "P"),
                  ("set", "prediction", "P", "Approved"), ("set", "prediction", "P", "Actualized"), ("new", "outcome", "P"),
                  ("set", "task", "T", "Completed"), ("set", "plan", "P", "Completed"), ("new", "analysis", "P"),
                  ("set", "prediction", "P", "Analyzed"), ("set", "outcome", "P", "Analyzed"), ("set", "analysis", "P", "Processed")):
            self.st(*a)
        f = self.root / "state/analyses/p.md"; f.write_text(f.read_text().replace("Result: [ Result Types, comma-separated: every type that applies ]", "Result: Accurate"))
        self.commit("run")

    def items(self):
        return sorted(p.name for d in KINDS for p in (self.root / "state" / d).glob("*.md") if p.name != "README.md")

    def test_empty_state_does_not_commit(self):
        r = self.run_script(); self.assertEqual(r.returncode, 0, r.stderr); self.assertIn("already clear", r.stdout)
        self.assertEqual(self.git("rev-list", "--count", "HEAD").strip(), "1")

    def test_complete_run_is_cleared_and_committed_with_a_built_body(self):
        self.full_run()
        r = self.run_script(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.items(), []); self.assertEqual(self.git("status", "--porcelain"), "")
        msg = self.git("log", "-1", "--format=%B")
        self.assertTrue(msg.startswith("Clear state\n\nPlans:\n- P (Completed, Accurate)\n\nTasks:\n- T (Completed)"), msg)
        self.assertIn("* `[Plan](./plans/plan-name.md)`", (self.root / "state/plans.md").read_text())
        self.assertTrue((self.root / "state/plans/README.md").exists())

    def test_a_change_outside_praxis_in_the_project_repository_is_not_this_runs(self):
        """In the meta project `.praxis` is a directory of the project repository: `git status` there lists the whole repository."""
        import shutil
        self.full_run()
        ws = Path(self.t.name + "-ws"); ws.mkdir()
        try:
            shutil.copytree(self.root, ws / ".praxis", ignore=shutil.ignore_patterns(".git"))
            for a in (("init", "-q"), ("add", "-A"), ("commit", "-qm", "project")):
                subprocess.run(["git", "-C", str(ws), *a], capture_output=True, text=True, env=ENV, check=True)
            (ws / "CLAUDE.md").write_text("an uncommitted change of the project\n"); (ws / ".claude").mkdir(); (ws / ".claude/x.md").write_text("x\n")
            r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(ws / ".praxis")], capture_output=True, text=True, env=ENV)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertNotIn("uncommitted", r.stdout)
        finally:
            shutil.rmtree(ws)

    def test_body_file_and_trailer(self):
        self.full_run()
        body = Path(self.t.name + "-body"); body.write_text("Prompt of today: did P.\n")
        try:
            r = self.run_script("--body", str(body), "--trailer", "Co-Authored-By: X <x@x>"); self.assertEqual(r.returncode, 0, r.stderr)
        finally:
            body.unlink()
        self.assertEqual(self.git("log", "-1", "--format=%B").strip(), "Clear state\n\nPrompt of today: did P.\n\nCo-Authored-By: X <x@x>")

    def test_body_from_stdin(self):
        self.full_run()
        r = self.run_script("--body", "-", stdin="From stdin.\n"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("From stdin.", self.git("log", "-1", "--format=%B"))

    def test_incomplete_run_is_refused(self):
        self.st("new", "task", "T"); self.commit("run")
        r = self.run_script(); self.assertEqual(r.returncode, 1); self.assertIn("task t: Identified", r.stdout)
        self.assertEqual(self.items(), ["t.md"]); self.assertEqual(self.git("log", "-1", "--format=%s").strip(), "run")

    def test_uncommitted_change_is_refused(self):
        self.full_run(); (self.root / "state/tasks/t.md").write_text("changed\n")
        r = self.run_script(); self.assertEqual(r.returncode, 1); self.assertIn("uncommitted:", r.stdout)
        self.assertIn("t.md", self.items())

    def test_dry_run_changes_nothing(self):
        self.full_run(); head = self.git("rev-parse", "HEAD")
        r = self.run_script("--dry-run"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Clear state", r.stdout); self.assertIn("would remove state/tasks/t.md", r.stdout)
        self.assertEqual(self.git("rev-parse", "HEAD"), head); self.assertEqual(len(self.items()), 5)


if __name__ == "__main__":
    unittest.main()
