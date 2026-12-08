"""Tests for add-item.py: run as `python3 -I test_add_item.py`, on a scratch copy of `.praxis`."""
import copy, shutil, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
PRAXIS = HERE.parents[2]
sys.path.insert(0, str(HERE))
import importlib.util
spec = importlib.util.spec_from_file_location("add_item", HERE / "add-item.py"); add_item = importlib.util.module_from_spec(spec); spec.loader.exec_module(add_item)

BELIEF = {"kind": "belief", "name": "A Zebra Is Striped", "status": "Hypothesized", "confidence": "Low",
          "sections": {"Statement": "s", "Basis": "b", "Bounds": "bo", "Conditions for Revision": "c", "Evidence Notes": "e"},
          "alignment": {"Reinforcing": ["Value: Honesty"], "Ambiguous": [], "Contradictory": []}}


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.root = Path(self.t.name) / ".praxis"
        shutil.copytree(PRAXIS, self.root, dirs_exist_ok=True, ignore=lambda d, names: [n for n in names if n in (".git", "__pycache__") or (Path(d) == PRAXIS and n == "state")])
        if (PRAXIS.parent / ".claude/skills").is_dir():  # installed skills have left factory/skills/ for the project's .claude/skills/
            shutil.copytree(PRAXIS.parent / ".claude/skills", self.root.parent / ".claude/skills", ignore=lambda d, names: [n for n in names if n == "__pycache__"])

    def tearDown(self): self.t.cleanup()

    def test_add_belief(self):
        f = add_item.add(self.root, BELIEF)
        text = f.read_text()
        self.assertIn("# Belief: A Zebra Is Striped", text); self.assertIn("Status: Hypothesized", text); self.assertIn("- Value: Honesty", text)
        self.assertTrue(text.index("## Domain Alignment") < text.index("## Evidence Notes"))  # the template's order
        self.assertIn("a-zebra-is-striped.md", (self.root / "domains/beliefs.md").read_text())
        self.assertIn("A Zebra Is Striped", (self.root / "tracking/confidence/beliefs.csv").read_text())

    def refuses(self, data, why):
        before = (self.root / "domains/beliefs.md").read_text()
        with self.assertRaises(add_item.Refuse) as c: add_item.add(self.root, data)
        self.assertIn(why, str(c.exception)); self.assertEqual(before, (self.root / "domains/beliefs.md").read_text())

    def test_refusals(self):
        d = copy.deepcopy(BELIEF); d["confidence"] = "High"; self.refuses(d, "legal start")
        d = copy.deepcopy(BELIEF); d["sections"]["Basis"] = " "; self.refuses(d, "empty")
        d = copy.deepcopy(BELIEF); del d["sections"]["Bounds"]; self.refuses(d, "sections must be")
        d = copy.deepcopy(BELIEF); d["alignment"]["Reinforcing"] = ["Value: Nonexistent"]; self.refuses(d, "no existing item")
        add_item.add(self.root, BELIEF); self.refuses(copy.deepcopy(BELIEF), "exists")  # a second item of the same name

    def test_pattern_and_rule(self):
        p = {"kind": "pattern", "name": "Do It", "status": "Hypothesized", "confidence": "Low",
             "sections": {k: "x" for k in ("Description", "Origin", "Context", "Procedure", "Implementing Skills", "Conditions for Revision", "Evidence Notes", "Confidence Alignment")},
             "alignment": {}}
        f = add_item.add(self.root, p); self.assertNotIn("Complexity:", f.read_text())  # a Pattern has no level (2026-11-22)
        self.assertIn("Low,Hypothesized,do-it.md,Do It", (self.root / "tracking/confidence/patterns.csv").read_text())
        r = {"kind": "rule", "name": "Be Nice", "status": "Asserted", "confidence": "High",
             "sections": {k: "x" for k in ("Description", "Protection", "Violation", "Exceptions", "Conditions for Revision")}, "alignment": {}}
        add_item.add(self.root, r); self.assertTrue((self.root / "domains/rules/be-nice.md").exists())

    def test_a_list_keeps_its_own_bullet(self):
        # the template's lists use "-" and the project's "*": a new entry takes the bullet of the list, and the old entries stay
        rl = self.root / "domains/rules.md"; rl.write_text(rl.read_text().replace("\n* [", "\n- ["))
        data = {"kind": "rule", "name": "Zebras MUST Be Striped", "status": "Asserted", "confidence": "High",
                "sections": {k: "x" for k in ("Description", "Protection", "Violation", "Exceptions", "Conditions for Revision")}, "alignment": {}}
        add_item.add(self.root, data); text = rl.read_text()
        self.assertNotIn("\n* [", text); self.assertIn("- [Zebras MUST Be Striped](rules/zebras-must-be-striped.md)", text)

    def test_dry_run_and_hygiene_clean(self):
        add_item.add(self.root, BELIEF, dry_run=True); self.assertFalse((self.root / "domains/beliefs/a-zebra-is-striped.md").exists())
        add_item.add(self.root, BELIEF)
        hy = importlib.util.spec_from_file_location("hy", HERE.parent / "hygiene/hygiene.py"); m = importlib.util.module_from_spec(hy); hy.loader.exec_module(m)
        self.assertEqual(m.check(self.root)[3], [])

    def skill(self, name, fm_name=None):
        d = self.root / "factory/skills" / name; (d / "references").mkdir(parents=True)
        (d / "SKILL.md").write_text(f"---\nname: {fm_name or name}\ndescription: Do a zebra thing.\nconfidence: Low\ncomplexity: Mechanical\n---\n\n# Skill: x\n")
        (d / "references/README.md").write_text("# References\n\nNone.\n")

    def test_register_skill_script_and_agent(self):
        self.skill("praxis-zebra")
        add_item.register(self.root, "skill", "praxis-zebra")
        lst = (self.root / "factory/skills.md").read_text()
        self.assertIn("- [praxis-zebra](skills/praxis-zebra/SKILL.md): Do a zebra thing.", lst)  # relative to factory/skills.md, so a viewer resolves it
        names = [l[3:].split("]")[0] for l in lst.splitlines() if l.startswith("- [")]
        self.assertEqual(names, sorted(names, key=str.lower))
        self.assertIn("praxis-zebra,,,Mechanical,Low,Unstable,.praxis/factory/skills/praxis-zebra,,0,0,1", (self.root / "tracking/confidence/skills.csv").read_text())
        d = self.root / "factory/scripts/zebra"; d.mkdir(); (d / "README.md").write_text("# Script: zebra\n\nComplexity: Mechanical\n")
        add_item.register(self.root, "script", "zebra")
        self.assertIn("- [zebra](scripts/zebra/README.md)", (self.root / "factory/scripts.md").read_text())
        self.assertIn("zebra,Mechanical,Low,Unstable,.praxis/factory/scripts/zebra,,0,0,1", (self.root / "tracking/confidence/scripts.csv").read_text())  # the complexity is the README's
        d = self.root / "factory/agents/striper"; d.mkdir(parents=True); (d / "README.md").write_text("# Agent: striper\n")
        add_item.register(self.root, "agent", "striper")
        lst = (self.root / "factory/agents.md").read_text()
        self.assertIn("- [striper](agents/striper/README.md)", lst); self.assertNotIn("short-name", lst)
        self.assertIn("striper,,,,Low,Unstable,.praxis/factory/agents/striper,,0,0,1", (self.root / "tracking/confidence/agents.csv").read_text())

    def test_a_script_without_a_complexity_line_is_refused(self):
        d = self.root / "factory/scripts/nolevel"; d.mkdir(); (d / "README.md").write_text("# Script: nolevel\n")  # no Complexity line
        before = ((self.root / "factory/scripts.md").read_text(), (self.root / "tracking/confidence/scripts.csv").read_text())
        with self.assertRaises(add_item.Refuse): add_item.register(self.root, "script", "nolevel")
        self.assertEqual(((self.root / "factory/scripts.md").read_text(), (self.root / "tracking/confidence/scripts.csv").read_text()), before)  # nothing was written

    def test_register_refusals_and_dry_run(self):
        with self.assertRaises(add_item.Refuse): add_item.register(self.root, "script", "no-such-script")
        with self.assertRaises(add_item.Refuse): add_item.register(self.root, "script", "hygiene")  # already listed
        with self.assertRaises(add_item.Refuse): add_item.register(self.root, "gadget", "x")
        self.skill("praxis-mismatch", fm_name="praxis-other")
        with self.assertRaises(add_item.Refuse): add_item.register(self.root, "skill", "praxis-mismatch")
        self.skill("praxis-dry"); before = (self.root / "factory/skills.md").read_text()
        add_item.register(self.root, "skill", "praxis-dry", dry_run=True)
        self.assertEqual((self.root / "factory/skills.md").read_text(), before)


if __name__ == "__main__":
    unittest.main()
