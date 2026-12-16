#!/usr/bin/env python3
"""btw.py [--since TIME] [--project PATH]

The owner's BTWs: each `/btw` side question that Claude Code recorded in its prompt history,
`${CLAUDE_CONFIG_DIR:-~/.claude}/history.jsonl`, for the project (default: the project this
.praxis lives in), at or after TIME. TIME is an ISO-8601 time, or a revision of the .praxis
repository (its commit time; `--since $(git -C .praxis log -1 --format=%h --grep='^Clear state')`
is the end of the previous run, so the start of this one; before 2026-11-19 it was made after the run's first prompt). Read only. Only the questions are recorded there, not the answers, so a
review can say what was asked and what followed, not what was answered.

Prints one line per BTW: its time, its session, the question. Fails soft: a missing file, a
line that is not JSON, or an entry without the fields is skipped, and a missing file is said.
"""

import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

PRAXIS = Path(__file__).resolve().parents[3]


def since_ms(arg):
    try:
        t = datetime.datetime.fromisoformat(arg)
    except ValueError:
        out = subprocess.run(["git", "-C", str(PRAXIS), "log", "-1", "--format=%cI", arg],
                             capture_output=True, text=True, check=False).stdout.strip()
        if not out:
            sys.exit(f"btw: {arg} is neither an ISO time nor a revision of {PRAXIS}")
        t = datetime.datetime.fromisoformat(out)
    if t.tzinfo is None:
        t = t.astimezone()
    return int(t.timestamp() * 1000)


def main(argv):
    since, project = 0, str(PRAXIS.parent)
    if "--since" in argv:
        since = since_ms(argv[argv.index("--since") + 1])
    if "--project" in argv:
        project = argv[argv.index("--project") + 1]
    history = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "history.jsonl"
    if not history.is_file():
        print(f"btw: no prompt history at {history}")
        return 0
    n = 0
    for line in history.read_text(errors="replace").splitlines():
        try:
            e = json.loads(line)
            text, at, where = e["display"], int(e["timestamp"]), e.get("project", "")
        except (ValueError, KeyError, TypeError):
            continue
        if where != project or at < since or not text.lstrip().startswith("/btw"):
            continue
        when = datetime.datetime.fromtimestamp(at / 1000).astimezone().isoformat(timespec="seconds")
        print(f"{when} {e.get('sessionId', '?')[:8]} {text.strip()[4:].strip()}")
        n += 1
    if n == 0:
        print("btw: none")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
