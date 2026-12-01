"""Tests for termcheck.py: a clean tree has no findings; a use, a quotation and a record are told apart. Run: python3 -I test_termcheck.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(text, installed=False):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / ".praxis"; root.mkdir()
        if installed:  # the text is in an installed skill, which has left factory/ for the project's .claude/skills/
            (Path(d) / ".claude/skills/praxis-x").mkdir(parents=True); (Path(d) / ".claude/skills/praxis-x/SKILL.md").write_text(text); text = "# Item\n"
        (root / "glossary.md").write_text("# Glossary\n\n## Strict Definitions\n\n### Factory\n\nThe products.\n")
        (root / "README.md").write_text("* **Factory**: also defined here.\n")
        (root / "item.md").write_text(text)
        r = subprocess.run([sys.executable, "-I", str(HERE / "termcheck.py"), "--root", str(root), "--no-memory", "--definitions"], capture_output=True, text=True)
        return r.returncode, r.stdout


def main():
    code, out = run("# Item\n\nThe factory holds products.\n")
    assert code == 0 and "Findings: 0" in out and "definition 'Factory': also" in out, out
    code, out = run("# Item\n\nPut it in the incubator.\n")
    assert code == 1 and "USE 'incubator'" in out, out
    code, out = run('# Item\n\nThe owner said "keep the incubator".\n')
    assert code == 0 and "Quoted (not counted): 1" in out, out
    code, out = run("# Item\n\n## Origin\n\nOnce `praxis-discern`, in the incubator.\n")
    assert code == 0 and "records (not counted): 2" in out, out
    code, out = run("# Item\n\nSee `.praxis/factory/skills/praxis-flow-plan/` and praxis-plan.\n")
    assert code == 1 and out.count("USE") == 1 and "'praxis-plan'" in out, out
    code, out = run("# Skill\n\nPut it in the incubator.\n", installed=True)
    assert code == 1 and "USE 'incubator'" in out and ".claude/skills/praxis-x/SKILL.md" in out, out  # an installed skill is read
    code, out = run("# Item\n\nReturn and finish Anticipate and Act for them first.\n")
    assert code == 1 and "USE 'finish Anticipate'" in out, out  # the phase named Anticipate is retired (2026-11-30)
    print("ok: clean, use, quotation, record, a current name beside a retired one, an installed skill, and the retired phase wording")


if __name__ == "__main__":
    main()
