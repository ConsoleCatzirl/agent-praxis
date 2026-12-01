"""praxis-flow-clear-state.py: end a Praxis Flow run - check it is complete, clear its state, and commit `Clear state`.

Usage (run as `python3 -I`; ROOT defaults to the .praxis that holds this script):
  praxis-flow-clear-state.py [--root ROOT] [--body FILE] [--trailer LINE ...] [--dry-run]
It refuses (exit 1, the reasons on stdout and stderr) when `state.py check complete` reports a finding, or when ROOT's git
repository has any uncommitted change, so that every state item is in history before it is removed. The commit body is the
text of FILE (`-` for stdin), the run's summary written by praxis-flow-report, or else built from the state: each Plan with its
status and Result, then each Task with its status. Each --trailer line is appended after a blank line. It removes the items with
`clear/clear.py` and commits the removal under `state/` with the subject `Clear state`. With no state items it prints so and
does not commit. --dry-run prints the message and the files and changes nothing. It never pushes.
"""
import argparse
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / name / f"{name}.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


state, clear = load("state"), load("clear")


def git(root, *args, check=True):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=check)


def built_body(root):
    analyses = {}
    for name, _, text in state.items(root, "analysis").values():
        m = re.search(r"(?m)^Plan: (.*?)\s*$", text); r = re.search(r"(?m)^Result: (.*?)\s*$", text)
        if r:  # an Analysis names its Plan in its heading and its `Plan:` line
            analyses[state.slug(name)] = r.group(1)
            if m:
                analyses[state.slug(m.group(1))] = r.group(1)
    lines = ["Plans:"]
    for s, (name, st, _) in state.items(root, "plan").items():
        res = analyses.get(state.slug(name)) or analyses.get(s)
        lines.append(f"- {name} ({st}{', ' + res if res and not res.startswith('[') else ''})")
    lines += ["", "Tasks:"] + [f"- {name} ({st})" for name, st, _ in state.items(root, "task").values()]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(HERE.parents[2]))
    ap.add_argument("--body"); ap.add_argument("--trailer", action="append", default=[]); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(); root = Path(a.root).resolve()
    findings = state.complete_findings(root)
    dirty = [ln for ln in git(root, "status", "--porcelain", "--untracked-files=all", "--", ".").stdout.splitlines() if ln.strip()]
    if findings or dirty:
        for f in findings:
            print(f)
        for d in dirty:
            print(f"uncommitted: {d}")
        print(f"refused: the run is not complete ({len(findings)}) or has uncommitted changes ({len(dirty)}); state is not cleared",
              file=sys.stderr)
        sys.exit(1)
    if not any(state.items(root, k) for k in state.KINDS):
        print("state is already clear; nothing to commit")
        return
    body = (sys.stdin.read() if a.body == "-" else Path(a.body).read_text()) if a.body else built_body(root)
    message = "Clear state\n\n" + body.strip() + ("\n\n" + "\n".join(a.trailer) if a.trailer else "") + "\n"
    removed = clear.clear(root, dry_run=a.dry_run)
    if a.dry_run:
        print(message + "\n" + "\n".join(f"would remove {r}" for r in removed))
        return
    git(root, "add", "-A", "--", "state")
    subprocess.run(["git", "-C", str(root), "commit", "-q", "-F", "-"], input=message, text=True, check=True)
    print(f"cleared {len(removed)} state item(s); committed {git(root, 'rev-parse', '--short', 'HEAD').stdout.strip()} Clear state")


if __name__ == "__main__":
    main()
