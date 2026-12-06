"""Tests for promote.py on a temporary project with a copy of the real lifecycles. Run: python3 -I test_promote.py"""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRAXIS = HERE.parents[2]
SKILL = "---\nname: praxis-zebra\ndescription: z\nconfidence: {c}\ncomplexity: Mechanical\n---\n\n# Skill: z\n"


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.ws = Path(self.t.name); self.root = self.ws / ".praxis"
        shutil.copytree(PRAXIS / "lifecycles", self.root / "lifecycles")
        tc = self.root / "tracking/confidence"; tc.mkdir(parents=True)
        (self.root / "domains/beliefs").mkdir(parents=True)
        (self.root / "domains/beliefs/zebras-are-striped.md").write_text(
            "# Belief: Zebras Are Striped\n\nBelief created: 2026-01-01T00:00:00+00:00\nBelief modified: 2026-01-01T00:00:00+00:00\n\nStatus: Hypothesized\n\nConfidence: Medium\n")
        (tc / "beliefs.csv").write_text("confidence,lifecycle,details,name\nMedium,Hypothesized,zebras-are-striped.md,Zebras Are Striped\n")
        (self.root / "domains/rules").mkdir(parents=True)
        (self.root / "domains/rules/stripes-must-show.md").write_text("# Rule: Stripes MUST Show\n\nStatus: Asserted\n\nConfidence: High\n")
        s = self.root / "factory/skills/praxis-zebra"; s.mkdir(parents=True); (s / "SKILL.md").write_text(SKILL.format(c="Medium"))
        (tc / "skills.csv").write_text("skill,model,effort,complexity,confidence,lifecycle,source,install,current-plan-count,total-plan-count,revision-count\npraxis-zebra,,,Mechanical,Medium,Unstable,.praxis/factory/skills/praxis-zebra,,2,3,1\n")

    def tearDown(self):
        self.t.cleanup()

    def run_p(self, *a):
        return subprocess.run([sys.executable, "-I", str(HERE / "promote.py"), "--root", str(self.root), *a], capture_output=True, text=True)

    def test_evidenced_move_writes_file_row_and_timestamp(self):
        r = self.run_p("belief", "Zebras Are Striped", "--status", "Evidenced"); self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.root / "domains/beliefs/zebras-are-striped.md").read_text()
        self.assertIn("Status: Evidenced", text); self.assertNotIn("modified: 2026-01-01", text)
        self.assertIn("Medium,Evidenced,zebras-are-striped.md,Zebras Are Striped", (self.root / "tracking/confidence/beliefs.csv").read_text())

    def test_refusals_leave_files_alone(self):
        before = (self.root / "domains/beliefs/zebras-are-striped.md").read_text()
        for args, why in ((("belief", "zebras-are-striped", "--status", "Established"), "Stage Flow"),
                          (("belief", "zebras-are-striped", "--confidence", "Complete"), "Level Flow"),
                          (("belief", "zebras-are-striped", "--status", "Debunked"), "allows confidence"),
                          (("rule", "Stripes MUST Show", "--status", "Proposed"), "Stage Flow"),
                          (("belief", "Nope", "--confidence", "Low"), "0 belief items"),
                          (("gadget", "x", "--confidence", "Low"), "unknown kind")):
            r = self.run_p(*args); self.assertEqual(r.returncode, 1, args); self.assertIn(why, r.stderr, args)
        self.assertEqual((self.root / "domains/beliefs/zebras-are-striped.md").read_text(), before)

    def test_rule_without_a_table(self):
        r = self.run_p("rule", "Stripes MUST Show", "--status", "Questioned", "--confidence", "Medium"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Status: Questioned", (self.root / "domains/rules/stripes-must-show.md").read_text())

    def installed(self, name):
        link = self.root / "factory/skills" / name
        return link.is_symlink() and (self.ws / ".claude/skills" / name / "SKILL.md").is_file() and not (self.ws / ".claude/skills" / name).is_symlink() \
            and f",.claude/skills/{name}," in (self.root / "tracking/confidence/skills.csv").read_text()  # moved, linked from the factory, recorded

    def test_install_at_high_stay_installed_when_unstable_uninstall_at_none(self):
        r = self.run_p("skill", "praxis-zebra", "--status", "Stable", "--confidence", "High"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(self.installed("praxis-zebra")); self.assertIn("High,Stable,.praxis/factory/skills/praxis-zebra,.claude/skills/praxis-zebra,2,3,1", (self.root / "tracking/confidence/skills.csv").read_text())
        self.assertIn("confidence: High", (self.ws / ".claude/skills/praxis-zebra/SKILL.md").read_text())  # written where the skill is installed
        r = self.run_p("skill", "praxis-zebra", "--confidence", "Medium"); self.assertEqual(r.returncode, 0, r.stderr)  # High -> Medium stays Stable
        self.assertTrue(self.installed("praxis-zebra")); self.assertIn("Medium,Stable,.praxis/factory/skills/praxis-zebra,.claude/skills/praxis-zebra,2,3,1", (self.root / "tracking/confidence/skills.csv").read_text())
        r = self.run_p("skill", "praxis-zebra", "--confidence", "Low"); self.assertEqual(r.returncode, 0, r.stderr)  # Medium -> Low makes it Unstable
        self.assertIn("Stable/Medium -> Unstable/Low", r.stdout)
        self.assertTrue(self.installed("praxis-zebra"))  # Low is above None: still installed
        r = self.run_p("skill", "praxis-zebra", "--confidence", "None"); self.assertEqual(r.returncode, 0, r.stderr)  # a fall to None retires it
        self.assertIn("Unstable/Low -> Retired/None", r.stdout)
        self.assertFalse(self.installed("praxis-zebra")); self.assertTrue((self.root / "factory/skills/praxis-zebra/SKILL.md").is_file())
        self.assertFalse((self.root / "factory/skills/praxis-zebra").is_symlink()); self.assertFalse((self.ws / ".claude/skills/praxis-zebra").exists()); self.assertIn("None,Retired,.praxis/factory/skills/praxis-zebra,,2,3,1", (self.root / "tracking/confidence/skills.csv").read_text())

    def test_evidence_is_printed_with_the_move_and_refused_for_a_domain_item(self):
        sk = self.root / "factory/skills/praxis-zebra/SKILL.md"; sk.write_text(sk.read_text() + "\n## Notes\n\nNone yet.\n")
        r = self.run_p("skill", "praxis-zebra", "--confidence", "Low", "--evidence", "Plan P: Helpful, so the level moves."); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("evidence for the commit message: skill praxis-zebra: Plan P: Helpful, so the level moves.", r.stdout); self.assertNotIn("Plan P: Helpful", sk.read_text())
        r = self.run_p("belief", "Zebras Are Striped", "--confidence", "Low", "--evidence", "x"); self.assertEqual(r.returncode, 1); self.assertIn("--evidence is for a product", r.stderr)

    def test_an_agent_installs_from_low_and_a_hook_registers_at_high(self):
        import json
        tc = self.root / "tracking/confidence"
        a = self.root / "factory/agents/zebra-a"; a.mkdir(parents=True); (a / "README.md").write_text("# Agent: zebra-a\n\nAgent created: 2026-01-01T00:00:00+00:00\nAgent modified: 2026-01-01T00:00:00+00:00\n\nStatus: Unstable\n\nConfidence: Low\n")
        (a / "zebra-a.md").write_text("---\nname: zebra-a\n---\nx\n")
        (tc / "agents.csv").write_text("agent,model,effort,confidence,lifecycle,source,install,current-plan-count,total-plan-count,version\nzebra-a,,,Low,Unstable,.praxis/factory/agents/zebra-a,,0,0,1.0.0\n")
        r = self.run_p("agent", "zebra-a", "--confidence", "Medium"); self.assertEqual(r.returncode, 0, r.stderr)  # an agent at Low or above is installed
        self.assertTrue((self.ws / ".claude/agents/zebra-a.md").is_file()); self.assertTrue((a / "zebra-a.md").is_symlink())
        self.assertIn("Medium,Unstable,.praxis/factory/agents/zebra-a,.claude/agents/zebra-a.md", (tc / "agents.csv").read_text())
        h = self.root / "factory/hooks/zebra-h"; h.mkdir(parents=True)
        reg = {"event": "PreToolUse", "matcher": "Bash", "command": "echo zebra"}
        (h / "README.md").write_text("# Hook: zebra-h\n\nHook created: 2026-01-01T00:00:00+00:00\nHook modified: 2026-01-01T00:00:00+00:00\n\nStatus: Unstable\n\nConfidence: Medium\n\n## Registration\n\n```json\n" + json.dumps(reg) + "\n```\n")
        (tc / "hooks.csv").write_text("hook,confidence,lifecycle,source,install,current-plan-count,total-plan-count,version\nzebra-h,Medium,Unstable,.praxis/factory/hooks/zebra-h,,0,0,1.0.0\n")
        sf = self.ws / ".claude/settings.json"
        r = self.run_p("hook", "zebra-h", "--confidence", "Low"); self.assertEqual(r.returncode, 0, r.stderr); self.assertFalse(sf.exists())  # below High: not registered
        r = self.run_p("hook", "zebra-h", "--confidence", "Medium"); r = self.run_p("hook", "zebra-h", "--status", "Stable", "--confidence", "High"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("register zebra-h", r.stdout); self.assertEqual(json.loads(sf.read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"], "echo zebra")
        self.assertIn("High,Stable,.praxis/factory/hooks/zebra-h,.claude/settings.json", (tc / "hooks.csv").read_text())
        r = self.run_p("hook", "zebra-h", "--confidence", "Medium"); self.assertEqual(r.returncode, 0, r.stderr); self.assertTrue(sf.exists())  # High to Medium stays registered
        r = self.run_p("hook", "zebra-h", "--status", "Retired", "--confidence", "None"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("unregister zebra-h", r.stdout); self.assertFalse(sf.exists()); self.assertIn("None,Retired,.praxis/factory/hooks/zebra-h,,", (tc / "hooks.csv").read_text())
        (h / "README.md").write_text((h / "README.md").read_text().split("## Registration")[0].replace("Status: Retired", "Status: Unstable").replace("Confidence: None", "Confidence: Medium"))  # no Registration section: the move is refused, nothing written
        (tc / "hooks.csv").write_text("hook,confidence,lifecycle,source,install,current-plan-count,total-plan-count,version\nzebra-h,Medium,Unstable,.praxis/factory/hooks/zebra-h,,0,0,1.0.0\n")
        r = self.run_p("hook", "zebra-h", "--status", "Stable", "--confidence", "High"); self.assertEqual(r.returncode, 1); self.assertIn("Registration", r.stderr)
        self.assertIn("Medium,Unstable,.praxis/factory/hooks/zebra-h,,0", (tc / "hooks.csv").read_text())

    def test_hysteresis_at_medium(self):
        # Unstable/Medium -> High makes it Stable without --status
        r = self.run_p("skill", "praxis-zebra", "--confidence", "High"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Unstable/Medium -> Stable/High", r.stdout)
        # Stable/High -> Unstable at Medium is refused: the stage leaves Stable only at Low
        r = self.run_p("skill", "praxis-zebra", "--status", "Unstable", "--confidence", "Medium"); self.assertEqual(r.returncode, 1)
        self.assertIn("needs confidence Low", r.stderr)
        # Stable/Medium stays Stable; Unstable/Low -> Medium stays Unstable
        self.assertEqual(self.run_p("skill", "praxis-zebra", "--confidence", "Medium").returncode, 0)
        self.assertIn("Medium,Stable,", (self.root / "tracking/confidence/skills.csv").read_text())
        self.assertEqual(self.run_p("skill", "praxis-zebra", "--confidence", "Low").returncode, 0)
        r = self.run_p("skill", "praxis-zebra", "--confidence", "Medium"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Unstable/Low -> Unstable/Medium", r.stdout)
        # Unstable/Medium -> Stable at Medium is refused: the stage enters Stable only at High
        r = self.run_p("skill", "praxis-zebra", "--status", "Stable", "--confidence", "Medium"); self.assertEqual(r.returncode, 1)
        self.assertIn("needs confidence High", r.stderr)

    def test_a_flow_skill_installs_at_medium(self):
        s = self.root / "factory/skills/praxis-flow-act"; s.mkdir(parents=True)
        (s / "SKILL.md").write_text(SKILL.replace("praxis-zebra", "praxis-flow-act").format(c="Low"))
        with open(self.root / "tracking/confidence/skills.csv", "a") as f:
            f.write("praxis-flow-act,,,Qualitative,Low,Unstable,.praxis/factory/skills/praxis-flow-act,,0,0,1\n")
        r = self.run_p("skill", "praxis-flow-act", "--confidence", "Medium"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(self.installed("praxis-flow-act"))

    def test_retiring_uninstalls(self):
        self.run_p("skill", "praxis-zebra", "--status", "Stable", "--confidence", "High")
        r = self.run_p("skill", "praxis-zebra", "--status", "Retired"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(self.installed("praxis-zebra"))

    def test_dry_run_and_cleared(self):
        r = self.run_p("--dry-run", "skill", "praxis-zebra", "--status", "Stable", "--confidence", "High"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("would change install praxis-zebra", r.stdout); self.assertTrue((self.root / "factory/skills/praxis-zebra/SKILL.md").is_file()); self.assertFalse((self.ws / ".claude").exists())
        self.assertIn("confidence: Medium", (self.root / "factory/skills/praxis-zebra/SKILL.md").read_text())
        r = self.run_p("skill", "praxis-zebra", "--status", "Retired", "--confidence", "Low"); self.assertEqual(r.returncode, 0, r.stderr)
        r = self.run_p("skill", "praxis-zebra", "--status", "Cleared"); self.assertEqual(r.returncode, 1); self.assertIn("git rm", r.stderr)


if __name__ == "__main__":
    unittest.main()
