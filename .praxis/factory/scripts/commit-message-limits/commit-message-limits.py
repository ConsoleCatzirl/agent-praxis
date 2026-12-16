#!/usr/bin/env python3
"""commit-message-limits.py FILE

Check a commit message file against the OpenStack-style limits: a subject of at most 50 characters
with no trailing period, a blank second line, and body lines of at most 72 characters. A line that starts with `#` is
a comment and is not read; a body line that is too long only because of one unbreakable word (a path or a URL) is
allowed. Prints each problem to stderr and exits 1; a missing or unreadable file, or an empty message, is not checked
and exits 0 (fail open). It also warns, on stderr and without changing the exit status, of a body line that has the shape
of a list of three or more without the comma before the final "and" or "or" (the serial comma); the shape is
a heuristic and can fire on a phrase that is not a list. Used as git's commit-msg hook through `.githooks/commit-msg`;
bypass with `git commit --no-verify`."""
import re
import sys

SUBJECT, BODY = 50, 72
SERIAL = re.compile(r", [^,;:.()]{1,40} (?:and|or) ")


def message_lines(text):
    lines = [l for l in text.split("\n") if not l.startswith("#")]
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def warnings(text):
    return [f"line {n}: a list of three or more may lack the comma before \"and\" or \"or\""
            for n, l in enumerate(message_lines(text), 1) if n > 2 and SERIAL.search(l)]


def problems(text):
    lines = message_lines(text)
    if not lines:
        return []
    out = []
    subject = lines[0]
    if subject.startswith("Merge "):
        return out
    if len(subject) > SUBJECT:
        out.append(f"line 1: the subject is {len(subject)} characters, over {SUBJECT}")
    if subject.endswith("."):
        out.append("line 1: the subject ends in a period")
    if len(lines) > 1 and lines[1].strip():
        out.append("line 2: must be blank")
    for n, l in enumerate(lines[2:], 3):
        last = l.strip().rsplit(" ", 1)[-1]
        unbreakable = "/" in last and len(l.rstrip().rsplit(" ", 1)[0] if " " in l.strip() else "") <= BODY  # long only because of one path or URL at its end
        if len(l) > BODY and not unbreakable:
            out.append(f"line {n} is {len(l)} characters, over {BODY}")
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: commit-message-limits.py FILE", file=sys.stderr)
        return 0
    try:
        text = open(argv[1], encoding="utf-8").read()
    except OSError as e:
        print(f"commit-message-limits: not checked ({e})", file=sys.stderr)
        return 0
    found = problems(text)
    for p in found:
        print(f"commit-message-limits: {p}", file=sys.stderr)
    for w in warnings(text):
        print(f"commit-message-limits: warning: {w}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
