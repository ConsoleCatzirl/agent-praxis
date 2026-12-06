"""layoutcheck.py: check that each tracked file of `.praxis/` is where the READMEs put files of its kind, and that the
project repository keeps `.praxis/` and `.claude/` apart as the layout expects, without judgement.

Usage (run as `python3 -I`): layoutcheck.py [--root ROOT]
- `.praxis/` (tracked files, from `git ls-files`): every file matches one of the layout rules below; no tracked file is
  empty; nothing generated (`__pycache__/`, `*.pyc`) is tracked; each skill directory has `SKILL.md` and
  `references/README.md` (an installed skill's files are in the project's `.claude/skills/`, and `factory/skills/<name>` is a symlink to
  them, recorded in the table's `install` column); each agent, hook, script, or tool directory has `README.md`; each directory of the layout has
  its `README.md`.
- Outer: `git check-ignore` ignores `.praxis/` and `.claude/settings.local.json`, and does not ignore a
  `.claude/skills/<name>/SKILL.md`.
Prints `message` lines and `Findings: N`; exit 1 if any.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

LAYOUT = [
    r"(CLAUDE|README|glossary)\.md", r"\.gitignore",
    r"domains/README\.md", r"domains/\w+\.md", r"domains/\w+/README\.md", r"domains/\w+/[a-z0-9-]+\.md",
    r"factory/README\.md", r"factory/(agents|habits|hooks|patterns|scripts|skills|tools)\.md",
    r"factory/(agents|habits|hooks|patterns|scripts|skills|tools)/README\.md",
    r"factory/patterns/[a-z0-9-]+\.md",
    r"factory/skills/[a-z0-9-]+/SKILL\.md", r"factory/skills/[a-z0-9-]+/references/[^/]+",
    r"factory/(agents|habits|hooks|scripts|tools)/[a-z0-9_-]+/[^/]+",
    r"lifecycles/README\.md", r"lifecycles/[a-z]+-lifecycle\.md",
    r"templates/README\.md", r"templates/[a-z-]+-template\.md",
    r"tracking/(README|confidence|signals|forecasts|introspections)\.md", r"tracking/confidence/README\.md", r"tracking/confidence/[a-z-]+\.csv",
    r"tracking/signals/([a-z0-9-]+|README)\.md", r"tracking/(forecasts|introspections)/([a-z0-9-]+|README)\.md",
    r"state/README\.md", r"state/(tasks|plans|predictions|outcomes|analyses|learnings)\.md",
    r"state/(tasks|plans|predictions|outcomes|analyses|learnings)/([a-z0-9-]+|README)\.md",
]
DIRS = ["domains", "factory", "lifecycles", "templates", "tracking", "tracking/confidence", "state"]


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    a = ap.parse_args(); root = Path(a.root).resolve(); outer = root.parent; out = []
    tracked = [l for l in git(root, "ls-files").stdout.splitlines() if l]
    for t in tracked:
        if "__pycache__/" in t or t.endswith(".pyc"):
            out.append(f"{t}: generated file is tracked")
        elif re.fullmatch(r"factory/skills/[a-z0-9-]+", t) and (root / t).is_symlink():
            pass  # an installed skill: its factory path is a symlink to the files in `.claude/skills/` (`install.py check` compares it with the table)
        elif not any(re.fullmatch(p, t) for p in LAYOUT):
            out.append(f"{t}: not in a location the layout gives")
        if (root / t).is_file() and not (root / t).is_symlink() and (root / t).stat().st_size == 0:
            out.append(f"{t}: empty file")
    ts = set(tracked)
    dirs = DIRS + [d for d in (f"domains/{p.name}" for p in (root / "domains").iterdir() if p.is_dir())] + \
        [f"factory/{t}" for t in ("agents", "hooks", "patterns", "scripts", "skills", "tools")] + \
        [f"state/{k}" for k in ("tasks", "plans", "predictions", "outcomes", "analyses", "learnings")]
    for d in dirs:
        if (root / d).is_dir() and f"{d}/README.md" not in ts:
            out.append(f"{d}/: no tracked README.md")
    for p in sorted((root / "factory/skills").iterdir()):
        if p.is_dir() and not p.is_symlink():  # an installed skill has left factory/; its files are the project's
            for need in ("SKILL.md", "references/README.md"):
                if f"factory/skills/{p.name}/{need}" not in ts:
                    out.append(f"factory/skills/{p.name}/: no tracked {need}")
    for typ in ("agents", "hooks", "scripts", "tools"):
        for p in sorted((root / "factory" / typ).iterdir()):
            if p.is_dir() and p.name != "__pycache__" and f"factory/{typ}/{p.name}/README.md" not in ts:
                out.append(f"factory/{typ}/{p.name}/: no tracked README.md")
    if (outer / ".git").exists():
        def ignored(path):
            return git(outer, "check-ignore", "-q", path).returncode == 0
        for path in (".praxis/", ".claude/settings.local.json"):
            if not ignored(path):
                out.append(f"project .gitignore: `{path}` is not ignored")
        if ignored(".claude/skills/example/SKILL.md"):
            out.append("project .gitignore: `.claude/skills/<name>/SKILL.md` is ignored")
    for m in out:
        print(m)
    print(f"Findings: {len(out)}")
    sys.exit(1 if out else 0)


if __name__ == "__main__":
    main()
