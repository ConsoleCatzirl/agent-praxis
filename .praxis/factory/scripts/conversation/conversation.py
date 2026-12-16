#!/usr/bin/env python3
"""conversation.py [--since REV|ISO] [--project PATH] [--max-reply N] [--no-replies]

The conversation of a run, read-only, for praxis-learn and praxis-introspect: the user's prompts
(in full) and the agent's text replies (truncated), in order, starting with the prompt that led
to the run's first Tasks.

That prompt is the last prompt in Claude Code's prompt history
(`${CLAUDE_CONFIG_DIR:-~/.claude}/history.jsonl`) for the project at or before the time of REV,
the run's first commit after the previous `Clear state` commit, its Decompose commit, in the .praxis
repository (that commit comes after the prompt arrives, so "since the commit" would miss it; the
state is cleared at the end of a run, so the `Clear state` commit before a run is the previous run's
end and does not follow the prompt). --since may also be an ISO-8601 time.
Prompts come from history.jsonl (it holds typed prompts, /btw questions and queued mid-run
messages). Replies come from the session transcripts in
`${CLAUDE_CONFIG_DIR:-~/.claude}/projects/<project path with / as ->/*.jsonl`: assistant entries'
text blocks only; thinking, tool calls and tool results are skipped.

Prints a header, then one block per item: `PROMPT <time> <session>` or `REPLY <time> <session>`
and the text. Fails soft: a missing file is said and the rest is still printed.
"""
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

PRAXIS = Path(__file__).resolve().parents[3]

def commit_time_ms(rev):
    try:
        t = datetime.datetime.fromisoformat(rev)
    except ValueError:
        out = subprocess.run(["git", "-C", str(PRAXIS), "log", "-1", "--format=%cI", rev],
                             capture_output=True, text=True, check=False).stdout.strip()
        if not out:
            sys.exit(f"conversation: {rev} is neither an ISO time nor a revision of {PRAXIS}")
        t = datetime.datetime.fromisoformat(out)
    if t.tzinfo is None:
        t = t.astimezone()
    return int(t.timestamp() * 1000)

def iso_ms(s):
    return int(datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() * 1000)

def fmt(ms):
    return datetime.datetime.fromtimestamp(ms / 1000).astimezone().isoformat(timespec="seconds")

def main(argv):
    arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
    project = arg("--project", str(PRAXIS.parent))
    max_reply = int(arg("--max-reply", "300"))
    replies = "--no-replies" not in argv
    cfg = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
    since = commit_time_ms(arg("--since")) if "--since" in argv else 0

    prompts = []
    hist = cfg / "history.jsonl"
    if not hist.is_file():
        print(f"conversation: no prompt history at {hist}")
    else:
        for line in hist.read_text(errors="replace").splitlines():
            try:
                e = json.loads(line)
                text, at, where = e["display"], int(e["timestamp"]), e.get("project", "")
            except (ValueError, KeyError, TypeError):
                continue
            if where == project:
                prompts.append((at, e.get("sessionId", "?")[:8], text.strip()))
    prompts.sort()
    start = since
    if since:
        before = [p for p in prompts if p[0] <= since]
        start = before[-1][0] if before else since
        if before:
            print(f"conversation: starting prompt {fmt(start)} (last prompt at or before {fmt(since)})")
        else:
            print(f"conversation: no prompt at or before {fmt(since)}; starting at that time")
    else:
        print("conversation: from the beginning of the recorded history")
    items = [(at, "PROMPT", sid, text) for at, sid, text in prompts if at >= start]

    if replies:
        tdir = cfg / "projects" / project.replace("/", "-")
        files = sorted(tdir.glob("*.jsonl")) if tdir.is_dir() else []
        if not files:
            print(f"conversation: no session transcripts in {tdir}; replies omitted")
        for f in files:
            for line in f.read_text(errors="replace").splitlines():
                try:
                    e = json.loads(line)
                    if e.get("type") != "assistant":
                        continue
                    at = iso_ms(e["timestamp"])
                    blocks = e["message"]["content"]
                except (ValueError, KeyError, TypeError):
                    continue
                if at < start or not isinstance(blocks, list):
                    continue
                text = "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text").strip()
                if text:
                    cut = text if len(text) <= max_reply else text[:max_reply].rstrip() + " [...]"
                    items.append((at, "REPLY", e.get("sessionId", "?")[:8], cut))
    for at, kind, sid, text in sorted(items, key=lambda i: (i[0], i[1] != "PROMPT")):
        body = "\n".join("    " + l for l in text.splitlines()) or "    "
        print(f"{kind} {fmt(at)} {sid}\n{body}")
    print(f"conversation: {sum(1 for i in items if i[1]=='PROMPT')} prompts, {sum(1 for i in items if i[1]=='REPLY')} replies")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
