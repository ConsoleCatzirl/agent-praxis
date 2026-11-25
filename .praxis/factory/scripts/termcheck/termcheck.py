"""termcheck.py: list uses of retired terms, and the files besides the glossary that define a glossary term, without judgement.

Usage (run as `python3 -I`): termcheck.py [--root ROOT] [--memory DIR | --no-memory] [--all] [--definitions]
Reads `retired.txt` beside this script (a regular expression, a tab, and its replacement per line). Scans
`.praxis/**/*.md` (not `state/`, not `.git/`, not this directory), the outer `CLAUDE.md`, and the auto-memory directory.
Each match is USE (counted), QUOTED (inside a double-quoted span on its line, or a `>` line: the owner's or a source's
words), or RECORD (in a `## Origin` or `## Evidence Notes` section, or inside a backticked `rev:path`: a record of what was
true then). QUOTED and RECORD
matches are counted apart and listed only with --all.
With --definitions it also lists, for each `### Term` of `glossary.md` (under Strict and Loose Definitions), the other files that define it (a `**Term**:` list
entry, a level-1 heading equal to the term, or a
`Term:` / `Terms:` line of two or more words outside the templates; one-word values are fields).
Prints `file:line: KIND 'match' -> replacement` lines and `Findings: N`; exit 1 if any.
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORD_HEADS = {"Origin", "Evidence Notes"}


def retired():
    out = []
    for ln in (HERE / "retired.txt").read_text().splitlines():
        if ln.strip() and not ln.startswith("#"):
            pat, _, rep = ln.partition("\t")
            out.append((re.compile(pat), rep))
    return out


def quoted_spans(line):
    return [m.span() for m in re.finditer(r'"[^"]*"|“[^”]*”', line)]


def files(root, outer, memory):
    out = [p for p in sorted(root.rglob("*.md")) if ".git" not in p.parts and "state" not in p.relative_to(root).parts and HERE not in p.parents]
    out += sorted((outer / ".claude/skills").rglob("*.md")) if (outer / ".claude/skills").is_dir() else []  # installed skills have left factory/
    if (outer / "CLAUDE.md").is_file():
        out.append(outer / "CLAUDE.md")
    if memory and memory.is_dir():
        out += sorted(memory.glob("*.md"))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(HERE.parents[2]))
    ap.add_argument("--memory"); ap.add_argument("--no-memory", action="store_true")
    ap.add_argument("--all", action="store_true"); ap.add_argument("--definitions", action="store_true")
    a = ap.parse_args(); root = Path(a.root).resolve(); outer = root.parent
    memory = None if a.no_memory else Path(a.memory) if a.memory else Path.home() / ".claude/projects" / str(outer).replace("/", "-") / "memory"
    pats = retired(); counts = {"USE": 0, "QUOTED": 0, "RECORD": 0}
    for f in files(root, outer, memory):
        rel = f.relative_to(outer) if outer in f.parents else f
        head = None
        for i, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
            m = re.match(r"^## (.+?)\s*$", line)
            if m:
                head = m.group(1)
            spans = quoted_spans(line)
            revs = [m.span() for m in re.finditer(r"`[0-9a-f]{6,40}[~^]?\d*:[^`]*`", line)]  # a git revision:path names history
            for rx, rep in pats:
                for mm in rx.finditer(line):
                    if line.lstrip().startswith(">") or any(s <= mm.start() < e for s, e in spans):
                        kind = "QUOTED"
                    elif head in RECORD_HEADS or any(s <= mm.start() < e for s, e in revs):
                        kind = "RECORD"
                    else:
                        kind = "USE"
                    counts[kind] += 1
                    if kind == "USE" or a.all:
                        print(f"{rel}:{i}: {kind} '{mm.group(0)}' -> {rep}")
    if a.definitions:
        terms = re.findall(r"(?m)^### (.+?)\s*$", (root / "glossary.md").read_text())  # terms are `### Term` under the two sections
        for t in terms:
            sites = []
            rx = re.compile(r"(?mi)^(?:[*-]\s+\*\*%s\*\*\s*:|#\s+%s\s*$|%ss?:[ \t]+[^\[\s]+[ \t]+[^\[\n]+$)" % (re.escape(t), re.escape(t), re.escape(t)))
            for f in files(root, outer, None):
                if (f.name == "glossary.md" and f.parent == root) or "templates" in f.parts:
                    continue
                for mm in rx.finditer(f.read_text(errors="replace")):
                    ln = f.read_text().count("\n", 0, mm.start()) + 1
                    sites.append(f"{f.relative_to(outer)}:{ln}")
            if sites:
                print(f"definition '{t}': also " + ", ".join(sites))
    print(f"Quoted (not counted): {counts['QUOTED']}; records (not counted): {counts['RECORD']}")
    print(f"Findings: {counts['USE']}")
    sys.exit(1 if counts["USE"] else 0)


if __name__ == "__main__":
    main()
