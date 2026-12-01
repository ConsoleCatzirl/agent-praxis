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
    print("ok: relative links, the old .praxis/-rooted form reported, anchors, schemes, code spans, a path through a symlink")


if __name__ == "__main__":
    main()
