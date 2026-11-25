"""Tests for complexitycheck.py: habits, skill levels, Patterns and their implementing skills, Plans. Run: python3 -I test_complexitycheck.py"""
import subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def habit(name, level, steps):
    return f"# Habit: {name}\n\nStatus: Unstable\n\nComplexity: {level}\n\n## Purpose\n\nx\n\n## Procedure\n\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n\n## Interface\n\nx\n"


def skill(name, level, implements=(), body=""):
    imp = ("implements:\n" + "".join(f"  - {p}\n" for p in implements)) if implements else ""
    return f"---\nname: {name}\ndescription: x\nconfidence: Low\ncomplexity: {level}\n{imp}---\n\n# Skill: {name}\n\n## Procedure\n\n1. {body or 'x'}\n"


def pattern(name, skills):
    return f"# Pattern: {name}\n\nStatus: Hypothesized\n\n## Procedure\n\nProse.\n\n## Implementing Skills\n\n" + "".join(f"- {s}: x\n" for s in skills)


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.ws = Path(self.t.name); self.root = self.ws / ".praxis"
        for sub in ("factory/scripts/s", "factory/scripts/m", "factory/habits/h", "factory/habits/g", "factory/patterns", "factory/skills/praxis-k", "state/plans"):
            (self.root / sub).mkdir(parents=True)
        (self.root / "factory/scripts/s/README.md").write_text("# Script: s\n\nComplexity: Structural\n")
        (self.root / "factory/scripts/m/README.md").write_text("# Script: m\n\nComplexity: Mechanical\n")
        self.write("factory/habits/h/README.md", habit("H", "Structural", ["Script: `.praxis/factory/scripts/s/s.py` (x)", "Script: `.praxis/factory/scripts/m/m.py`"]))
        self.write("factory/habits/g/README.md", habit("G", "Structural", ["Habit: H", "Script: `.praxis/factory/scripts/m/m.py`"]))
        self.write("factory/skills/praxis-k/SKILL.md", skill("praxis-k", "Qualitative", ["P"], "Run `.praxis/factory/habits/g/README.md`."))
        self.write("factory/patterns/p.md", pattern("P", ["praxis-k"]))

    def tearDown(self):
        self.t.cleanup()

    def write(self, rel, text):
        (self.root / rel).parent.mkdir(parents=True, exist_ok=True); (self.root / rel).write_text(text)

    def run_c(self):
        r = subprocess.run([sys.executable, "-I", str(HERE / "complexitycheck.py"), "--root", str(self.root)], capture_output=True, text=True)
        return r.returncode, r.stdout

    def test_consistent_tree(self):
        code, out = self.run_c(); self.assertEqual(code, 0, out)

    def test_habit_faults(self):
        self.write("factory/habits/h/README.md", habit("H", "Mechanical", ["Script: `.praxis/factory/scripts/s/s.py`", "Skill: praxis-k", "Agent: x", "Pattern: P", "do it by hand"]))
        code, out = self.run_c(); self.assertEqual(code, 1)
        for want in ("may not name a skill", "may not name a agent", "may not name a pattern", "step names no factory product", "Complexity Mechanical, but its highest step is Structural"):
            self.assertIn(want, out)

    def test_habit_cycle_and_qualitative(self):
        self.write("factory/habits/h/README.md", habit("H", "Qualitative", ["Habit: G"]))
        code, out = self.run_c(); self.assertIn("reaches itself", out); self.assertIn("never above Structural", out)

    def test_skill_below_a_product_it_runs(self):
        self.write("factory/skills/praxis-k/SKILL.md", skill("praxis-k", "Mechanical", ["P"], "Run `.praxis/factory/habits/g/README.md`."))
        code, out = self.run_c(); self.assertIn("complexity Mechanical, but its Procedure runs habit g at Structural", out)

    def test_pattern_and_implementers_must_agree(self):
        self.write("factory/patterns/q.md", pattern("Q", []))
        self.write("factory/patterns/r.md", pattern("R", ["praxis-k", "praxis-gone"]))
        self.write("factory/skills/praxis-j/SKILL.md", skill("praxis-j", "Regex", ["P", "Nope"]))
        self.write("factory/patterns/c.md", "# Pattern: C\n\nComplexity: Structural\n\n## Implementing Skills\n\n- praxis-k\n")
        code, out = self.run_c(); self.assertEqual(code, 1)
        for want in ("q.md: no implementing skill", "r.md: implementing skill praxis-gone does not exist", "r.md: lists praxis-k, whose implements: does not name",
                     "praxis-j/SKILL.md: implements 'P', which does not list it", "implements 'Nope', which is not a Pattern", "c.md: a Pattern has no Complexity"):
            self.assertIn(want, out)

    def test_only_the_leading_name_of_a_list_item_is_an_implementing_skill(self):
        # A `praxis-` word in the description after the colon (a directory, another product) is prose, not a skill.
        self.write("factory/skills/praxis-s/SKILL.md", skill("praxis-s", "Qualitative", ["S"]))
        self.write("factory/patterns/s.md", "# Pattern: S\n\nStatus: Hypothesized\n\n## Procedure\n\nProse.\n\n## Implementing Skills\n\n- praxis-s: a change in praxis-template, after praxis-other\n")
        code, out = self.run_c(); self.assertEqual(code, 0, out)
        self.assertNotIn("praxis-template", out); self.assertNotIn("praxis-other", out)

    def test_rejected_plan_is_not_checked(self):
        bad = "Complexity: Qualitative\n\nPlan Procedure:\n1. Pattern: Q — Skill: praxis-k (x)\n\nNotes:\nx\n"
        self.write("state/plans/x.md", "# Plan: X\n\nPlan Status: Rejected\n\n" + bad)
        code, out = self.run_c(); self.assertNotIn("Pattern 'Q'", out); self.assertEqual(code, 0, out)
        self.write("state/plans/x.md", "# Plan: X\n\nPlan Status: Proposed\n\n" + bad)
        code, out = self.run_c(); self.assertIn("praxis-k does not implement Pattern 'Q'", out)

    def test_plan_steps_and_level(self):
        self.write("state/plans/x.md", "# Plan: X\n\nComplexity: Structural\n\nPlan Procedure:\n1. Pattern: P — Skill: praxis-k (x)\n2. Pattern: Q — Skill: praxis-k\n\nNotes:\nx\n")
        code, out = self.run_c()
        self.assertIn("praxis-k does not implement Pattern 'Q'", out); self.assertIn("Complexity Structural, but its highest skill is Qualitative", out)


    def test_plan_valid_at_the_start_of_the_run(self):
        g = lambda *a: subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
        g("init", "-q"); g("add", "-A"); g("commit", "-qm", "Clear state")  # the run starts with praxis-k implementing P
        self.write("state/plans/x.md", "# Plan: X\n\nComplexity: Qualitative\n\nPlan Procedure:\n1. Pattern: P — Skill: praxis-k (x)\n2. Pattern: R — Skill: praxis-k\n\nNotes:\nx\n")
        self.write("factory/skills/praxis-k/SKILL.md", skill("praxis-k", "Qualitative", ["P2"], "Run `.praxis/factory/habits/g/README.md`."))
        (self.root / "factory/patterns/p.md").unlink(); self.write("factory/patterns/p2.md", pattern("P2", ["praxis-k"]))  # P renamed P2 in the run
        code, out = self.run_c()
        self.assertNotIn("Pattern 'P'", out)  # valid at the start of the run
        self.assertIn("praxis-k does not implement Pattern 'R'", out)  # valid at neither time
        self.assertEqual(code, 1, out)
    def install(self, name, text):
        """A skill as the install process leaves it: its files in the workspace's .claude/skills/, nothing in factory/skills/."""
        (self.ws / ".claude/skills" / name).mkdir(parents=True); (self.ws / ".claude/skills" / name / "SKILL.md").write_text(text)

    def test_an_installed_skill_is_a_skill(self):
        self.install("praxis-i", skill("praxis-i", "Qualitative", ["P"], "Run `.praxis/factory/scripts/s/s.py`."))
        self.write("factory/patterns/p.md", pattern("P", ["praxis-k", "praxis-i"]))
        self.write("state/plans/x.md", "# Plan: X\n\nPlan Status: Proposed\n\nComplexity: Qualitative\n\nPlan Procedure:\n1. Pattern: P \u2014 Skill: praxis-i (x)\n\nNotes:\nx\n")
        code, out = self.run_c(); self.assertEqual(code, 0, out)  # its Pattern lists it, its Plan step resolves, its level is read
        self.install("praxis-low", skill("praxis-low", "Regex", ["P"], "Run `.praxis/factory/scripts/s/s.py`."))
        code, out = self.run_c(); self.assertIn("praxis-low/SKILL.md: complexity Regex, but its Procedure runs script s at Structural", out)  # its Procedure is read there
        self.assertIn("praxis-low/SKILL.md: implements 'P', which does not list it", out)
        self.write("state/plans/x.md", "# Plan: X\n\nPlan Status: Proposed\n\nComplexity: Structural\n\nPlan Procedure:\n1. Pattern: P \u2014 Skill: praxis-i (x)\n\nNotes:\nx\n")
        code, out = self.run_c(); self.assertIn("Complexity Structural, but its highest skill is Qualitative", out)

    def test_the_skills_at_the_start_before_the_files_moved_under_praxis(self):
        """A `Clear state` commit from before the files moved under `.praxis/` (the Meta refactor) is read after the move."""
        import importlib.util, shutil
        spec = importlib.util.spec_from_file_location("cc", HERE / "complexitycheck.py"); cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
        g = lambda *a: subprocess.run(["git", "-C", str(self.ws), "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True, check=True)
        shutil.move(str(self.root / "factory"), str(self.ws / "factory"))  # the early layout: factory/ at the root of the repository
        g("init", "-q"); g("add", "-A", "-f"); g("commit", "-qm", "Clear state")
        shutil.move(str(self.ws / "factory"), str(self.root / "factory")); g("add", "-A", "-f"); g("commit", "-qm", "Meta refactor")
        start = cc.skills_at_start(self.root)
        self.assertEqual(start["praxis-k"][0], "Qualitative")

    def test_the_skills_at_the_start_include_installed_ones(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("cc", HERE / "complexitycheck.py"); cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
        g = lambda *a: subprocess.run(["git", "-C", str(self.ws), "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True, check=True)
        g("init", "-q"); self.install("praxis-i", skill("praxis-i", "Qualitative", ["P"])); g("add", "-A", "-f"); g("commit", "-qm", "Clear state")
        self.install("praxis-later", skill("praxis-later", "Regex"))  # added after the start of the run
        start = cc.skills_at_start(self.root)
        self.assertEqual(start["praxis-i"][0], "Qualitative"); self.assertNotIn("praxis-later", start); self.assertIn("praxis-k", start)  # a skill of .praxis/factory/skills in the workspace repository


if __name__ == "__main__":
    unittest.main()
