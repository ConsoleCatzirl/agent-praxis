#!/usr/bin/env python3
"""plancheck.py [--root .praxis] [--plan NAME]

Mechanical checks of a Plan's text before it is committed : the commonest
reasons Discern sent Plans back were anchors and counts. For each Plan in `state/plans/` that is still Proposed
(or the one named), in its Plan Procedure:
- each backticked path resolves (from the repository root, or `.praxis/`); a bare file name (no directory) is reported only
  when no file of that name exists anywhere under the repository root, since it may name another directory's file;
- each quoted string ("..." of 12 characters or more) in an editing step (replace, becomes, insert, anchor,
  old text) that names one file occurs exactly once in it (an anchor for an edit);
- each count stated next to a known noun (runs, entries, Tasks, Plans, commits, domain items, patterns) is listed,
  for the author to confirm by a command.
Read only; fails soft; exit status 0.
"""
import argparse
import os
import re
from pathlib import Path


EDIT = re.compile(r"\b(replac\w*|becomes|insert\w*|anchor\w*|old text)\b", re.I)
#: A template or Claude branch name of the Praxis project, with or without a remote `origin/`, written in backticks like a path; skipped when it
#: does not resolve.
BRANCH = re.compile(r"^(origin/)?(feature|bugfix|release)/[\w.-]+$")


def names_under(top):
    """The names of the files under the repository root, `.git` left out: a bare file name in a Plan may be any of them."""
    seen = set()
    for _, dirs, files in os.walk(top):
        dirs[:] = [d for d in dirs if d != ".git"]
        seen.update(files)
    return seen


def blocks(root):
    out = {}
    for f in sorted((root / "state" / "plans").glob("*.md")):
        if f.name == "README.md":
            continue
        text = f.read_text()
        m = re.match(r"# Plan: (.+)", text)
        out[m.group(1).strip() if m else f.stem] = text
    return out


def resolve(root, ref):
    ref = ref.split("#")[0].rstrip(".,;:)")
    top = root.parent
    for base in (top, root):
        if (base / ref).exists():
            return base / ref
    if ref.startswith(".praxis/") and (root / ref[len(".praxis/"):]).exists():
        return root / ref[len(".praxis/"):]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".praxis")
    ap.add_argument("--plan")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    plans = blocks(root)
    found = 0
    index = None  # the file names under the repository root, read once and only when a bare name needs it
    for name, body in plans.items():
        if a.plan and a.plan != name:
            continue
        if not a.plan and not re.search(r"^Plan Status: Proposed", body, re.M):
            continue
        m = re.search(r"Plan Procedure:\n(.*?)(?=^Notes:|\Z)", body, re.S | re.M)
        proc = m.group(1) if m else ""
        steps = re.split(r"(?m)^\s*(?=\d+\.\s)", proc)
        print(f"Plan: {name}")
        for st in steps:
            if not st.strip():
                continue
            num = (re.match(r"\s*(\d+)\.", st) or [None, "?"])[1]
            paths = [p for p in re.findall(r"`([^`\s]+/[^`\s]*|[^`\s/]+\.(?:md|py|yaml|toml))`", st)
                     if not any(c in p for c in "<*{[") and not p.startswith(("python3", "git"))]
            files = []
            for p in paths:
                r = resolve(root, p)
                if r is None:
                    if "/" in p:
                        if not BRANCH.match(p):
                            print(f"  step {num}: path does not resolve: {p}"); found += 1
                    else:  # a bare file name: reported only when no file of that name is anywhere (a name may be another directory's file)
                        index = names_under(root.parent) if index is None else index
                        if p not in index:
                            print(f"  step {num}: file name found nowhere in the repository: {p}"); found += 1
                elif r.is_file():
                    files.append(r)
            if len(set(files)) == 1 and EDIT.search(st):
                text = files[0].read_text(errors="ignore")
                for q in re.findall(r'"([^"\n]{12,})"', st):
                    n = text.count(q)
                    if n != 1:
                        print(f"  step {num}: quoted text occurs {n} times in {files[0].name}: \"{q[:60]}\""); found += 1
            for c in re.findall(r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve) (recorded runs|runs|entries|Tasks|Plans|commits|steering|guiding|findings|files)\b", st):
                print(f"  step {num}: count to confirm by a command: {c[0]} {c[1]}")
    print(f"Findings: {found}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"NOTICE plancheck stopped: {e}")
