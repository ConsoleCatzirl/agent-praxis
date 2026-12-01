"""Tests for hygiene.py: run as `python3 -I test_hygiene.py`. A clean copy has no findings; planted defects are found."""
import shutil, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
PRAXIS = HERE.parents[2]
sys.path.insert(0, str(HERE))
import hygiene


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.root = Path(self.t.name) / ".praxis"
        shutil.copytree(PRAXIS, self.root, ignore=lambda d, names: [n for n in names if n in (".git", "__pycache__") or (Path(d) == PRAXIS and n == "state")])
        (self.root / "state").mkdir()
        # an installed skill has left factory/skills/ for the project's .claude/skills/ (a skill still linked from the old process is copied as files)
        if (PRAXIS.parent / ".claude/skills").is_dir():
            shutil.copytree(PRAXIS.parent / ".claude/skills", self.root.parent / ".claude/skills", ignore=lambda d, names: [n for n in names if n == "__pycache__"])

    def skill(self, name):
        for base in (self.root.parent / ".claude/skills", self.root / "factory/skills"):  # the installed copy is the one that counts
            if (base / name / "SKILL.md").is_file(): return base / name / "SKILL.md"

    def tearDown(self): self.t.cleanup()

    def findings(self): return hygiene.check(self.root)[3]

    def test_clean_copy(self): self.assertEqual(self.findings(), [])

    def test_unresolved_alignment(self):
        p = next(x for d in ("beliefs", "practices", "principles", "values", "expectations", "intentions") for x in sorted((self.root / "domains" / d).glob("*.md")) if x.name != "README.md" and "Contradictory:\n- none known" in x.read_text())
        p.write_text(p.read_text().replace("Contradictory:\n- none known", "Contradictory:\n- Rule: Nonexistent Rule"))
        self.assertTrue(any("Nonexistent Rule" in x for x in self.findings()))

    def test_unlisted_item_and_bad_status(self):
        d = self.root / "domains/rules"; src = [x for x in d.glob("*.md") if x.name != "README.md"][0]
        (d / "extra.md").write_text(src.read_text().replace("Status: Asserted", "Status: Bogus").replace("# Rule: ", "# Rule: Extra ", 1))
        f = self.findings()
        self.assertTrue(any("does not list extra.md" in x for x in f)); self.assertTrue(any("Bogus" in x for x in f))

    def test_introspections_list(self):
        d = self.root / "tracking/introspections"; items = [x for x in sorted(d.glob("*.md")) if x.name != "README.md"]
        if not items: self.skipTest("this tree has no introspection item to copy")
        src = items[0]
        (d / "2026-01-01-extra.md").write_text(src.read_text())
        f = self.findings()
        self.assertTrue(any("tracking/introspections.md: does not list 2026-01-01-extra.md" in x for x in f), f)

    def test_forecasts(self):
        d = self.root / "tracking/forecasts"; items = [x for x in sorted(d.glob("*.md")) if x.name != "README.md"]
        if not items: self.skipTest("this tree has no forecast item to copy")
        src = items[0]; text = src.read_text()
        (d / "2026-01-01-extra.md").write_text(text)
        f = self.findings(); self.assertTrue(any("tracking/forecasts.md: does not list 2026-01-01-extra.md" in x for x in f), f)
        (d / "2026-01-01-extra.md").unlink()
        src.write_text(text.replace("Status: Tracked", "Status: Bogus", 1))
        self.assertTrue(any(f"{src.name}: Status Bogus is not a stage of the forecast lifecycle" in x for x in self.findings()))
        import re
        src.write_text(re.sub(r"(?m)^\| \d{4}-.*\n", "", text))     # Tracked with no row in its Scores table
        self.assertTrue(any(f"{src.name}: Tracked, but its Scores table has no row" in x for x in self.findings()))
        src.write_text(re.sub(r"(?ms)^Signals:\n.*?\n\n", "Signals:\n\n", text, count=1))
        self.assertTrue(any(f"{src.name}: relates to no Signal" in x for x in self.findings()))
        src.write_text(re.sub(r"signals/[a-z0-9-]+\.md", "signals/nonexistent.md", text))
        self.assertTrue(any(f"{src.name}: Signal nonexistent does not exist" in x for x in self.findings()))

    def test_tracking_and_skill_name(self):
        c = next(x for x in (self.root / "tracking/confidence" / n for n in ("beliefs.csv", "expectations.csv", "patterns.csv")) if len(x.read_text().splitlines()) > 1)
        lines = c.read_text().splitlines(); c.write_text("\n".join(lines[:-1]) + "\n")
        s = self.skill("praxis-flow-act"); s.write_text(s.read_text().replace("name: praxis-flow-act", "name: praxis-act", 1))
        f = self.findings()
        self.assertTrue(any(f"{c.name}: no row" in x for x in f)); self.assertTrue(any("name is 'praxis-act'" in x for x in f))

    def test_skill_complexity(self):
        s = self.skill("praxis-flow-clear-state"); text = s.read_text()
        s.write_text(text.replace("complexity: Structural", "complexity: Regex", 1))
        self.assertTrue(any("praxis-flow-clear-state/SKILL.md: complexity Regex != tracking row Structural" in x for x in self.findings()))
        s.write_text(text.replace("complexity: Structural\n", "", 1))
        self.assertTrue(any("praxis-flow-clear-state/SKILL.md: no complexity in its frontmatter" in x for x in self.findings()))

    def test_an_installed_skill_is_listed_by_either_path(self):
        src = self.skill("praxis-flow-act"); inst = self.root.parent / ".claude/skills/praxis-flow-act"
        inst.parent.mkdir(parents=True, exist_ok=True)
        if not inst.exists(): shutil.move(str(src.parent), str(inst))
        shutil.rmtree(self.root / "factory/skills/praxis-flow-act", ignore_errors=True)  # installed: nothing left in factory/skills/
        sl = self.root / "factory/skills.md"; text = sl.read_text()
        old, new = "](skills/praxis-flow-act/SKILL.md)", "](../../.claude/skills/praxis-flow-act/SKILL.md)"  # relative to factory/skills.md
        text = text.replace(new, old)  # the list may link it either way: start from the factory path
        sl.write_text(text); self.assertEqual(self.findings(), [])  # listed by its factory path, the installed skill still exists
        sl.write_text(text.replace(old, new)); self.assertEqual(self.findings(), [])  # or by its install path
        sl.write_text(text.replace(old, "](../../.claude/skills/praxis-flow-gone/SKILL.md)"))
        f = self.findings()
        self.assertTrue(any("does not list praxis-flow-act" in x for x in f) and any("lists praxis-flow-gone, which does not exist" in x for x in f), f)

    def test_rule_name_and_exceptions(self):
        d = self.root / "domains/rules"
        p = d / "every-prompt-must-follow-the-flow.md"; text = p.read_text()
        p.write_text(text.replace("# Rule: Every Prompt MUST Follow the Flow", "# Rule: Follow the Flow"))
        self.assertTrue(any("rule name 'Follow the Flow' is not of the form X V Y" in x for x in self.findings()))
        p.write_text(text.replace("# Rule: Every Prompt MUST Follow the Flow", "# Rule: Every Prompt MAY Follow the Flow"))
        self.assertTrue(any("rule name 'Every Prompt MAY Follow the Flow'" in x for x in self.findings()))
        for v in ("SHALL", "SHALL NOT"):  # the owner: a rule's verb is MUST or SHOULD (with NOT), 2026-11-24
            p.write_text(text.replace("# Rule: Every Prompt MUST Follow the Flow", f"# Rule: Every Prompt {v} Follow the Flow"))
            self.assertTrue(any(f"rule name 'Every Prompt {v} Follow the Flow'" in x for x in self.findings()), v)
        for v in ("MUST NOT", "SHOULD", "SHOULD NOT"):
            p.write_text(text.replace("# Rule: Every Prompt MUST Follow the Flow", f"# Rule: Every Prompt {v} Follow the Flow"))
            self.assertFalse(any("rule name" in x for x in self.findings()), v)
        p.write_text(text.replace("None. The Bypass", "A trivial prompt is allowed to skip. The Bypass"))
        self.assertTrue(any("exception 'A trivial prompt is allowed to skip." in x for x in self.findings()))
        p.write_text(text.replace("None. The Bypass", "- The agent MAY skip Predict when every Task is trivial. The Bypass"))
        self.assertEqual(self.findings(), [])


if __name__ == "__main__":
    unittest.main()
