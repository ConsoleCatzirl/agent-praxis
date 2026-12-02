"""Tests for tmplcheck.py's 2026-11-21 extension: domain lists and READMEs, placeholders in headings, heading order. Run: python3 -I test_tmplcheck.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TPL = Path(__file__).resolve().parents[3] / "templates"


def run(files):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d); (root / "templates").mkdir()
        for t in ("domain-list-template.md", "domain-readme-template.md", "skill-template.md"):
            (root / "templates" / t).write_text((TPL / t).read_text())
        for k, v in files.items():
            (root / k).parent.mkdir(parents=True, exist_ok=True); (root / k).write_text(v)
        r = subprocess.run([sys.executable, "-I", str(HERE / "tmplcheck.py"), "--root", str(root)], capture_output=True, text=True)
        return r.returncode, r.stdout


README = "# Rules\n\nx\n\n## Rule Lifecycle\n\nx\n\n## Rule Template\n\nx\n\n## Naming\n\nx\n\n## List of Rules\n\nx\n"
SKILL_HEADS = ["Origin", "Purpose", "When to Use", "How it Works", "Requirements", "Inputs", "Procedure", "Output",
               "Success Criteria", "Domain Alignment", "Related Skills", "Troubleshooting"]


def skill(heads, procedure="1. x\n2. y\n   1. y1\n   2. y2\n      - a note\n3. z\n"):
    body = lambda h: procedure if h == "Procedure" else "x\n"
    return "---\nname: praxis-x\ndescription: x\nconfidence: Low\n---\n\n# Skill: x\n\n" + "".join(f"## {h}\n\n{body(h)}\n" for h in heads)


def main():
    code, out = run({"domains/rules.md": "# List of Rules\n\n- [A](x)\n", "domains/rules/README.md": README,
                     "factory/skills/praxis-x/SKILL.md": skill(SKILL_HEADS)})
    assert code == 0, out
    code, out = run({"domains/rules.md": "# Rules\n\n## List of Rules\n\n- [A](x)\n"})
    assert code == 1 and "title '# Rules' does not match" in out and "extra heading '## List of Rules'" in out, out
    code, out = run({"domains/rules/README.md": README.replace("## Rule Template", "## Templates")})
    assert code == 1 and "missing heading '## [ Domain ] Template'" in out, out
    swapped = SKILL_HEADS[:]; swapped[1], swapped[3] = swapped[3], swapped[1]
    code, out = run({"factory/skills/praxis-x/SKILL.md": skill(swapped)})
    assert code == 1 and "not in the template's order" in out, out
    for bad, why in (("1. a\n3. b\n", "step 3 where 2 is expected"), ("1. a\n1. b\n", "step 1 where 2 is expected"),
                     ("1. a\nSome prose.\n", "text outside the ordered list"), ("1. a\n  1. b\n  3. c\n", "step 3 where 2"),
                     ("Prose only.\n", "no numbered step"), ("1. a\n```\nx\n```\n", "code block outside a step")):
        code, out = run({"factory/skills/praxis-x/SKILL.md": skill(SKILL_HEADS, bad)})
        assert code == 1 and why in out, (bad, out)
    with tempfile.TemporaryDirectory() as d:  # an installed skill: its files in .claude/skills, nothing in .praxis (or a symlink, from the old process)
        ws = Path(d); root = ws / ".praxis"; (root / "templates").mkdir(parents=True)
        (root / "templates/skill-template.md").write_text((TPL / "skill-template.md").read_text())
        inst = ws / ".claude/skills/praxis-x"; inst.mkdir(parents=True); (inst / "SKILL.md").write_text(skill(SKILL_HEADS))
        (root / "factory/skills").mkdir(parents=True)
        def tm(*given):
            r = subprocess.run([sys.executable, "-I", str(HERE / "tmplcheck.py"), "--root", str(root), *given], capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr
        assert tm(str(inst / "SKILL.md")) == (0, "Findings: 0\n"), tm(str(inst / "SKILL.md"))  # by its path
        assert tm() == (0, "Findings: 0\n"), tm()  # found without a path: the installed skill is checked
        (inst / "SKILL.md").write_text(skill(SKILL_HEADS, "1. a\n3. b\n"))
        code, out = tm(); assert code == 1 and "factory/skills/praxis-x/SKILL.md: " in out and "Findings: 1" in out, out  # named by its layout path
        (root / "factory/skills/praxis-x").symlink_to("../../../.claude/skills/praxis-x")  # the old process: counted once
        code, out = tm(); assert code == 1 and "Findings: 1" in out, out
    print("ok: domain list and README, placeholder headings, heading order, skill Procedure as one ordered list, an installed skill found by path and without one, and an old symlink counted once")



if __name__ == "__main__":
    main()
