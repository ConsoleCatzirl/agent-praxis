"""Test for flow-signals.py: run as `python3 -I test_flow_signals.py`. Builds a scratch repository with one recorded run."""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
PRAXIS = HERE.parents[2]
SCRIPT = HERE / "flow-signals.py"


def git(root, *a): subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)


class T(unittest.TestCase):
    def test_result_lists_several_types(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("fs", SCRIPT); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
        self.assertEqual(fs.types("Incomplete, Inaccurate"), ["Incomplete", "Inaccurate"])
        self.assertTrue(fs.consistent("Incomplete, Inaccurate", ["- s"], ["- u"]))
        self.assertTrue(fs.consistent("Helpful, Inaccurate", ["- s"], []))
        self.assertTrue(fs.consistent("Incomplete", [], ["- u"]))
        self.assertTrue(fs.consistent("Accurate", [], []))
        self.assertFalse(fs.consistent("Accurate, Helpful", ["- s"], []))   # Accurate stands alone
        self.assertFalse(fs.consistent("Inaccurate", ["- s"], ["- u"]))      # Incomplete missing
        self.assertFalse(fs.consistent("Incomplete, Helpful", [], ["- u"]))  # no Surprise for Helpful
        self.assertFalse(fs.consistent("Bogus", [], []))

    def test_one_run(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            shutil.copytree(PRAXIS / "templates", root / "templates")
            for d in ("tasks", "plans", "predictions", "outcomes", "analyses"):
                (root / "state" / d).mkdir(parents=True); (root / "state" / d / "README.md").write_text("r")
            git(root, "init", "-q"); git(root, "add", "-A"); git(root, "commit", "-qm", "start")
            (root / "state/plans/a.md").write_text("# Plan: A\n\nPlan Status: Rejected\n\nNotes:\nRevise: more\n")
            (root / "state/plans/b.md").write_text("# Plan: B\n\nPlan Status: Completed\n")
            (root / "state/analyses/b.md").write_text("# Analysis: B\n\nResult: Accurate\n\nSurprises:\n- one\n- none\n\nOther Notes:\nx\n")
            git(root, "add", "-A"); git(root, "commit", "-qm", "run")
            for p in (root / "state/plans/a.md", root / "state/plans/b.md", root / "state/analyses/b.md"): p.unlink()
            git(root, "add", "-A"); git(root, "commit", "-qm", "Clear state", "-m", "summary")
            out = subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(root)], capture_output=True, text=True).stdout
            self.assertIn("Runs: 1", out); self.assertIn("revised 1", out); self.assertIn("surprises 1", out)
            self.assertIn("Accurate 100%", out); self.assertIn("Plans revised: 1 of 2", out)
            self.assertIn("first-pass 1 of 2 chains", out)  # A was revised; B is a chain of its own
            self.assertIn("consistent 0 of 1", out)  # Accurate with a Surprise
            self.assertIn("stages with own commit 0 of 7, folded 0", out)

    def test_current_and_write(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            shutil.copytree(PRAXIS / "templates", root / "templates")
            for d in ("tasks", "plans", "predictions", "outcomes", "analyses"):
                (root / "state" / d).mkdir(parents=True); (root / "state" / d / "README.md").write_text("r")
            (root / "tracking/signals").mkdir(parents=True)
            (root / "tracking/signals/outcomes-accurate.md").write_text("# Signal: A\n\nSignal created: 2026-11-01T00:00:00-08:00\nSignal modified: 2026-11-01T00:00:00-08:00\n\nConfidence: Low\n\n## Values\n\nNone yet: no run has been recorded in this project.\n\n## Notes\n")
            (root / "tracking/signals/outcomes-inaccurate.md").write_text("# Signal: I\n\nSignal modified: 2026-11-01T00:00:00-08:00\n\n## Values\n\nNone yet: no run has been recorded in this project.\n\n## Notes\n")
            git(root, "init", "-q"); git(root, "add", "-A"); git(root, "commit", "-qm", "Clear state")
            (root / "state/plans/b.md").write_text("# Plan: B\n\nPlan Status: Completed\n")
            (root / "state/analyses/b.md").write_text("# Analysis: B\n\nSurprises:\n- none\n\nUnfulfilled:\n- none\n\nResult: Accurate\n\nOther Notes:\nx\n")
            git(root, "add", "-A"); git(root, "commit", "-qm", "Analyze: b")
            head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
            r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(root), "--write"], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)  # --write needs --current
            out = subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(root), "--current", "--write"], capture_output=True, text=True).stdout
            self.assertIn("Runs: 1", out); self.assertIn("results {'Accurate': 1}", out); self.assertIn("Signal values written: 2", out)
            for n in ("outcomes-accurate", "outcomes-inaccurate"):  # a written Signal says when it was modified, and keeps its creation date
                sig = (root / "tracking/signals" / f"{n}.md").read_text()
                self.assertNotIn("Signal modified: 2026-11-01", sig)
                self.assertIn("1 of 1 Results" if n == "outcomes-accurate" else "0 of 1 Results", sig)
            self.assertIn("Signal created: 2026-11-01T00:00:00-08:00", (root / "tracking/signals/outcomes-accurate.md").read_text())
            text = (root / "tracking/signals/outcomes-accurate.md").read_text()
            self.assertIn("the run in progress (1 Plans;", text); self.assertIn("1 of 1 Results.", text); self.assertNotIn("None yet", text)
            self.assertEqual(head, subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout)  # no ref moved

    def test_outer_commits_leave_out_flow_work(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("fs", SCRIPT); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
        with tempfile.TemporaryDirectory() as t:
            ws = Path(t); root = ws / ".praxis"; root.mkdir(); git(ws, "init", "-q"); proj = ws / "proj"; proj.mkdir(); git(proj, "init", "-q")
            (ws / ".claude/skills/x").mkdir(parents=True); (ws / ".claude/skills/x/SKILL.md").write_text("x")
            git(ws, "add", ".claude"); git(ws, "commit", "-qm", "Flow work only")
            (ws / "CLAUDE.md").write_text("c"); (ws / ".claude/skills/x/SKILL.md").write_text("y")
            git(ws, "add", "CLAUDE.md", ".claude"); git(ws, "commit", "-qm", "mixed")
            (proj / "a.txt").write_text("a"); git(proj, "add", "-A"); git(proj, "commit", "-qm", "project work")
            import datetime; end = (datetime.datetime.now() + datetime.timedelta(days=1)).isoformat()
            self.assertEqual(fs.outer_commits(root, "2000-01-01", end), 2)  # mixed and project; not the .claude-only one

    def test_outer_repositories_by_layout(self):
        # On praxis-meta the project repository tracks `.praxis/` and is the Praxis repository itself:
        # it is not an outer repository, and a project repository is read on all its local branches.
        import importlib.util
        spec = importlib.util.spec_from_file_location("fs", SCRIPT); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
        with tempfile.TemporaryDirectory() as t:
            ws = Path(t); root = ws / ".praxis"; root.mkdir(); git(ws, "init", "-q"); proj = ws / "proj"; proj.mkdir(); git(proj, "init", "-q")
            (root / "flow.md").write_text("f"); git(ws, "add", ".praxis"); git(ws, "commit", "-qm", "Flow work")
            (root / "flow.md").write_text("g"); (ws / "CLAUDE.md").write_text("c"); git(ws, "add", ".praxis", "CLAUDE.md"); git(ws, "commit", "-qm", "Flow work and CLAUDE.md")
            (proj / "a.txt").write_text("a"); git(proj, "add", "-A"); git(proj, "commit", "-qm", "base")
            git(proj, "switch", "-q", "-c", "work"); (proj / "b.txt").write_text("b"); git(proj, "add", "-A"); git(proj, "commit", "-qm", "work on a branch")
            git(proj, "switch", "-q", "-"); (proj / "c.txt").write_text("c")  # the checkout is the first branch, not `work`
            import datetime; end = (datetime.datetime.now() + datetime.timedelta(days=1)).isoformat()
            self.assertEqual([r.name for r in fs.outer_repositories(root)], ["proj"])
            self.assertEqual(fs.outer_commits(root, "2000-01-01", end), 2)  # base and work, both on local branches; no project commit

    def test_signals(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            shutil.copytree(PRAXIS / "templates", root / "templates")
            for d in ("tasks", "plans", "predictions", "outcomes", "analyses"):
                (root / "state" / d).mkdir(parents=True); (root / "state" / d / "README.md").write_text("r")
            (root / "factory/patterns").mkdir(parents=True); (root / "tracking/confidence").mkdir(parents=True)
            (root / "factory/patterns/p.md").write_text("# Pattern: P\n\nComplexity: Structural\n")
            (root / "tracking/confidence/skills.csv").write_text("skill,model,effort,complexity,confidence,lifecycle,current-plan-count,total-plan-count,revision-count\nx,,,Qualitative,Low,Unstable,0,0,1\n")
            git(root, "init", "-q"); git(root, "add", "-A"); git(root, "commit", "-qm", "Clear state")
            (root / "state/plans/a.md").write_text("# Plan: A\n\nPlan Status: Rejected\n\nNotes:\nRevise: more\n")
            (root / "state/plans/b.md").write_text("# Plan: B\n\nPlan Status: Completed\n\nNotes:\nRevises A.\n")
            (root / "state/analyses/b.md").write_text("# Analysis: B\n\nSurprises:\n- one\n\nUnfulfilled:\n- none\n\nResult: Inaccurate\n\nDomain Misalignment:\nPractice: Keep Records was set aside.\n\nOther Notes:\nx\n")
            (root / "domains/practices").mkdir(parents=True); (root / "domains/practices/k.md").write_text("# Practice: Keep Records\n")
            git(root, "add", "-A"); git(root, "commit", "-qm", "Plan: a and b")
            (root / "tracking/confidence/skills.csv").write_text("skill,model,effort,complexity,confidence,lifecycle,current-plan-count,total-plan-count,revision-count\nx,,,Qualitative,Low,Unstable,1,1,1\n")
            git(root, "add", "-A"); git(root, "commit", "-qm", "Act, Analyze, Learn: b")
            for p in (root / "state/plans/a.md", root / "state/plans/b.md", root / "state/analyses/b.md"): p.unlink()
            git(root, "add", "-A"); git(root, "commit", "-qm", "Clear state", "-m", "summary")
            out = subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(root)], capture_output=True, text=True).stdout
            self.assertIn("first-pass 0 of 1 chains", out)  # B revises A: one chain, revised
            self.assertIn("consistent 1 of 1", out)  # Inaccurate: a Surprise, nothing unfulfilled
            self.assertIn("tracking rows changed 1; signal lines added 0", out)
            self.assertIn("runs with no Signal value written 1 of 1", out)
            self.assertIn("stages with own commit 1 of 7, folded 1", out)
            self.assertIn("complexity patterns S1, habits none, scripts none, skills Q1; misaligned 1", out)
            self.assertIn("Recurring Misalignment: Keep Records 1", out)

    def test_a_run_from_before_the_files_moved_under_praxis(self):
        """A run recorded when the files were at the root of the repository is still read after they moved under `.praxis/`."""
        with tempfile.TemporaryDirectory() as t:
            ws = Path(t); root = ws / ".praxis"; root.mkdir()
            shutil.copytree(PRAXIS / "templates", root / "templates")  # the working tree's templates, which `required` reads
            for d in ("tasks", "plans", "predictions", "outcomes", "analyses"):
                (ws / "state" / d).mkdir(parents=True); (ws / "state" / d / "README.md").write_text("r")
            git(ws, "init", "-q"); git(ws, "add", "-A"); git(ws, "commit", "-qm", "start")
            (ws / "state/plans/a.md").write_text("# Plan: A\n\nPlan Status: Rejected\n\nNotes:\nRevise: more\n")
            (ws / "state/plans/b.md").write_text("# Plan: B\n\nPlan Status: Completed\n")
            (ws / "state/analyses/b.md").write_text("# Analysis: B\n\nResult: Accurate\n\nSurprises:\n- one\n- none\n\nOther Notes:\nx\n")
            git(ws, "add", "-A"); git(ws, "commit", "-qm", "run")
            for p in ("plans/a.md", "plans/b.md", "analyses/b.md"): (ws / "state" / p).unlink()
            git(ws, "add", "-A"); git(ws, "commit", "-qm", "Clear state", "-m", "summary")
            git(ws, "mv", "state", ".praxis/state"); git(ws, "commit", "-qm", "Meta refactor")  # the files move under .praxis/
            out = subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(root)], capture_output=True, text=True).stdout
            self.assertIn("Runs: 1", out); self.assertIn("revised 1", out); self.assertIn("surprises 1", out)


if __name__ == "__main__":
    unittest.main()
