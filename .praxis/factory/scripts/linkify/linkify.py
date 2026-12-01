"""linkify.py: turn each backticked reference to a file or directory of `.praxis/` into a Markdown link, the text the full `.praxis/` path.

Usage (run as `python3 -I`): linkify.py [--project PROJECT] [--write] PATH...
PATH is a Markdown file, or a directory searched for `*.md` files (a symlink to a directory is not followed, so an installed skill is
read once, where its files are). Without --write it prints what it would change; with --write it changes the files. It prints
`file:line: <old> -> <link>` for each reference, then `Linked: N in M files`; exit 0.

A backticked span is a reference when it has no space or placeholder (`<`, `>`, `${`, `*`, `[`, `:`), is either `.praxis/...` or has a `/`
and names, from `PROJECT/.praxis/` or else from the directory of the file, an existing file or directory inside `.praxis/` (not
`.praxis/` itself, and nothing under `.praxis/state/`, which is cleared every run). A name that resolves in both places to different
files is ambiguous and is left alone (and listed). The link target is the relative path from the directory that holds the file to the
target, through no symlink (an installed skill is linked at its install path), so it resolves wherever the file is read, in a viewer too; the text is `.praxis/` and the path from `.praxis/`, with the trailing slash the
span had. Left alone: fenced code blocks, a file's YAML frontmatter, a span that is already inside a link, files of a `templates/` directory
(a template's hints are examples for files made elsewhere) and of `.praxis/state/`, spans with a command or a line number, and paths outside `.praxis/`.
It is idempotent: a second run finds nothing, since a converted span is no longer backticked.
"""
import argparse
import os
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"[<>*\[\]{}:\s]|\$\{")
SPAN = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
LINK = re.compile(r"\[[^\]\n]*\]\([^)\n]*\)")


def resolve(tok, f, ws):
    """The target (not resolved through a symlink) of a reference TOK in file F, or None; ('ambiguous', a, b) when two places differ."""
    if PLACEHOLDER.search(tok) or "://" in tok or tok in (".praxis", ".praxis/") or tok.startswith(("/", "~", "../", "./")) or "//" in tok:
        return None
    praxis = ws / ".praxis"
    if tok.startswith(".praxis/"):
        cands = [ws / tok]
    elif "/" in tok:
        cands = [praxis / tok]
        here = f.parent / tok
        if os.path.normpath(here) != os.path.normpath(cands[0]):
            cands.append(here)
    else:
        return None
    found = []
    for c in cands:
        c = Path(os.path.normpath(c))
        if c.exists() and (c == praxis or praxis in c.parents) and c != praxis:
            if c not in found:
                found.append(c)
    if not found:
        return None
    if len(found) > 1:
        return ("ambiguous", *found)
    t = found[0]
    return None if (praxis / "state") in (t, *t.parents) else t


def convert(text, f, ws):
    """(new text, [(line number, old span, link)], [(line number, ambiguous token)])."""
    out, changes, amb = [], [], []
    fence, front = False, False
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        front = True
    for i, line in enumerate(lines, 1):
        if front:
            out.append(line)
            if i > 1 and line.strip() == "---":
                front = False
            continue
        if line.lstrip().startswith("```"):
            fence = not fence
            out.append(line); continue
        if fence or "`" not in line:
            out.append(line); continue
        masked = [(m.start(), m.end()) for m in LINK.finditer(line)]
        def repl(m):
            if any(a <= m.start() and m.end() <= b for a, b in masked):
                return m.group(0)
            tok = m.group(1)
            r = resolve(tok, f, ws)
            if r is None:
                return m.group(0)
            if isinstance(r, tuple):
                amb.append((i, tok)); return m.group(0)
            rel = os.path.relpath(os.path.realpath(r), os.path.realpath(f.parent))  # through no symlink: a viewer does not follow one
            shown = ".praxis/" + str(r.relative_to(ws / ".praxis"))
            if tok.endswith("/") and not shown.endswith("/"):
                rel += "/"; shown += "/"
            link = f"[{shown}]({rel})"
            changes.append((i, m.group(0), link))
            return link
        out.append(SPAN.sub(repl, line))
    return "\n".join(out), changes, amb


def files_of(paths):
    for p in paths:
        p = Path(p)
        if p.is_file():
            yield p
        else:
            for dirpath, dirnames, filenames in os.walk(p, followlinks=False):
                dirnames[:] = sorted(d for d in dirnames if not d.startswith(".git") and d != "__pycache__")
                for n in sorted(filenames):
                    if n.endswith(".md"):
                        yield Path(dirpath) / n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=str(Path(__file__).resolve().parents[4]))
    ap.add_argument("--write", action="store_true")
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args(argv)
    ws = Path(a.project).resolve()
    n = m = 0
    for f in files_of(a.paths):
        f = Path(os.path.abspath(f))
        if f.parent.name == "templates" or (ws / ".praxis/state") in f.parents:  # templates are examples; state is cleared every run
            continue
        text = f.read_text()
        new, changes, amb = convert(text, f, ws)
        rel = f.relative_to(ws) if ws in f.parents else f
        for line, old, link in changes:
            print(f"{rel}:{line}: {old} -> {link}")
        for line, tok in amb:
            print(f"{rel}:{line}: ambiguous, left alone: `{tok}`")
        if changes:
            n += len(changes); m += 1
            if a.write:
                f.write_text(new)
    print(f"Linked: {n} in {m} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
