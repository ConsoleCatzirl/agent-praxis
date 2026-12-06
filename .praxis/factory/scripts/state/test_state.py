"""Tests for state.py: run as `python3 -I test_state.py`. Uses copies of the real lifecycles and templates."""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
PRAXIS = HERE.parents[2]
SCRIPT = HERE / "state.py"


def run(root, *args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True)


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.root = Path(self.t.name)
        for sub in ("lifecycles", "templates"):
            shutil.copytree(PRAXIS / sub, self.root / sub)
        for d in ("tasks", "plans", "predictions", "outcomes", "analyses", "learnings"):
            (self.root / "state" / d).mkdir(parents=True)
            (self.root / "state" / f"{d}.md").write_text(f"# {d}\n\n")

    def tearDown(self):
        self.t.cleanup()

    def test_new_task_and_flow(self):
        r = run(self.root, "new", "task", "Do the thing"); self.assertEqual(r.returncode, 0, r.stderr)
        f = self.root / "state/tasks/do-the-thing.md"; text = f.read_text()
        self.assertIn("# Task: Do the thing", text); self.assertIn("Status: Identified", text); self.assertNotIn("description:", text)
        self.assertIn("[Do the thing](./tasks/do-the-thing.md)", (self.root / "state/tasks.md").read_text())
        self.assertEqual(run(self.root, "set", "task", "Do the thing", "Approved").returncode, 0)
        self.assertEqual(run(self.root, "set", "task", "Do the thing", "Completed").returncode, 0)
        self.assertIn("do-the-thing: Completed", run(self.root, "list", "task").stdout)

    def test_new_fills_the_plan_field(self):
        run(self.root, "new", "plan", "P")
        self.assertEqual(run(self.root, "new", "prediction", "P").returncode, 0)
        self.assertIn("\nPlan: P\n", (self.root / "state/predictions/p.md").read_text())
        run(self.root, "new", "plan", "Q")
        self.assertEqual(run(self.root, "new", "prediction", "Q", "--field", "Plan=Other").returncode, 0)
        self.assertIn("\nPlan: Other\n", (self.root / "state/predictions/q.md").read_text())

    def test_refusals(self):
        run(self.root, "new", "task", "A")
        r = run(self.root, "set", "task", "A", "Completed"); self.assertEqual(r.returncode, 1); self.assertIn("not in the Stage Flow", r.stderr)
        r = run(self.root, "set", "task", "A", "Bogus"); self.assertEqual(r.returncode, 1); self.assertIn("not a task stage", r.stderr)
        r = run(self.root, "set", "task", "Missing", "Approved"); self.assertEqual(r.returncode, 1)
        r = run(self.root, "new", "task", "A"); self.assertEqual(r.returncode, 1)

    def test_every_kind_initial_status_and_allowed_transitions(self):
        for kind, nxt in (("plan", "Approved"), ("prediction", "Approved"), ("outcome", "Analyzed"), ("analysis", "Processed")):
            self.assertEqual(run(self.root, "new", kind, "X").returncode, 0)
            self.assertEqual(run(self.root, "set", kind, "X", nxt).returncode, 0, kind)

    def test_learning_kind_and_its_stage_flow(self):
        r = run(self.root, "new", "learning", "Check first"); self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.root / "state/learnings/check-first.md").read_text()
        self.assertIn("# Learning: Check first", text); self.assertIn("Learning Status: Recorded", text)
        self.assertIn("[Check first](./learnings/check-first.md)", (self.root / "state/learnings.md").read_text())
        r = run(self.root, "set", "learning", "Check first", "Cleared"); self.assertEqual(r.returncode, 1)  # Recorded is not cleared
        self.assertEqual(run(self.root, "set", "learning", "Check first", "Reported").returncode, 0)
        self.assertIn("check-first: Reported", run(self.root, "list", "learning").stdout)

    def test_a_recorded_learning_blocks_complete_and_routes_to_report(self):
        run(self.root, "new", "learning", "L")
        r = run(self.root, "check", "complete"); self.assertEqual(r.returncode, 1); self.assertIn("learning l: Recorded", r.stdout)
        run(self.root, "set", "learning", "L", "Reported")
        self.assertEqual(run(self.root, "check", "complete").returncode, 0)

    def test_bypass_and_field(self):
        r = run(self.root, "new", "plan", "B", "--status", "Bypassed", "--field", "Complexity=Regex"); self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.root / "state/plans/b.md").read_text()
        self.assertIn("Plan Status: Bypassed", text); self.assertIn("Complexity: Regex", text)
        self.assertEqual(run(self.root, "new", "plan", "C", "--field", "Nope=1").returncode, 1)

    def test_check_reflect(self):
        # the run of 2026-11-22: Tasks left with no Plan while one Bypassed Plan had its Outcome
        for t in ("Old one", "Old two", "New"):
            run(self.root, "new", "task", t)
        run(self.root, "new", "plan", "P", "--status", "Bypassed")
        f = self.root / "state/plans/p.md"; f.write_text(f.read_text().replace("- [ list of short Task names this Plan completes ]", "- New"))
        r = run(self.root, "check", "reflect"); self.assertEqual(r.returncode, 1)
        self.assertIn("task old-one: Identified, in no Plan", r.stdout); self.assertIn("task old-two", r.stdout)
        self.assertNotIn("task new:", r.stdout); self.assertIn("plan p: Bypassed, has no Outcome", r.stdout)
        run(self.root, "new", "outcome", "P", "--status", "Bypassed")
        for t in ("Old one", "Old two"):
            run(self.root, "set", "task", t, "Rejected")
        r = run(self.root, "check", "reflect"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("ok", r.stdout)

    def test_check_reflect_rejected_plan_does_not_cover(self):
        run(self.root, "new", "task", "T"); run(self.root, "new", "plan", "R")
        f = self.root / "state/plans/r.md"; f.write_text(f.read_text().replace("- [ list of short Task names this Plan completes ]", "- T"))
        run(self.root, "set", "plan", "R", "Rejected")
        r = run(self.root, "check", "reflect"); self.assertEqual(r.returncode, 1); self.assertIn("task t:", r.stdout)
        self.assertNotIn("plan r", r.stdout)

    def full_run(self, plan="P", task="T"):
        """One Task and one Plan taken through every stage to the ones that are cleared."""
        run(self.root, "new", "task", task); run(self.root, "new", "plan", plan)
        f = self.root / f"state/plans/{plan.lower()}.md"
        f.write_text(f.read_text().replace("- [ list of short Task names this Plan completes ]", f"- {task}"))
        for args in (("set", "task", task, "Approved"), ("set", "plan", plan, "Approved"), ("new", "prediction", plan),
                     ("set", "prediction", plan, "Approved"), ("set", "prediction", plan, "Actualized"), ("new", "outcome", plan),
                     ("set", "task", task, "Completed"), ("set", "plan", plan, "Completed"), ("new", "analysis", plan),
                     ("set", "prediction", plan, "Analyzed"), ("set", "outcome", plan, "Analyzed"), ("set", "analysis", plan, "Processed")):
            r = run(self.root, *args); self.assertEqual(r.returncode, 0, (args, r.stderr))

    def test_check_complete(self):
        r = run(self.root, "check", "complete"); self.assertEqual(r.returncode, 0); self.assertIn("ok: no state items", r.stdout)
        self.full_run()
        r = run(self.root, "check", "complete"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertEqual(r.stdout.strip(), "ok")
        (self.root / "state/analyses/p.md").unlink()
        r = run(self.root, "check", "complete"); self.assertEqual(r.returncode, 1); self.assertIn("plan p: Completed, has no Analysis", r.stdout)
        self.assertIn("not complete", r.stderr)

    def test_check_complete_stages_and_rejected_plan(self):
        self.full_run()
        run(self.root, "new", "plan", "R"); run(self.root, "new", "prediction", "R")
        r = run(self.root, "check", "complete"); self.assertEqual(r.returncode, 1)
        self.assertIn("plan r: Proposed, not a stage that is cleared", r.stdout); self.assertIn("prediction r: Created", r.stdout)
        self.assertEqual(r.stdout.count("plan r: Proposed, has no Outcome"), 1)  # shared with check reflect, printed once
        run(self.root, "set", "plan", "R", "Rejected"); run(self.root, "set", "prediction", "R", "Rejected")
        r = run(self.root, "check", "complete"); self.assertEqual(r.returncode, 1); self.assertIn("prediction r: Rejected", r.stdout)
        run(self.root, "set", "prediction", "R", "Analyzed")  # a Rejected Plan needs no Outcome or Analysis of its own
        r = run(self.root, "check", "complete"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_check_complete_on_recorded_runs(self):
        # the states just before the first two `Clear state` commits of this repository passed praxis-flow-verify-state
        for rev in ("a810e8f", "4ae7981"):
            with tempfile.TemporaryDirectory() as d:
                a = subprocess.run(["git", "-C", str(PRAXIS), "archive", rev, "state", "lifecycles"], capture_output=True)
                if a.returncode:
                    self.skipTest(f"{rev} is not in this repository")
                subprocess.run(["tar", "-x", "-C", d], input=a.stdout, check=True)
                r = run(d, "check", "complete"); self.assertEqual(r.returncode, 0, (rev, r.stdout, r.stderr))

    def plan_with(self, plan, *tasks):
        for t in tasks:
            run(self.root, "new", "task", t)
        run(self.root, "new", "plan", plan)
        f = self.root / f"state/plans/{plan.lower()}.md"
        f.write_text(f.read_text().replace("- [ list of short Task names this Plan completes ]", "\n".join(f"- {t}" for t in tasks)))
        for t in tasks:
            run(self.root, "set", "task", t, "Approved")

    def nxt(self):
        return run(self.root, "next").stdout.strip()

    def test_next_walks_the_cases(self):
        self.assertIn("case 2", self.nxt())
        run(self.root, "new", "task", "T"); self.assertIn("praxis-flow-plan (case 4)", self.nxt())
        run(self.root, "set", "task", "T", "Approved"); run(self.root, "new", "plan", "P")
        f = self.root / "state/plans/p.md"; f.write_text(f.read_text().replace("- [ list of short Task names this Plan completes ]", "- T"))
        self.assertIn("praxis-flow-predict (case 5)", self.nxt())
        run(self.root, "new", "prediction", "P"); self.assertIn("praxis-flow-discern (case 6)", self.nxt())
        self.assertEqual(run(self.root, "verdict", "P", "approve").returncode, 0); self.assertIn("praxis-flow-act (case 7)", self.nxt())
        run(self.root, "new", "outcome", "P")
        o = self.root / "state/outcomes/p.md"; o.write_text(o.read_text().replace("- [ list of direct and indirect effects and results of performing the Plan ]", "- did it, in two parts:\n  - the first"))
        r = run(self.root, "act", "P"); self.assertEqual(r.returncode, 0, r.stderr)  # a list item ending in a colon is not a field label
        self.assertIn("praxis-flow-analyze (case 9)", self.nxt())
        run(self.root, "new", "analysis", "P")
        a = self.root / "state/analyses/p.md"; a.write_text(a.read_text().replace("Result: [ Result Types, comma-separated: every type that applies ]", "Result: Accurate"))
        r = run(self.root, "analyze", "P"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("praxis-flow-learn (case 10)", self.nxt())
        run(self.root, "new", "task", "Fix the automation")  # Learn found an issue in a script's output
        self.assertIn("praxis-flow-plan (case 4)", self.nxt())
        run(self.root, "set", "task", "Fix the automation", "Rejected")  # (planned and done in a real run; rejected here to go on)
        run(self.root, "set", "analysis", "P", "Processed")
        run(self.root, "new", "learning", "Read first")  # Record wrote a Learning: only Report is left
        self.assertIn("praxis-flow-report (case 11)", self.nxt())
        run(self.root, "set", "learning", "Read first", "Reported")
        self.assertIn("praxis-flow-record, then praxis-flow-report (which clears the state) (case 3)", self.nxt())  # every item final: Record, not a clear
        self.assertEqual(run(self.root, "check", "complete").returncode, 0)

    def test_next_case_7_with_a_completed_plan(self):
        self.plan_with("A", "T1"); self.plan_with("B", "T2")
        for p in ("A", "B"):
            run(self.root, "new", "prediction", p); run(self.root, "verdict", p, "approve")
        run(self.root, "new", "outcome", "A")
        o = self.root / "state/outcomes/a.md"; o.write_text(o.read_text().replace("- [ list of direct and indirect effects and results of performing the Plan ]", "- x"))
        self.assertEqual(run(self.root, "act", "A").returncode, 0)
        self.assertIn("praxis-flow-act (case 7)", self.nxt())  # A Completed, B still Approved
        self.plan_with("C", "T3"); self.assertIn("praxis-flow-predict (case 5)", self.nxt())  # a Plan written mid-run
        run(self.root, "new", "prediction", "C")
        self.assertIn("case 6", self.nxt())  # C waits for Discern

    def test_dirty_is_about_praxis_not_the_whole_project_repository(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("st", SCRIPT); st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
        ws = Path(self.t.name + "-ws"); (ws / ".praxis").mkdir(parents=True)
        try:
            g = lambda *a: subprocess.run(["git", "-C", str(ws), "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True, check=True)
            (ws / ".praxis/x.md").write_text("x\n"); g("init", "-q"); g("add", "-A"); g("commit", "-qm", "c")
            (ws / "CLAUDE.md").write_text("outside\n"); (ws / ".claude").mkdir(); (ws / ".claude/y.md").write_text("y\n")
            self.assertFalse(st.dirty(ws / ".praxis"))  # the project's own changes are not the run's
            (ws / ".praxis/x.md").write_text("changed\n"); self.assertTrue(st.dirty(ws / ".praxis"))
        finally:
            shutil.rmtree(ws)

    def test_a_task_shared_by_two_plans_is_completed_by_the_last(self):
        self.plan_with("A", "T1", "T2"); self.plan_with("B"); b = self.root / "state/plans/b.md"
        b.write_text(b.read_text().replace("Tasks:\n\n", "Tasks:\n- T1\n\n", 1)); self.assertIn("- T1", b.read_text())
        for p in ("A", "B"):
            run(self.root, "new", "prediction", p); run(self.root, "verdict", p, "approve"); run(self.root, "new", "outcome", p)
            o = self.root / f"state/outcomes/{p.lower()}.md"; o.write_text(o.read_text().replace("- [ list of direct and indirect effects and results of performing the Plan ]", "- x"))
        task = lambda n: run(self.root, "list", "task").stdout
        self.assertEqual(run(self.root, "act", "A").returncode, 0)
        out = task("T1"); self.assertIn("t1: Approved", out); self.assertIn("t2: Completed", out)  # T1 waits for B
        self.assertEqual(run(self.root, "act", "B").returncode, 0)
        self.assertIn("t1: Completed", task("T1"))  # B is the last Plan that lists it
        self.assertEqual(run(self.root, "act", "B").returncode, 0); self.assertIn("t1: Completed", task("T1"))  # acted again: nothing moves, nothing refuses

    def test_act_refuses_an_unwritten_outcome_and_checks_before_writing(self):
        self.plan_with("P", "T"); run(self.root, "new", "prediction", "P"); run(self.root, "verdict", "P", "approve")
        r = run(self.root, "act", "P"); self.assertEqual(r.returncode, 1)  # no Outcome
        run(self.root, "new", "outcome", "P")
        r = run(self.root, "act", "P"); self.assertEqual(r.returncode, 1); self.assertIn("no Actualized Outcomes written", r.stderr)
        o = self.root / "state/outcomes/p.md"; o.write_text(o.read_text().replace("- [ list of direct and indirect effects and results of performing the Plan ]", "- a list item that ends in a colon:\n  - its sub-item"))
        run(self.root, "set", "task", "T", "Rejected")  # Rejected -> Completed is not a move: nothing may be written
        r = run(self.root, "act", "P"); self.assertEqual(r.returncode, 1)
        self.assertIn("p: Approved", run(self.root, "list", "plan").stdout)
        self.assertIn("p: Approved", run(self.root, "list", "prediction").stdout)

    def test_act_accepts_a_quoted_bracket_list(self):
        self.plan_with("P", "T"); run(self.root, "new", "prediction", "P"); run(self.root, "verdict", "P", "approve")
        run(self.root, "new", "outcome", "P"); o = self.root / "state/outcomes/p.md"
        o.write_text(o.read_text().replace("- [ list of direct and indirect effects and results of performing the Plan ]",
                                           "- Stable now allows [ Medium | High | Complete ], quoted from the lifecycle"))
        r = run(self.root, "act", "P"); self.assertEqual(r.returncode, 0, r.stderr)

    def test_analyze_marks_the_revision_chain(self):
        self.plan_with("Old", "T"); run(self.root, "new", "prediction", "Old")
        r = run(self.root, "verdict", "Old", "revise"); self.assertEqual(r.returncode, 1)  # needs a note
        r = run(self.root, "verdict", "Old", "revise", "--note", "cover X"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Revise: cover X", (self.root / "state/plans/old.md").read_text())
        run(self.root, "new", "plan", "New")
        f = self.root / "state/plans/new.md"
        f.write_text(f.read_text().replace("- [ list of short Task names this Plan completes ]", "- T").replace("[ any other notes, such as the Rejected Plan this one revises ]", "Revises Old."))
        run(self.root, "new", "prediction", "New"); run(self.root, "verdict", "New", "approve"); run(self.root, "new", "outcome", "New")
        o = self.root / "state/outcomes/new.md"; o.write_text(o.read_text().replace("- [ list of direct and indirect effects and results of performing the Plan ]", "- x"))
        run(self.root, "act", "New"); run(self.root, "new", "analysis", "New")
        self.assertEqual(run(self.root, "analyze", "New").returncode, 1)  # no Result yet
        a = self.root / "state/analyses/new.md"; a.write_text(a.read_text().replace("Result: [ Result Types, comma-separated: every type that applies ]", "Result: Helpful, Inaccurate"))
        r = run(self.root, "analyze", "New"); self.assertEqual(r.returncode, 0, r.stderr)
        out = run(self.root, "list", "prediction").stdout
        self.assertIn("old: Analyzed", out); self.assertIn("new: Analyzed", out)

    def test_bypass_and_reject(self):
        for t in ("Q1", "Q2"):
            run(self.root, "new", "task", t)
        r = run(self.root, "bypass", "Answer", "Q1", "Q2"); self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.root / "state/plans/answer.md").read_text()
        self.assertIn("Plan Status: Bypassed", text); self.assertIn("Tasks:\n- Q1\n- Q2\n", text); self.assertIn("Complexity: Trivial", text)
        self.assertIn("q1: Completed", run(self.root, "list", "task").stdout)
        self.assertIn("answer: Bypassed", run(self.root, "list", "outcome").stdout)
        self.plan_with("R", "T"); run(self.root, "new", "prediction", "R")
        r = run(self.root, "verdict", "R", "reject", "--note", "harmful"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("t: Rejected", run(self.root, "list", "task").stdout)


if __name__ == "__main__":
    unittest.main()
