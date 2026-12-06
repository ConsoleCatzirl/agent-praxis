"""clear.py: clear the per-run state of the Praxis Flow.

Usage (run as `python3 -I`): clear.py [--root ROOT] [--dry-run]
Removes every item file in state/{tasks,plans,predictions,outcomes,analyses,learnings}/ (keeping README.md) and resets the
list files state/{tasks,...}.md to their header and the placeholder entry, which is an example of an entry in backticks
(`* `[Task](./tasks/task-name.md)``), not a link, since the file it names does not exist; a list that still holds the old linked
placeholder is changed to it (a list may use `*` or `-` bullets, and keeps its own), and a list with none gets it. It never commits. Exit 0 on success.
"""
import argparse
import re
from pathlib import Path

KINDS = {"tasks": "Task", "plans": "Plan", "predictions": "Prediction", "outcomes": "Outcome", "analyses": "Analysis", "learnings": "Learning"}
ENTRY = re.compile(r"^([*-]) \[[^\]]*\]\(\./(\w+)/([^)]+)\)\s*$")  # a real entry, a link (or the old linked placeholder), with a * or - bullet
PLACEHOLDER = re.compile(r"^([*-]) `\[[^\]]*\]\(\./(\w+)/(\w+)-name\.md\)`\s*$")  # the placeholder: an example in backticks, no link


def placeholder_entry(kind, bullet="*"):
    return f"{bullet} `[{KINDS[kind]}](./{kind}/{KINDS[kind].lower()}-name.md)`"


def clear(root, dry_run=False):
    removed, state = [], Path(root) / "state"
    for kind in KINDS:
        d = state / kind
        for f in sorted(d.glob("*.md")) if d.is_dir() else []:
            if f.name == "README.md":
                continue
            removed.append(f.relative_to(root))
            if not dry_run:
                f.unlink()
        lst = state / f"{kind}.md"
        if lst.exists():
            lines = lst.read_text().splitlines()
            keep, placeholder = [], None
            for ln in lines:
                m = ENTRY.match(ln)
                if PLACEHOLDER.match(ln):
                    if placeholder is None:
                        placeholder = ln  # the placeholder entry stays, once
                        keep.append(ln)
                elif m and m.group(3).endswith("-name.md"):
                    if placeholder is None:
                        placeholder = placeholder_entry(kind, m.group(1))  # the old linked placeholder becomes the example, with its bullet
                        keep.append(placeholder)
                elif m:
                    continue  # a real entry goes
                else:
                    keep.append(ln)
            if placeholder is None:
                keep.append(placeholder_entry(kind))
            text = "\n".join(keep).rstrip("\n") + "\n"
            if not dry_run and text != lst.read_text():
                lst.write_text(text)
    return removed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    removed = clear(Path(a.root).resolve(), a.dry_run)
    for r in removed:
        print(("would remove " if a.dry_run else "removed ") + str(r))
    print(f"{len(removed)} state item(s) {'would be ' if a.dry_run else ''}cleared")


if __name__ == "__main__":
    main()
