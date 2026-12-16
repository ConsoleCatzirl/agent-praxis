#!/usr/bin/env python3
"""analyses-history.py [--root .praxis] [--since REV] [--until REV] [--result TYPE] [--sections NAMES] [--count]

Print the Analyses of the recorded runs, read from git. A recorded run ends at a commit whose subject starts `Clear state`
(the rule of `flow-signals.py` and of `introspection-ledger.py`); its Analyses are read from that commit's parent, through
`history.py`, so that the layout of `.praxis` (a directory of a project repository, or the repository itself) does not matter.

- `--since REV`: only the runs whose `Clear state` commit is after REV, that is, a descendant of it (`git rev-list REV..HEAD`).
  REV may be any commit: a `Clear state` commit, or the marker of an introspection, which is usually a commit in the middle of a run.
- `--until REV`: only the runs up to REV, inclusive (REV and its ancestors).
- `--result TYPE`: only the Analyses whose Result lists TYPE (Accurate, Helpful, Inaccurate, Incomplete, Harmful).
- `--sections NAMES`: comma-separated sections to print for each Analysis, from Surprises, Unfulfilled, Domain Misalignment and
  Other Notes (default: Surprises,Unfulfilled).
- `--count`: print totals only: runs, Analyses, Surprises, Unfulfilled, and the Results by type.

For each run (oldest first) it prints `== <commit> <date> (<n> Analyses)`, then for each Analysis `-- <Plan> | Result: <types>` and the
sections asked for, each as the Analysis wrote it. A section ends at the next label of the Analysis template
(`Plan:`, `Analysis Status:`, `Surprises:`, `Unfulfilled:`, `Result:`, `Domain Misalignment:`, `Other Notes:`), so a line of the
text that begins with a word and a colon (`Rule: ...`) does not end it.
The counts follow `flow-signals.py`: a Surprise or Unfulfilled item is a bullet of its section that does not begin "None" or "n/a";
an Analysis counts once under each Result type it lists.

Read only: it writes nothing. It exits 0, and 2 when REV is not a commit.
"""
import argparse
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = ("Plan", "Analysis Status", "Surprises", "Unfulfilled", "Result", "Domain Misalignment", "Other Notes")
SECTIONS = ("Surprises", "Unfulfilled", "Domain Misalignment", "Other Notes")
TYPES = ("Accurate", "Helpful", "Inaccurate", "Incomplete", "Harmful")


def load_history():
    """`history.py` by path: `python3 -I` cannot import a module by name from a sibling directory."""
    spec = importlib.util.spec_from_file_location("history", HERE.parent / "history" / "history.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.History


def is_commit(h, rev):
    return bool(h.git("rev-parse", "--verify", "-q", f"{rev}^{{commit}}").strip())


def runs(h, since, until):
    """The recorded runs, oldest first, as (commit, date): commits whose subject starts `Clear state`, within REV..HEAD and up to
    `until`. The subject is tested apart from `--grep`, which also matches a body line that begins with the words."""
    found = []
    for line in h.git("log", "--reverse", "--format=%H%x09%aI%x09%s", "--grep=^Clear state").splitlines():
        commit, date, subject = line.split("\t", 2)
        if subject.startswith("Clear state"):
            found.append((commit, date[:10]))
    if since:
        after = set(h.git("rev-list", f"{since}..HEAD").split())
        found = [r for r in found if r[0] in after]
    if until:
        upto = set(h.git("rev-list", until).split())
        found = [r for r in found if r[0] in upto]
    return found


def section(text, label):
    """The text of one section of an Analysis, up to the next label of the template; empty when the section is absent."""
    ends = "|".join(re.escape(x) for x in LABELS)
    m = re.search(r"(?ms)^%s:[ \t]*\n(.*?)(?=^(?:%s):|\Z)" % (re.escape(label), ends), text)
    return m.group(1).strip("\n") if m else ""


def items(body):
    """The bullets of a section, leaving out those that begin "None" or "n/a" (the rule of `flow-signals.py`)."""
    lines = [ln.strip() for ln in body.splitlines() if ln.strip().startswith("-")]
    return [ln for ln in lines if not re.match(r"-\s*(none|n/a)\b", ln, re.I)]


def result_types(text):
    m = re.search(r"(?m)^Result:[ \t]*(.*)$", text)
    return [t.split()[0] for t in m.group(1).split(",") if t.strip()] if m else []


def analyses(h, commit):
    """The Analyses of a run: (Plan, Result types, text), from the state at the parent of its `Clear state` commit."""
    out = []
    for path in sorted(h.ls(f"{commit}~1", "state/analyses/")):
        if path.endswith("README.md"):
            continue
        text = h.show(f"{commit}~1", path)
        m = re.search(r"(?m)^# Analysis: (.+?)\s*$", text)
        out.append((m.group(1) if m else path, result_types(text), text))
    return out


def main(argv):
    p = argparse.ArgumentParser(description="Print the Analyses of the recorded runs, read from git.")
    p.add_argument("--root", default=".praxis")
    p.add_argument("--since")
    p.add_argument("--until")
    p.add_argument("--result", choices=TYPES)
    p.add_argument("--sections", default="Surprises,Unfulfilled")
    p.add_argument("--count", action="store_true")
    a = p.parse_args(argv)
    names = [x.strip() for x in a.sections.split(",") if x.strip()]
    bad = [x for x in names if x not in SECTIONS]
    if bad:
        print(f"analyses-history: unknown section {', '.join(bad)} (use {', '.join(SECTIONS)})", file=sys.stderr)
        return 2
    h = load_history()(a.root)
    for rev in (a.since, a.until):
        if rev and not is_commit(h, rev):
            print(f"analyses-history: {rev} is not a commit", file=sys.stderr)
            return 2
    n_runs = n_an = n_sur = n_unf = 0
    results = Counter()
    for commit, date in runs(h, a.since, a.until):
        found = [x for x in analyses(h, commit) if not a.result or a.result in x[1]]
        n_runs += 1
        n_an += len(found)
        if not a.count:
            print(f"== {commit[:8]} {date} ({len(found)} Analyses)")
        for plan, types, text in found:
            sur, unf = items(section(text, "Surprises")), items(section(text, "Unfulfilled"))
            n_sur += len(sur)
            n_unf += len(unf)
            results.update(types)
            if a.count:
                continue
            print(f"-- {plan} | Result: {', '.join(types) or 'none'}")
            for name in names:
                print(f"{name}:")
                print(section(text, name) or "(none)")
    if a.count:
        print(f"Runs: {n_runs}")
        print(f"Analyses: {n_an}")
        print(f"Surprises: {n_sur}")
        print(f"Unfulfilled: {n_unf}")
        print("Results (an Analysis may list several): " + ", ".join(f"{t} {results[t]}" for t in TYPES if results[t]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
