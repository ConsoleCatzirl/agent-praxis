"""clear.py: clear the per-run state of the Praxis Flow.

Usage (run as `python3 -I`): clear.py [--root ROOT] [--dry-run]
Removes every item file in state/{tasks,plans,predictions,outcomes,analyses}/ (keeping README.md) and resets the
list files state/{tasks,...}.md to their header and the placeholder entry. It never commits. Exit 0 on success.
"""
import argparse
import re
from pathlib import Path

KINDS = {"tasks": "Task", "plans": "Plan", "predictions": "Prediction", "outcomes": "Outcome", "analyses": "Analysis"}
ENTRY = re.compile(r"^\* \[[^\]]*\]\(\./(\w+)/([^)]+)\)\s*$")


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
                if m and m.group(2).endswith("-name.md"):
                    placeholder = ln  # the template placeholder entry stays
                    keep.append(ln)
                elif m:
                    continue  # a real entry goes
                else:
                    keep.append(ln)
            if placeholder is None:
                keep.append(f"* [{KINDS[kind]}](./{kind}/{KINDS[kind].lower()}-name.md)")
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
