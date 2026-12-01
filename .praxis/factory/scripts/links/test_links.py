"""Tests for links.py: good links pass; a missing file, a bad anchor, a `.praxis/`-rooted target in a list file and a path through a symlink are reported. Run: python3 -I test_links.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(text):
    with tempfile.TemporaryDirectory() as d:
        outer = Path(d); (outer / ".praxis/domains/rules").mkdir(parents=True)
        (outer / ".praxis/domains/rules/a.md").write_text("# A\n\n## Some Heading\n")
        f = outer / ".praxis/domains/rules.md"; f.write_text(text)
        r = subprocess.run([sys.executable, "-I", str(HERE / "links.py"), str(f)], capture_output=True, text=True)
        return r.stdout


def test_default_files():
    """With no file names it reads every Markdown file of .praxis/, .claude/skills/ and the root, but not .git or the state items."""
    with tempfile.TemporaryDirectory() as d:
        ws = Path(d)
        for rel, body in {".praxis/a.md": "[x](gone-a.md)\n", ".praxis/sub/deep/b.md": "[x](gone-b.md)\n", ".claude/skills/s/SKILL.md": "[x](gone-s.md)\n",
                          "ROOT.md": "[x](gone-root.md)\n", ".praxis/state/tasks.md": "[x](./tasks/real.md)\n", ".praxis/state/tasks/real.md": "[x](gone-state-item.md)\n",
                          ".praxis/.git/ignored.md": "[x](gone-git.md)\n", ".praxis/ok.md": "[fine](a.md)\n"}.items():
            (ws / rel).parent.mkdir(parents=True, exist_ok=True); (ws / rel).write_text(body)
        (ws / ".praxis/state/plans").mkdir(); (ws / ".praxis/state/plans/p.md").write_text("[x](gone-plan.md)\n")
        r = subprocess.run([sys.executable, "-I", str(HERE / "links.py"), "--root", str(ws)], capture_output=True, text=True)
        out = r.stdout
        for gone in ("gone-a.md", "gone-b.md", "gone-s.md", "gone-root.md"):
            assert f"missing {gone}" in out, (gone, out)
        for left in ("gone-state-item.md", "gone-plan.md", "gone-git.md"):
            assert left not in out, (left, out)  # state items, the state item directories and .git are not read
        assert "link problems 4" in out, out
        # with a file name it reads that file only
        r = subprocess.run([sys.executable, "-I", str(HERE / "links.py"), "--root", str(ws), str(ws / ".praxis/ok.md")], capture_output=True, text=True)
        assert "link problems 0" in r.stdout, r.stdout


def main():
    out = run("* [A](rules/a.md)\n* [A](rules/a.md#some-heading)\n* [web](https://example.org)\n`[x](nowhere.md)`\n")
    assert "link problems 0" in out, out
    assert "missing .praxis/domains/rules/a.md" in run("* [A](.praxis/domains/rules/a.md)\n")  # a viewer resolves from the file, so the old list-file convention is a broken link now
    assert "missing rules/b.md" in run("* [B](rules/b.md)\n")
    assert "bad anchor" in run("* [A](rules/a.md#no-such)\n")
    with tempfile.TemporaryDirectory() as d:
        outer = Path(d); (outer / "real/x").mkdir(parents=True); (outer / "real/x/a.md").write_text("# A\n"); (outer / "link").symlink_to("real")
        f = outer / "list.md"; f.write_text("* [A](link/x/a.md)\n* [A](real/x/a.md)\n")
        out = subprocess.run([sys.executable, "-I", str(HERE / "links.py"), str(f)], capture_output=True, text=True).stdout
        assert out.count("through symlink") == 1 and "link problems 1" in out and "link/x/a.md" in out, out
    test_default_files()
    print("ok: relative links, the old .praxis/-rooted form reported, anchors, schemes, code spans, a path through a symlink, and with no file names every Markdown file of the project")


if __name__ == "__main__":
    main()
