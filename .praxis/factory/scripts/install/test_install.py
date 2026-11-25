"""Tests for install.py on a temporary workspace. Run: python3 -I test_install.py"""
import importlib.util, os, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_HEAD = "skill,model,effort,complexity,confidence,lifecycle,installed,current-plan-count,total-plan-count,revision-count\n"
AGENT_HEAD = "agent,model,effort,confidence,lifecycle,installed,current-plan-count,total-plan-count,version\n"


def load():
    spec = importlib.util.spec_from_file_location("install", HERE / "install.py"); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.ws = Path(self.t.name); self.root = self.ws / ".praxis"
        for n in ("praxis-flow-x", "praxis-y"):
            d = self.root / "factory/skills" / n; (d / "references").mkdir(parents=True)
            (d / "SKILL.md").write_text(f"---\nname: {n}\n---\n"); (d / "references/README.md").write_text("# References\n")
        (self.root / "tracking/confidence").mkdir(parents=True)
        self.rows({"praxis-flow-x": ("Low", "Unstable", "Uninstalled"), "praxis-y": ("Low", "Unstable", "Uninstalled")})

    def tearDown(self):
        self.t.cleanup()

    def rows(self, d):
        (self.root / "tracking/confidence/skills.csv").write_text(SKILL_HEAD + "".join(f"{n},,,Qualitative,{c},{l},{i},0,0,1\n" for n, (c, l, i) in d.items()))

    def run_i(self, *a):
        r = subprocess.run([sys.executable, "-I", str(HERE / "install.py"), "--root", str(self.root), *a], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def symlinks(self):
        return [p for p in self.ws.rglob("*") if p.is_symlink()]

    def yaml(self):
        return (self.root / "factory/installs.yaml").read_text()

    def test_install_and_uninstall_move_and_record(self):
        self.assertEqual(self.run_i()[0], 0)
        code, out = self.run_i("install", "praxis-y"); self.assertEqual(code, 0, out)
        src, dst = self.root / "factory/skills/praxis-y", self.ws / ".claude/skills/praxis-y"
        self.assertFalse(src.exists() or src.is_symlink()); self.assertEqual(self.symlinks(), [])  # moved, nothing left behind
        self.assertTrue((dst / "references/README.md").is_file()); self.assertEqual((dst / "SKILL.md").read_text(), "---\nname: praxis-y\n---\n")
        self.assertIn("skills:\n  praxis-y: .claude/skills/praxis-y\nagents:\n", self.yaml())
        self.assertIn("is Uninstalled, but installs.yaml lists it", self.run_i()[1])  # the row is promote.py's to write
        self.assertEqual(self.run_i("install", "praxis-y")[0], 1)  # already installed
        code, out = self.run_i("uninstall", "praxis-y"); self.assertEqual(code, 0, out)
        self.assertTrue((src / "SKILL.md").is_file()); self.assertFalse(dst.exists()); self.assertEqual(self.symlinks(), [])
        self.assertNotIn("praxis-y", self.yaml()); self.assertEqual(self.run_i("uninstall", "praxis-y")[0], 1)

    def test_skill_files_and_layout_path_cover_installed_skills(self):
        m = load(); self.run_i("install", "praxis-y")
        files = m.skill_files(self.root)
        self.assertEqual(sorted(files), ["praxis-flow-x", "praxis-y"]); self.assertEqual(files["praxis-y"], self.ws / ".claude/skills/praxis-y/SKILL.md")
        self.assertEqual(m.layout_path(self.root, files["praxis-y"]), Path("factory/skills/praxis-y/SKILL.md"))
        self.assertEqual(m.layout_path(self.root, files["praxis-flow-x"]), Path("factory/skills/praxis-flow-x/SKILL.md"))

    def test_entries_are_sorted(self):
        self.run_i("install", "praxis-y"); self.run_i("install", "praxis-flow-x")
        self.assertIn("  praxis-flow-x: .claude/skills/praxis-flow-x\n  praxis-y: .claude/skills/praxis-y\n", self.yaml())
        self.assertEqual(load().installed_path(self.root, self.ws, "skill", "praxis-y"), self.ws / ".claude/skills/praxis-y")
        self.run_i("uninstall", "praxis-y")
        self.assertEqual(load().installed_path(self.root, self.ws, "skill", "praxis-y"), self.root / "factory/skills/praxis-y")

    def test_install_replaces_an_identical_copy_and_refuses_a_different_one(self):
        dst = self.ws / ".claude/skills/praxis-y"; (dst / "references").mkdir(parents=True)
        (dst / "SKILL.md").write_text("---\nname: praxis-y\n---\n"); (dst / "references/README.md").write_text("# References\n")
        self.assertEqual(self.run_i("install", "praxis-y")[0], 0)
        self.run_i("uninstall", "praxis-y"); (dst / "references").mkdir(parents=True); (dst / "SKILL.md").write_text("other\n")
        code, out = self.run_i("install", "praxis-y"); self.assertEqual(code, 1); self.assertIn("differs", out)
        self.assertTrue((self.root / "factory/skills/praxis-y/SKILL.md").is_file())  # nothing moved
        self.assertNotIn("praxis-y", self.yaml())

    def test_a_symlink_from_the_old_process_is_found_and_adopted(self):
        src, dst = self.root / "factory/skills/praxis-y", self.ws / ".claude/skills/praxis-y"
        dst.parent.mkdir(parents=True); os.rename(src, dst); src.symlink_to("../../../.claude/skills/praxis-y")
        self.rows({"praxis-flow-x": ("Low", "Unstable", "Uninstalled"), "praxis-y": ("Low", "Unstable", "Installed")})
        out = self.run_i()[1]
        self.assertIn("factory/skills/praxis-y: a symlink from the old process: run install.py install praxis-y to adopt it", out)
        self.assertNotIn("installed, but", out); self.assertNotIn("but installs.yaml", out)  # reported once, not once per record
        before = (dst / "SKILL.md").read_text()
        code, out = self.run_i("install", "praxis-y"); self.assertEqual(code, 0, out)
        self.assertEqual(self.symlinks(), []); self.assertEqual((dst / "SKILL.md").read_text(), before)
        self.assertIn("  praxis-y: .claude/skills/praxis-y\n", self.yaml()); self.assertNotIn("old process", self.run_i()[1])
        os.rename(dst, self.ws / "elsewhere"); dst.mkdir(); src.symlink_to("../../../.claude/skills/praxis-y")  # a symlink to nothing installed
        self.run_i("uninstall", "praxis-y"); self.assertEqual(self.run_i("install", "praxis-y")[0], 1)

    def test_thresholds_priority_and_strays(self):
        self.rows({"praxis-flow-x": ("Medium", "Unstable", "Uninstalled"), "praxis-y": ("Medium", "Unstable", "Uninstalled")})
        out = self.run_i()[1]
        self.assertIn("praxis-flow-x is at Medium, at or above its install threshold (Medium)", out); self.assertNotIn("praxis-y is at", out)
        self.run_i("install", "praxis-flow-x"); self.run_i("install", "praxis-y")
        self.rows({"praxis-flow-x": ("Medium", "Unstable", "Installed"), "praxis-y": ("Medium", "Unstable", "Installed")})
        out = self.run_i()[1]
        self.assertIn("praxis-flow-x is Installed and Unstable: a priority", out); self.assertNotIn("uninstall it", out)  # Medium keeps it installed
        self.rows({"praxis-flow-x": ("High", "Stable", "Installed"), "praxis-y": ("Low", "Retired", "Installed")})
        out = self.run_i()[1]
        self.assertIn("praxis-y is Retired at Low: uninstall it", out); self.assertNotIn("praxis-flow-x", out)
        (self.ws / ".claude/skills/stray").mkdir()
        self.assertIn(".claude/skills/stray: installed, but factory/installs.yaml does not list it", self.run_i()[1])

    def test_a_missing_or_doubled_entry_is_found(self):
        self.run_i("install", "praxis-y")
        self.rows({"praxis-flow-x": ("Low", "Unstable", "Uninstalled"), "praxis-y": ("Low", "Unstable", "Installed")})
        (self.root / "factory/skills/praxis-y").mkdir(); (self.root / "factory/skills/praxis-y/SKILL.md").write_text("again\n")
        self.assertIn("installs.yaml: praxis-y is also in factory/skills/praxis-y: remove the wrong copy", self.run_i()[1])
        self.assertEqual(self.run_i("uninstall", "praxis-y")[0], 1)  # refuses: two copies
        os.remove(self.root / "factory/skills/praxis-y/SKILL.md"); os.rmdir(self.root / "factory/skills/praxis-y")
        import shutil; shutil.rmtree(self.ws / ".claude/skills/praxis-y")
        self.assertIn("installs.yaml: praxis-y is at .claude/skills/praxis-y, which does not exist", self.run_i()[1])
        (self.root / "factory/installs.yaml").write_text("skills:\nnonsense\n")
        code, out = self.run_i(); self.assertEqual(code, 1); self.assertIn("not a `skills:` or `agents:` section", out)

    def agent(self, name, row):
        d = self.root / "factory/agents" / name; d.mkdir(parents=True)
        (d / f"{name}.md").write_text(f"---\nname: {name}\nmodel: haiku\n---\nprompt\n"); (d / "README.md").write_text("# Agent\n")
        self.agent_row(name, row)

    def agent_row(self, name, row):
        (self.root / "tracking/confidence/agents.csv").write_text(AGENT_HEAD + f"{name},haiku,medium,{row[0]},{row[1]},{row[2]},0,0,1\n")

    def test_agents_install_from_low_and_uninstall(self):
        self.agent("review-x", ("Low", "Unstable", "Uninstalled"))
        self.assertIn("review-x is at Low, at or above its install threshold (Low): install it", self.run_i()[1])
        code, out = self.run_i("install", "review-x"); self.assertEqual(code, 0, out)
        src, dst = self.root / "factory/agents/review-x/review-x.md", self.ws / ".claude/agents/review-x.md"
        self.assertFalse(src.exists() or src.is_symlink()); self.assertEqual(self.symlinks(), [])
        self.assertTrue(dst.is_file()); self.assertTrue((self.root / "factory/agents/review-x/README.md").is_file())  # the README stays
        self.assertIn("agents:\n  review-x: .claude/agents/review-x.md\n", self.yaml())
        self.agent_row("review-x", ("Low", "Unstable", "Installed"))
        out = self.run_i()[1]
        self.assertIn("review-x is Installed and Unstable: a priority", out); self.assertNotIn("uninstall it", out)
        self.agent_row("review-x", ("None", "Unstable", "Installed"))
        self.assertIn("review-x is Unstable at None: uninstall it", self.run_i()[1])
        code, out = self.run_i("uninstall", "review-x"); self.assertEqual(code, 0, out)
        self.assertTrue(src.is_file()); self.assertFalse(dst.exists()); self.assertNotIn("review-x", self.yaml())
        (self.ws / ".claude/agents/stray.md").write_text("x\n")
        self.assertIn(".claude/agents/stray.md: installed, but factory/installs.yaml does not list it", self.run_i()[1])

    def test_an_agent_symlink_from_the_old_process_is_adopted(self):
        self.agent("review-x", ("Low", "Unstable", "Installed"))
        src, dst = self.root / "factory/agents/review-x/review-x.md", self.ws / ".claude/agents/review-x.md"
        dst.parent.mkdir(parents=True); os.rename(src, dst); src.symlink_to("../../../../.claude/agents/review-x.md")
        self.assertIn("a symlink from the old process: run install.py install review-x", self.run_i()[1])
        self.assertEqual(self.run_i("install", "review-x")[0], 0)
        self.assertEqual(self.symlinks(), []); self.assertTrue(dst.is_file()); self.assertIn("  review-x: .claude/agents/review-x.md\n", self.yaml())


if __name__ == "__main__":
    unittest.main()
