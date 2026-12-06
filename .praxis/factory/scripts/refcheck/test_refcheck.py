"""Tests for refcheck.py: a clean tree has no findings; each planted defect is found. Run: python3 -I test_refcheck.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build(d, extra=""):
    outer = Path(d); root = outer / ".praxis"
    (root / "factory/skills/praxis-b").mkdir(parents=True)
    (root / "factory/skills/praxis-b/SKILL.md").write_text("# B\n\n## Origin\n\nOnce `praxis-old` (a record).\n")
    (root / "CLAUDE.md").write_text("Begin with `praxis-a`. See `factory/skills/` and `glossary.md`.\n")
    (root / "glossary.md").write_text("# Glossary\n")
    (outer / "CLAUDE.md").write_text("Modules: `llm/` and `pipeline/runner.py` (module-relative, skipped).\n")
    (outer / ".claude/skills").mkdir(parents=True)
    install(root, outer, "praxis-a", "# A\n\nCalls `praxis-b`? No: only `.praxis/factory/skills/praxis-a/SKILL.md`.\n" + extra)
    return root


def install(root, outer, name, text="# X\n", listed=True):
    """A skill as the install process leaves it: its files in .claude/skills/, its row in the table holding the install path."""
    (outer / ".claude/skills" / name).mkdir()
    if text:
        (outer / ".claude/skills" / name / "SKILL.md").write_text(text)
    if listed:
        y = root / "tracking/confidence/skills.csv"; y.parent.mkdir(parents=True, exist_ok=True)
        y.write_text((y.read_text() if y.exists() else "skill,confidence,lifecycle,source,install\n") + f"{name},Low,Unstable,.praxis/factory/skills/{name},.claude/skills/{name}\n")


def run(root, *args):
    r = subprocess.run([sys.executable, "-I", str(HERE / "refcheck.py"), "--root", str(root), "--no-memory", *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def main():
    with tempfile.TemporaryDirectory() as d:
        code, out = run(build(d))
        assert "is named by praxis-a but not installed" in out and code == 1, out  # praxis-b is named by the installed praxis-a
        assert "Records (not counted): 1" in out, out
    with tempfile.TemporaryDirectory() as d:  # an uninstalled skill named by its path is not "not installed"
        Path(d, ".praxis/factory/skills/praxis-c").mkdir(parents=True)
        Path(d, ".praxis/factory/skills/praxis-c/SKILL.md").write_text("# C\n")
        code, out = run(build(d, "Runs `.praxis/factory/skills/praxis-c/SKILL.md` by path.\n"))
        assert "`praxis-c` is named" not in out and "is named by praxis-a but not installed" in out, out
    with tempfile.TemporaryDirectory() as d:  # the harness settings files may not exist: a registration makes them
        code, out = run(build(d, "A hook goes in `.claude/settings.json`, not `.claude/settings.local.json`; but `.claude/settings.other.json` is missing.\n"))
        assert "`.claude/settings.json` does not exist" not in out and "`.claude/settings.local.json` does not exist" not in out and "`.claude/settings.other.json` does not exist" in out, out
    cases = {
        "missing path": ("See `.praxis/incubator/x.md`.\n", "path `.praxis/incubator/x.md` does not exist"),
        "missing skill": ("Then `praxis-gone`.\n", "skill `praxis-gone` does not exist"),
        "bare md": ("Read `nothing.md`.\n", "path `nothing.md` does not exist"),
    }
    for name, (extra, want) in cases.items():
        with tempfile.TemporaryDirectory() as d:
            code, out = run(build(d, extra))
            assert code == 1 and want in out, f"{name}: {out}"
    with tempfile.TemporaryDirectory() as d:
        root = build(d); install(root, Path(d), "praxis-b", "# B\n"); install(root, Path(d), "praxis-gone", "", listed=False)
        install(root, Path(d), "praxis-stray", "# S\n", listed=False)  # installed, but its row has no install
        os.symlink("../../.praxis/factory/skills/praxis-a", Path(d) / ".claude/skills/praxis-c")
        install(root, Path(d), "praxis-d", "# D\n")  # an installed skill with the symlink at its factory path: both are fine
        os.symlink("../../../.claude/skills/praxis-d", root / "factory/skills/praxis-d")
        code, out = run(root)
        assert "praxis-gone: no SKILL.md in it" in out and "praxis-c: a symlink" in out and "not installed" not in out.replace("but not installed", ""), out
        assert "praxis-stray: installed, but its row in .praxis/tracking/confidence/skills.csv has no install" in out and "praxis-d" not in out, out
    with tempfile.TemporaryDirectory() as d:  # template and Claude branch names are not missing paths
        code, out = run(build(d, "Topic `feature/one`, `feature/two`; and `gone/away.md`, `spec/compose`.\n"))
        assert "path `gone/away.md` does not exist" in out and "path `spec/compose` does not exist" in out, out
        for name in ("feature/one", "feature/two"):
            assert f"`{name}`" not in out, (name, out)
    with tempfile.TemporaryDirectory() as d:  # an installed agent's definition is checked like the rest of .praxis, not skipped as an outside file
        root = build(d); (Path(d) / ".claude/agents").mkdir(); (Path(d) / ".claude/agents/rev.md").write_text("Reads `incubator/x.md` and `.praxis/glossary.md`.\n")
        code, out = run(root)
        assert "rev.md:1: path `incubator/x.md` does not exist" in out and "glossary.md" not in out.replace("CLAUDE", ""), out
    with tempfile.TemporaryDirectory() as d:  # an MCP method name is not a missing path; a look-alike is
        code, out = run(build(d, "A client sends `tools/call` and `resources/read`; not `tools/gone.md`, `tools/callx` or `tool/call`.\n"))
        assert "`tools/call`" not in out and "`resources/read`" not in out, out
        for name in ("tools/gone.md", "tools/callx", "tool/call"):
            assert f"path `{name}` does not exist" in out, (name, out)
    print(f"ok: uninstalled callee, records, {len(cases)} planted references in an installed skill, an installed skill with no SKILL.md or no entry, a symlink, an installed skill with the symlink at its factory path, an installed agent's paths, and branch names")


if __name__ == "__main__":
    main()
