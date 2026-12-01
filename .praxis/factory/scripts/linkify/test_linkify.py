"""Tests for linkify.py on a scratch project. Run: python3 -I test_linkify.py"""
import os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(ws, *args):
    r = subprocess.run([sys.executable, "-I", str(HERE / "linkify.py"), "--project", str(ws), *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def main():
    with tempfile.TemporaryDirectory() as d:
        ws = Path(d); p = ws / ".praxis"
        for f in ("b/c.md", "lifecycles/l.md", "factory/skills/s/references/x.md", "factory/skills/s/SKILL.md", "state/tasks/t.md", "tracking/amb.md", "factory/amb.md",
                  "templates/t-template.md", "glossary.md"):
            (p / f).parent.mkdir(parents=True, exist_ok=True); (p / f).write_text("# x\n")
        (ws / ".claude/skills/s2").mkdir(parents=True)
        (p / "factory/skills/s2").symlink_to("../../../.claude/skills/s2")
        (ws / "CLAUDE.md").write_text("# C\n")
        a = p / "a.md"
        a.write_text("""---
description: A skill about `.praxis/b/c.md`.
---

# A

See `.praxis/factory/skills/s2/SKILL.md` for the installed one, `.praxis/b/c.md` and the directory `.praxis/b/`, or `b/c.md`; `lifecycles/l.md` too.
Not these: `.praxis/b/<name>.md`, `python3 -I .praxis/b/c.md new`, `.praxis/gone/x.md`, `.praxis/state/tasks/t.md`, `.praxis/`, `CLAUDE.md`, `README.md`, `.praxis/b/c.md:12`.
Already linked: [`.praxis/b/c.md`](b/c.md) and [the file](b/c.md) with `.praxis/b/c.md` in a code span after.

```
`.praxis/b/c.md` in a fence
```

`tracking/amb.md` is two files below.
""")
        (p / "factory/skills/s/SKILL.md").write_text("# S\n\nSee `.praxis/lifecycles/l.md`, `references/x.md`, and `factory/skills/s/references/x.md`.\n")
        (ws / ".claude/skills/s2/SKILL.md").write_text("# S2\n\nSee `.praxis/lifecycles/l.md`.\n")
        (p / "templates/t-template.md").write_text("# T\n\nHint: `.praxis/b/c.md`.\n")
        (p / "state/tasks/t.md").write_text("# T\n\nSee `.praxis/b/c.md`.\n")
        (p / "tracking/amb.md").write_text("# Amb\n"); (p / "amb.md").write_text("# root amb\n")  # `tracking/amb.md` is one place only
        # an ambiguous name: exists under .praxis/ and beside the file
        (p / "factory/b").mkdir(); (p / "factory/b/c.md").write_text("# other\n")
        (p / "factory/amb.md").write_text("Look at `b/c.md`.\n")
        code, out = run(ws, str(p), str(ws / ".claude/skills"))
        assert code == 0 and "ambiguous, left alone: `b/c.md`" in out, out
        assert not any("t-template.md" in l for l in out.splitlines() if "->" in l), out  # templates are left alone
        before = {f: f.read_text() for f in (a, p / "factory/skills/s/SKILL.md", ws / ".claude/skills/s2/SKILL.md", p / "templates/t-template.md")}
        assert all(v == before[k] for k, v in before.items()), "without --write nothing changes"
        code, out = run(ws, "--write", str(p), str(ws / ".claude/skills"))
        text = a.read_text()
        assert "See [.praxis/factory/skills/s2/SKILL.md](../.claude/skills/s2/SKILL.md) for the installed one, [.praxis/b/c.md](b/c.md) and the directory [.praxis/b/](b/), or [.praxis/b/c.md](b/c.md); [.praxis/lifecycles/l.md](lifecycles/l.md) too." in text, text
        assert "Not these: `.praxis/b/<name>.md`, `python3 -I .praxis/b/c.md new`, `.praxis/gone/x.md`, `.praxis/state/tasks/t.md`, `.praxis/`, `CLAUDE.md`, `README.md`, `.praxis/b/c.md:12`." in text, text
        assert "Already linked: [`.praxis/b/c.md`](b/c.md) and [the file](b/c.md) with [.praxis/b/c.md](b/c.md) in a code span after." in text, text
        assert "```\n`.praxis/b/c.md` in a fence\n```" in text and text.startswith("---\ndescription: A skill about `.praxis/b/c.md`.\n---"), text
        assert "[.praxis/tracking/amb.md](tracking/amb.md) is two files below" in text, text
        assert (p / "factory/skills/s/SKILL.md").read_text() == "# S\n\nSee [.praxis/lifecycles/l.md](../../../lifecycles/l.md), [.praxis/factory/skills/s/references/x.md](references/x.md), and [.praxis/factory/skills/s/references/x.md](references/x.md).\n", (p / "factory/skills/s/SKILL.md").read_text()
        assert (ws / ".claude/skills/s2/SKILL.md").read_text() == "# S2\n\nSee [.praxis/lifecycles/l.md](../../../.praxis/lifecycles/l.md).\n"
        assert (p / "templates/t-template.md").read_text() == before[p / "templates/t-template.md"]
        assert (p / "state/tasks/t.md").read_text() == "# T\n\nSee `.praxis/b/c.md`.\n"  # a state file is left alone
        for f in (a, p / "factory/skills/s/SKILL.md", ws / ".claude/skills/s2/SKILL.md"):  # every target resolves
            import re
            for t in re.findall(r"\]\(([^)]+)\)", f.read_text()):
                assert (f.parent / t).exists(), (f, t)
        code, out = run(ws, "--write", str(p), str(ws / ".claude/skills"))
        assert "Linked: 0 in 0 files" in out, out  # idempotent
        # the symlink to an installed skill is not followed: the file was read once, through .claude/skills/
        assert out.count("s2/SKILL.md") == 0
    print("ok: references with .praxis/ or a /, from the root or the file's directory; relative targets that resolve; the placeholder, command, state, outside, line-number, fence, frontmatter, already-linked, template and ambiguous cases left alone; idempotent")


if __name__ == "__main__":
    main()
