"""Tests for install.py on a temporary project. Run: python3 -I test_install.py"""
import importlib.util, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_HEAD = "skill,model,effort,complexity,confidence,lifecycle,source,install,current-plan-count,total-plan-count,version\n"
AGENT_HEAD = "agent,model,effort,confidence,lifecycle,source,install,current-plan-count,total-plan-count,version\n"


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
        self.rows({"praxis-flow-x": ("Low", "Unstable", ""), "praxis-y": ("Low", "Unstable", "")})

    def tearDown(self):
        self.t.cleanup()

    def rows(self, d):
        (self.root / "tracking/confidence/skills.csv").write_text(SKILL_HEAD + "".join(
            f"{n},,,Qualitative,{c},{l},.praxis/factory/skills/{n},{'.claude/skills/' + n if i else ''},0,0,1\n" for n, (c, l, i) in d.items()))

    def run_i(self, *a):
        r = subprocess.run([sys.executable, "-I", str(HERE / "install.py"), "--root", str(self.root), *a], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def symlinks(self):
        return sorted(str(p.relative_to(self.ws)) for p in self.ws.rglob("*") if p.is_symlink())

    def test_install_and_uninstall_move_and_link(self):
        self.assertEqual(self.run_i()[0], 0)
        code, out = self.run_i("install", "praxis-y"); self.assertEqual(code, 0, out)
        src, dst = self.root / "factory/skills/praxis-y", self.ws / ".claude/skills/praxis-y"
        self.assertTrue(src.is_symlink()); self.assertEqual(os.readlink(src), "../../../.claude/skills/praxis-y")  # a relative link
        self.assertEqual(self.symlinks(), [".praxis/factory/skills/praxis-y"])
        self.assertTrue((dst / "references/README.md").is_file()); self.assertEqual((src / "SKILL.md").read_text(), "---\nname: praxis-y\n---\n")  # resolves
        out = self.run_i()[1]  # the row is promote.py's to write
        self.assertIn(".praxis/factory/skills/praxis-y is a symlink, but skills.csv has no install for praxis-y", out)
        self.assertIn(".claude/skills/praxis-y: installed, but its row in tracking/confidence/skills.csv has no install", out)
        self.rows({"praxis-flow-x": ("Low", "Unstable", ""), "praxis-y": ("Low", "Unstable", "x")})
        self.assertEqual(self.run_i()[0], 1)  # Installed and Unstable is a finding, the rest is clean
        self.assertNotIn("symlink", self.run_i()[1]); self.assertEqual(self.run_i("install", "praxis-y")[0], 1)  # already installed
        code, out = self.run_i("uninstall", "praxis-y"); self.assertEqual(code, 0, out)
        self.assertTrue((src / "SKILL.md").is_file() and not src.is_symlink()); self.assertFalse(dst.exists()); self.assertEqual(self.symlinks(), [])
        self.assertEqual(self.run_i("uninstall", "praxis-y")[0], 1)  # not installed

    def test_install_and_uninstall_point_the_list_entry_at_the_files(self):
        lst = self.root / "factory/skills.md"; lst.write_text("# Skills\n\n* [praxis-y](skills/praxis-y/SKILL.md): y\n* [praxis-flow-x](skills/praxis-flow-x/SKILL.md): x\n")
        self.assertEqual(self.run_i("install", "praxis-y")[0], 0)
        self.assertEqual(lst.read_text(), "# Skills\n\n* [praxis-y](../../.claude/skills/praxis-y/SKILL.md): y\n* [praxis-flow-x](skills/praxis-flow-x/SKILL.md): x\n")
        self.assertTrue((lst.parent / "../../.claude/skills/praxis-y/SKILL.md").resolve().is_file())  # the link resolves from the list file, through no symlink
        self.assertEqual(self.run_i("uninstall", "praxis-y")[0], 0)
        self.assertIn("* [praxis-y](skills/praxis-y/SKILL.md): y", lst.read_text())

    def test_skill_files_and_layout_path_cover_installed_skills(self):
        m = load(); self.run_i("install", "praxis-y")
        files = m.skill_files(self.root)
        self.assertEqual(sorted(files), ["praxis-flow-x", "praxis-y"]); self.assertEqual(files["praxis-y"], self.ws / ".claude/skills/praxis-y/SKILL.md")
        self.assertEqual(m.layout_path(self.root, files["praxis-y"]), Path("factory/skills/praxis-y/SKILL.md"))
        self.assertEqual(m.layout_path(self.root, files["praxis-flow-x"]), Path("factory/skills/praxis-flow-x/SKILL.md"))

    def test_installed_path_and_load_installs_read_the_table(self):
        m = load()
        self.rows({"praxis-flow-x": ("Low", "Unstable", ""), "praxis-y": ("Low", "Unstable", "x")})
        self.assertEqual(m.load_installs(self.root), {"skills": {"praxis-y": ".claude/skills/praxis-y"}, "agents": {}})
        self.assertEqual(m.installed_path(self.root, self.ws, "skill", "praxis-y"), self.ws / ".claude/skills/praxis-y")
        self.assertEqual(m.installed_path(self.root, self.ws, "skill", "praxis-flow-x"), self.root / "factory/skills/praxis-flow-x")
        self.assertEqual(m.source_of(self.root, self.ws, "skill", "praxis-y"), ".praxis/factory/skills/praxis-y")
        self.assertEqual(m.install_of(self.root, self.ws, "skill", "praxis-y"), ".claude/skills/praxis-y")

    def test_install_replaces_an_identical_copy_and_refuses_a_different_one(self):
        dst = self.ws / ".claude/skills/praxis-y"; (dst / "references").mkdir(parents=True)
        (dst / "SKILL.md").write_text("---\nname: praxis-y\n---\n"); (dst / "references/README.md").write_text("# References\n")
        self.assertEqual(self.run_i("install", "praxis-y")[0], 0)
        self.run_i("uninstall", "praxis-y"); (dst / "references").mkdir(parents=True); (dst / "SKILL.md").write_text("other\n")
        code, out = self.run_i("install", "praxis-y"); self.assertEqual(code, 1); self.assertIn("differs", out)
        self.assertTrue((self.root / "factory/skills/praxis-y/SKILL.md").is_file()); self.assertFalse((self.root / "factory/skills/praxis-y").is_symlink())  # nothing moved

    def test_thresholds_priority_and_strays(self):
        self.rows({"praxis-flow-x": ("Medium", "Unstable", ""), "praxis-y": ("Medium", "Unstable", "")})
        out = self.run_i()[1]
        self.assertIn("praxis-flow-x is at Medium, at or above its install threshold (Medium)", out); self.assertNotIn("praxis-y is at", out)
        self.run_i("install", "praxis-flow-x"); self.run_i("install", "praxis-y")
        self.rows({"praxis-flow-x": ("Medium", "Unstable", "x"), "praxis-y": ("Medium", "Unstable", "x")})
        out = self.run_i()[1]
        self.assertIn("praxis-flow-x is Installed and Unstable: a priority", out); self.assertNotIn("uninstall it", out)  # Medium keeps it installed
        self.rows({"praxis-flow-x": ("High", "Stable", "x"), "praxis-y": ("Low", "Retired", "x")})
        out = self.run_i()[1]
        self.assertIn("praxis-y is Retired at Low: uninstall it", out); self.assertNotIn("praxis-flow-x", out)
        (self.ws / ".claude/skills/stray").mkdir()
        self.assertIn(".claude/skills/stray: installed, but its row in tracking/confidence/skills.csv has no install", self.run_i()[1])

    def test_a_wrong_source_install_or_copy_is_found(self):
        self.run_i("install", "praxis-y")
        self.rows({"praxis-flow-x": ("Low", "Unstable", ""), "praxis-y": ("Low", "Unstable", "x")})
        p = self.root / "tracking/confidence/skills.csv"; text = p.read_text()
        p.write_text(text.replace("praxis-flow-x,,,Qualitative,Low,Unstable,.praxis/factory/skills/praxis-flow-x,", "praxis-flow-x,,,Qualitative,Low,Unstable,.praxis/factory/skills/,"))
        self.assertIn("praxis-flow-x: source is '.praxis/factory/skills/', not '.praxis/factory/skills/praxis-flow-x'", self.run_i()[1])
        p.write_text(text.replace(",.claude/skills/praxis-y,", ",.claude/skills/other,"))
        self.assertIn("praxis-y: install is '.claude/skills/other', not empty or '.claude/skills/praxis-y'", self.run_i()[1])
        p.write_text(text)
        link = self.root / "factory/skills/praxis-y"; os.unlink(link); link.mkdir(); (link / "SKILL.md").write_text("again\n")  # a real copy where the link should be
        self.assertIn("has install .claude/skills/praxis-y, but .praxis/factory/skills/praxis-y is also a real copy: remove the wrong one", self.run_i()[1])
        self.assertEqual(self.run_i("uninstall", "praxis-y")[0], 1)  # refuses: not a symlink
        shutil.rmtree(link); shutil.rmtree(self.ws / ".claude/skills/praxis-y")
        self.assertIn("has install .claude/skills/praxis-y, but .praxis/factory/skills/praxis-y is missing: it should be a symlink to it", self.run_i()[1])
        link.symlink_to("../../../.claude/skills/praxis-y")  # a link to nothing
        self.assertIn("has install .claude/skills/praxis-y, which does not exist", self.run_i()[1])

    def agent(self, name, row):
        d = self.root / "factory/agents" / name; d.mkdir(parents=True)
        (d / f"{name}.md").write_text(f"---\nname: {name}\nmodel: haiku\n---\nprompt\n"); (d / "README.md").write_text("# Agent\n")
        self.agent_row(name, row)

    def agent_row(self, name, row):
        inst = f".claude/agents/{name}.md" if row[2] else ""
        (self.root / "tracking/confidence/agents.csv").write_text(AGENT_HEAD + f"{name},haiku,medium,{row[0]},{row[1]},.praxis/factory/agents/{name},{inst},0,0,1\n")

    def test_agents_install_from_low_and_uninstall(self):
        self.agent("review-x", ("Low", "Unstable", ""))
        self.assertIn("review-x is at Low, at or above its install threshold (Low): install it", self.run_i()[1])
        code, out = self.run_i("install", "review-x"); self.assertEqual(code, 0, out)
        src, dst = self.root / "factory/agents/review-x/review-x.md", self.ws / ".claude/agents/review-x.md"
        self.assertTrue(src.is_symlink()); self.assertEqual(os.readlink(src), "../../../../.claude/agents/review-x.md")
        self.assertTrue(dst.is_file()); self.assertTrue((self.root / "factory/agents/review-x/README.md").is_file())  # the README stays
        self.agent_row("review-x", ("Low", "Unstable", "x"))
        out = self.run_i()[1]
        self.assertIn("review-x is Installed and Unstable: a priority", out); self.assertNotIn("uninstall it", out)
        self.agent_row("review-x", ("None", "Unstable", "x"))
        self.assertIn("review-x is Unstable at None: uninstall it", self.run_i()[1])
        code, out = self.run_i("uninstall", "review-x"); self.assertEqual(code, 0, out)
        self.assertTrue(src.is_file() and not src.is_symlink()); self.assertFalse(dst.exists()); self.assertEqual(self.symlinks(), [])
        (self.ws / ".claude/agents/stray.md").write_text("x\n")
        self.assertIn(".claude/agents/stray.md: installed, but its row in tracking/confidence/agents.csv has no install", self.run_i()[1])

    def test_a_symlink_from_the_old_process_is_reported_as_wrong_where_it_stands(self):
        # the old process linked `.claude/skills/NAME` to the factory; now the files live there and the factory holds the link
        src, dst = self.root / "factory/skills/praxis-y", self.ws / ".claude/skills/praxis-y"
        dst.parent.mkdir(parents=True); dst.symlink_to("../../.praxis/factory/skills/praxis-y")
        self.assertEqual(self.run_i("install", "praxis-y")[0], 0)  # the link at the install location is replaced by the files
        self.assertTrue(dst.is_dir() and not dst.is_symlink() and src.is_symlink())


if __name__ == "__main__":
    unittest.main()
