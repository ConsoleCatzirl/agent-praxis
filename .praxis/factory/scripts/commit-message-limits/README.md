# Script: commit-message-limits

Script created: 2026-12-16T11:54:39-08:00
Script modified: 2026-12-16T11:54:39-08:00

Status: Unstable

Confidence: Low

Complexity: Regex

## Purpose

Check a commit message file against the subject limit of 50 characters and the body limit of 72, and warn of a body line that looks like a list without the serial comma, for use as a git commit-msg hook.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/commit-message-limits/commit-message-limits.py FILE`: reads a commit message file (git's commit-msg hook hands it the path).
- Refused, each problem on stderr and exit 1: a subject over 50 characters; a subject that ends in a period; a second line that is not blank; a body line over 72 characters.
- Allowed: a line starting with `#` (a comment); a body line over 72 that is long only because of one unbreakable word (a path or a URL: its last word holds a `/` and the text before it is at most 72); a line of ordinary words whose last word crosses 72 is refused; a subject starting with `Merge `.
- Warned, each on stderr as `commit-message-limits: warning: line N: …` and never changing the exit status: a body line (line 3 on) that has the shape of a list of three or more without the comma before the final "and" or "or" (the serial comma), found by the pattern `, <1 to 40 characters with no comma, semicolon, colon, period, or bracket> and ` (or `or`). It is a heuristic and can fire on a phrase that is not a list: a number range ("between 0 and 5"), a two-item phrase inside a clause, or a quotation that holds a comma.
- Fails open (exit 0, a note on stderr): a missing or unreadable file, no argument, an empty message.
- Bypass: `git commit --no-verify`.

**Install.** A project sets `core.hooksPath` to `.githooks` with `git config core.hooksPath .githooks` (as for `pre-push-fast-forward`); the shim `.githooks/commit-msg` runs this script with git's arguments. A clone that does not set the path does not run it.

## Files

- `commit-message-limits.py`: the check
- `test_commit_message_limits.py`: the test
- `.githooks/commit-msg` (at the project root, not here): the shim git runs

## Tests

`python3 -I .praxis/factory/scripts/commit-message-limits/test_commit_message_limits.py` (12 tests: a good message; a subject of 50 and of 51; a trailing period; a second line that is not blank; a body line of 72, of 74 and of 79; a 73-character line of ordinary words refused and a long URL allowed; an unbreakable path line; comment lines; a list without the serial comma warned of with exit 0, and with a limit problem still exit 1; a list with the comma and no warning; a missing file; a real `git commit` with a 60-character subject refused and one with 40 committed, in a scratch repository).

## Conditions for Revision

Subjects repeatedly cannot be kept to 50 characters (the limits are revised), a legitimate message is refused (for example a quotation or a command line that cannot be broken), or git's hook interface changes; or the serial-comma warning is wrong too often to be read (it can fire on a number range, a two-item phrase inside a clause, or a quoted comma), when the pattern is narrowed or the warning is dropped.

## Domain Alignment

Reinforcing:
- none known

Ambiguous:
- none known

Contradictory:
- none known
