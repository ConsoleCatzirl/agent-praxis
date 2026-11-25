"""Tests for links.py: good links pass; a missing file, a bad anchor, and a missing `.praxis/` target are reported. Run: python3 -I test_links.py"""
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
    out = run("* [A](.praxis/domains/rules/a.md)\n* [A](rules/a.md#some-heading)\n* [web](https://example.org)\n`[x](nowhere.md)`\n")
    assert "link problems 0" in out, out
    assert "missing .praxis/domains/rules/b.md" in run("* [B](.praxis/domains/rules/b.md)\n")
    assert "missing rules/b.md" in run("* [B](rules/b.md)\n")
    assert "bad anchor" in run("* [A](rules/a.md#no-such)\n")
    print("ok: .praxis/ convention, relative, anchors, schemes, code spans")


if __name__ == "__main__":
    main()
