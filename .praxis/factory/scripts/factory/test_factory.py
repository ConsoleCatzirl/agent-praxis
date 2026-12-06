"""Tests for factory.py on a scratch copy of `.praxis` and the installed skills. Run: python3 -I test_factory.py"""
import csv, importlib.util, io, os, shutil, subprocess, sys, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRAXIS = HERE.parents[2]
spec = importlib.util.spec_from_file_location("factory", HERE / "factory.py"); F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.ws = Path(self.t.name); self.root = self.ws / ".praxis"
        shutil.copytree(PRAXIS, self.root, symlinks=True, ignore=lambda d, names: [n for n in names if n in (".git", "__pycache__") or (Path(d) == PRAXIS and n == "state") or n == "test_factory.py"])  # the test names its own products
        if (PRAXIS.parent / ".claude/skills").is_dir():  # installed skills have left factory/skills/
            shutil.copytree(PRAXIS.parent / ".claude/skills", self.ws / ".claude/skills", ignore=lambda d, names: [n for n in names if n == "__pycache__"])
        (self.ws / ".claude/skills").mkdir(parents=True, exist_ok=True)
        (self.root / "state").mkdir(); (self.root / "state/README.md").write_text("# State\n")
        self.base0 = self.checks()  # the findings the tree has before a product is made

    def tearDown(self): self.t.cleanup()

    def run_f(self, *a):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = F.main(["--root", str(self.root), *a])
        return code, out.getvalue() + err.getvalue()

    def checks(self):
        r = {}
        for c in ("hygiene", "tmplcheck"):
            p = subprocess.run([sys.executable, "-I", str(PRAXIS / f"factory/scripts/{c}/{c}.py"), "--root", str(self.root)], capture_output=True, text=True)
            r[c] = p.stdout.strip().split("\n")[-1]
        return r

    def row(self, ptype, name):
        t = self.root / f"tracking/confidence/{ptype}s.csv"
        return next((r for r in csv.DictReader(t.read_text().splitlines()) if r[ptype] == name), None)

    def test_create_each_type_lists_tracks_and_passes_the_checks(self):
        for ptype, cx in (("script", "Structural"), ("agent", "Qualitative"), ("habit", "Mechanical"), ("hook", "Regex"), ("tool", "Mechanical"), ("skill", "Qualitative")):
            code, out = self.run_f("create", ptype, "zebra-x", "--purpose", "Count stripes.", "--complexity", cx, "--origin", "A test.")
            self.assertEqual(code, 0, (ptype, out))
            d = self.root / f"factory/{ptype}s/zebra-x"; self.assertTrue(d.is_dir(), ptype)
            r = self.row(ptype, "zebra-x"); self.assertEqual((r["confidence"], r["lifecycle"], r["source"], r["install"], r["version"]), ("Low", "Unstable", f".praxis/factory/{ptype}s/zebra-x", "", "1.0.0"), ptype)
            self.assertIn(f"]({ptype}s/zebra-x/" + ("SKILL.md" if ptype == "skill" else "README.md") + ")", (self.root / f"factory/{ptype}s.md").read_text())
            self.assertEqual(self.checks(), self.base0, (ptype, self.checks()))
            self.assertEqual(self.run_f("create", ptype, "zebra-x", "--purpose", "x", "--complexity", cx)[0], 1)  # a second create refuses
        self.assertTrue((self.root / "factory/skills/zebra-x/references/README.md").is_file()); self.assertTrue((self.root / "factory/agents/zebra-x/zebra-x.md").is_file())
        self.assertIn("Skill: Zebra X", (self.root / "factory/skills/zebra-x/SKILL.md").read_text())

    def test_create_refusals_and_dry_run_write_nothing(self):
        before = (self.root / "factory/scripts.md").read_text()
        for args in (("script", "Bad_Name", "--purpose", "x", "--complexity", "Regex"), ("script", "ok-name", "--purpose", "x", "--complexity", "Impossible"), ("script", "hygiene", "--purpose", "x", "--complexity", "Regex")):
            self.assertEqual(self.run_f("create", *args)[0], 1, args)
        code, out = self.run_f("--dry-run", "create", "script", "ghost-x", "--purpose", "x", "--complexity", "Regex")
        self.assertEqual(code, 0); self.assertIn("would create", out); self.assertFalse((self.root / "factory/scripts/ghost-x").exists())
        self.assertEqual(before, (self.root / "factory/scripts.md").read_text()); self.assertIsNone(self.row("script", "ghost-x"))

    def test_touch_and_evidence(self):
        self.run_f("create", "script", "zebra-x", "--purpose", "Count stripes.", "--complexity", "Regex")
        rd = self.root / "factory/scripts/zebra-x/README.md"; s = rd.read_text().replace("Script modified: ", "Script modified: 2000-01-01T00:00:00-00:00 ", 1); rd.write_text(s)
        self.assertEqual(self.run_f("touch", "script", "zebra-x")[0], 0); self.assertNotIn("2000-01-01", rd.read_text())
        self.assertIn("no modified timestamp", self.run_f("touch", "skill", "praxis-flow-act")[1])
        before = rd.read_text(); r = self.run_f("evidence", "script", "zebra-x", "Plan P: Helpful."); self.assertEqual(r[0], 0)
        self.assertIn("evidence for the commit message: script zebra-x: Plan P: Helpful.", r[1]); self.assertEqual(before, rd.read_text())
        sk = self.root / "factory/skills/praxis-refine-skill/SKILL.md"; before = sk.read_text()
        self.assertEqual(self.run_f("evidence", "skill", "praxis-refine-skill", "Plan Q: Accurate.")[0], 0); self.assertEqual(before, sk.read_text())
        pat = "promote-a-factory-product"; pf = self.root / f"factory/patterns/{pat}.md"; before = pf.read_text()
        self.assertEqual(self.run_f("evidence", "pattern", pat, "Plan R: Helpful.")[0], 0); self.assertEqual(before, pf.read_text())
        self.assertNotEqual(self.run_f("evidence", "script", "ghost-x", "x")[0], 0)
        self.assertEqual(self.checks()["hygiene"], self.base0["hygiene"])

    def test_rename_moves_files_entry_row_and_references(self):
        self.run_f("create", "script", "zebra-x", "--purpose", "Count stripes.", "--complexity", "Regex")
        ref = self.root / "factory/skills/praxis-refine-skill/SKILL.md"; ref.write_text(ref.read_text() + "\nUses `zebra-x` and not zebra-xy.\n")
        code, out = self.run_f("rename", "script", "zebra-x", "okapi-y"); self.assertEqual(code, 0, out)
        self.assertFalse((self.root / "factory/scripts/zebra-x").exists()); self.assertTrue((self.root / "factory/scripts/okapi-y/README.md").is_file())
        self.assertIn("# Script: okapi-y", (self.root / "factory/scripts/okapi-y/README.md").read_text())
        self.assertIsNone(self.row("script", "zebra-x")); self.assertEqual(self.row("script", "okapi-y")["source"], ".praxis/factory/scripts/okapi-y")
        self.assertIn("[okapi-y](scripts/okapi-y/README.md)", (self.root / "factory/scripts.md").read_text())
        t = ref.read_text(); self.assertIn("Uses `okapi-y` and not zebra-xy.", t)
        self.assertEqual(self.checks()["hygiene"], self.base0["hygiene"])
        self.assertEqual(self.run_f("rename", "script", "okapi-y", "hygiene")[0], 1)  # the new name exists
        self.run_f("create", "skill", "zebra-s", "--purpose", "x", "--complexity", "Qualitative")
        self.assertEqual(self.run_f("rename", "skill", "zebra-s", "okapi-s")[0], 0)
        self.assertIn("name: okapi-s", (self.root / "factory/skills/okapi-s/SKILL.md").read_text()); self.assertEqual(self.checks(), self.base0)
        self.run_f("create", "skill", "zebra-i", "--purpose", "x", "--complexity", "Qualitative"); self.assertEqual(self.run_f("install", "skill", "zebra-i")[0], 0)
        code, out = self.run_f("rename", "skill", "zebra-i", "okapi-i"); self.assertEqual(code, 1); self.assertIn("installed", out)

    def test_remove_refuses_while_named_then_deletes_files_entry_and_row(self):
        self.run_f("create", "script", "zebra-x", "--purpose", "Count stripes.", "--complexity", "Regex")
        ref = self.root / "factory/skills/praxis-refine-skill/SKILL.md"; ref.write_text(ref.read_text() + "\nRuns `zebra-x`.\n")
        code, out = self.run_f("remove", "script", "zebra-x"); self.assertEqual(code, 1)
        self.assertIn("praxis-refine-skill/SKILL.md", out); self.assertTrue((self.root / "factory/scripts/zebra-x").is_dir()); self.assertIsNotNone(self.row("script", "zebra-x"))
        ref.write_text(ref.read_text().replace("\nRuns `zebra-x`.\n", ""))
        self.assertEqual(self.run_f("--dry-run", "remove", "script", "zebra-x")[0], 0); self.assertTrue((self.root / "factory/scripts/zebra-x").is_dir())
        code, out = self.run_f("remove", "script", "zebra-x"); self.assertEqual(code, 0, out)
        self.assertFalse((self.root / "factory/scripts/zebra-x").exists()); self.assertIsNone(self.row("script", "zebra-x"))
        self.assertNotIn("zebra-x", (self.root / "factory/scripts.md").read_text()); self.assertEqual(self.checks()["hygiene"], self.base0["hygiene"])
        self.assertEqual(self.run_f("remove", "script", "zebra-x")[0], 1)  # already gone
        self.run_f("create", "skill", "zebra-i", "--purpose", "x", "--complexity", "Qualitative"); self.assertEqual(self.run_f("install", "skill", "zebra-i")[0], 0)
        code, out = self.run_f("remove", "skill", "zebra-i"); self.assertEqual(code, 1); self.assertIn("installed", out)
        self.run_f("create", "script", "zebra-y", "--purpose", "x", "--complexity", "Regex"); ref.write_text(ref.read_text() + "\nRuns `zebra-y`.\n")
        self.assertEqual(self.run_f("remove", "script", "zebra-y", "--force")[0], 0); self.assertFalse((self.root / "factory/scripts/zebra-y").exists())

    def test_register_and_unregister_a_hook_and_a_tool_in_the_settings_file(self):
        import json
        sf = self.ws / ".claude/settings.json"; sf.parent.mkdir(exist_ok=True)
        sf.write_text(json.dumps({"permissions": {"allow": ["Bash(ls)"]}, "hooks": {"PreToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "other.sh"}]}]}}))
        hook = {"event": "PreToolUse", "matcher": "Bash", "command": "python3 -I .praxis/factory/scripts/pre-commit-checks/pre-commit-checks.py"}
        for ptype, reg in (("hook", hook), ("tool", {"server": {"command": "npx", "args": ["x-server"]}})):
            self.run_f("create", ptype, "zebra-x", "--purpose", "Count.", "--complexity", "Regex")
            rd = self.root / f"factory/{ptype}s/zebra-x/README.md"
            self.assertEqual(self.run_f("register", ptype, "zebra-x")[0], 1)  # no Registration section yet
            rd.write_text(rd.read_text().replace("## Domain Alignment", "## Registration\n\n```json\n" + json.dumps(reg) + "\n```\n\n## Domain Alignment"))
            code, out = self.run_f("register", ptype, "zebra-x"); self.assertEqual(code, 0, out)
            self.assertEqual(self.row(ptype, "zebra-x")["install"], ".claude/settings.json")
            self.assertEqual(self.run_f("register", ptype, "zebra-x")[0], 0)  # twice: the same file
            self.assertEqual(self.run_f("remove", ptype, "zebra-x")[0], 1)  # registered: refused
        cfg = json.loads(sf.read_text())
        self.assertEqual(cfg["permissions"], {"allow": ["Bash(ls)"]}); self.assertEqual(len(cfg["hooks"]["PreToolUse"]), 2)
        self.assertEqual(cfg["hooks"]["PreToolUse"][1], {"matcher": "Bash", "hooks": [{"type": "command", "command": hook["command"]}]})
        self.assertEqual(cfg["mcpServers"], {"zebra-x": {"command": "npx", "args": ["x-server"]}})
        self.assertEqual(self.checks()["hygiene"], self.base0["hygiene"])
        for ptype in ("hook", "tool"): self.assertEqual(self.run_f("unregister", ptype, "zebra-x")[0], 0); self.assertEqual(self.row(ptype, "zebra-x")["install"], "")
        self.assertEqual(json.loads(sf.read_text()), {"permissions": {"allow": ["Bash(ls)"]}, "hooks": {"PreToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "other.sh"}]}]}})  # only its own entries went
        with self.assertRaises(SystemExit): self.run_f("register", "skill", "praxis-flow-act")  # only a hook or a tool is registered
        self.assertEqual(self.run_f("--dry-run", "register", "tool", "zebra-x")[0], 0); self.assertNotIn("mcpServers", json.loads(sf.read_text()))

    def test_install_and_uninstall_an_agent_and_a_skill_write_the_row_and_the_list(self):
        self.run_f("create", "agent", "zebra-a", "--purpose", "Count.", "--complexity", "Qualitative"); self.run_f("create", "skill", "zebra-s", "--purpose", "Count.", "--complexity", "Qualitative")
        code, out = self.run_f("install", "agent", "zebra-a"); self.assertEqual(code, 0, out)
        self.assertTrue((self.ws / ".claude/agents/zebra-a.md").is_file()); self.assertTrue((self.root / "factory/agents/zebra-a/zebra-a.md").is_symlink())
        self.assertEqual(self.row("agent", "zebra-a")["install"], ".claude/agents/zebra-a.md")
        code, out = self.run_f("install", "skill", "zebra-s"); self.assertEqual(code, 0, out)
        self.assertEqual(self.row("skill", "zebra-s")["install"], ".claude/skills/zebra-s"); self.assertIn("](../../.claude/skills/zebra-s/SKILL.md)", (self.root / "factory/skills.md").read_text())
        self.assertEqual(self.checks(), self.base0)
        self.assertEqual(self.run_f("remove", "skill", "zebra-s")[0], 1)  # installed: refused
        self.assertEqual(self.run_f("uninstall", "skill", "zebra-s")[0], 0); self.assertEqual(self.row("skill", "zebra-s")["install"], ""); self.assertIn("](skills/zebra-s/SKILL.md)", (self.root / "factory/skills.md").read_text())
        self.assertEqual(self.run_f("uninstall", "agent", "zebra-a")[0], 0); self.assertFalse((self.ws / ".claude/agents/zebra-a.md").exists())


if __name__ == "__main__":
    unittest.main()
