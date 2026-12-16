# Script: pre-push-fast-forward

Script created: 2026-12-16T12:05:00-08:00
Script modified: 2026-12-16T12:05:00-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Refuse any push to origin that is not a fast-forward, so that a push can never rewrite or delete history on the shared bare repository.

## Origin

Part of the template's script set.

## Interface

Event: git's pre-push, for a push to the remote named origin (any other remote is ignored). This is a script, not an agent hook. Git runs the shim `.githooks/pre-push`, which runs `python3 -I .praxis/factory/scripts/pre-push-fast-forward/pre-push-fast-forward.py REMOTE URL` with the update lines on stdin (local ref, local commit, remote ref, remote commit).
- Allowed: a new ref; a fast-forward; a push that changes nothing.
- Refused, with the ref named on stderr and exit 1: a deletion of a remote ref; an update whose remote commit is not an ancestor of the pushed commit (a forced rewrite); an update whose remote commit this repository does not have (fetch first); a line it cannot read; a crash. It blocks on a doubt, since blocking is the point. A tag moved to another commit is refused as a non-fast-forward.
- It reads with `git merge-base --is-ancestor` only; it never writes, pushes or fetches.
- Bypass: `git push --no-verify`.

**Install.** In each clone that pushes to origin, set `core.hooksPath` to the directory of the shim: `git config core.hooksPath .githooks` (a per-clone setting, not tracked). Check with `git config --get core.hooksPath`. A new clone has no hook until it is set.

## Files

- `pre-push-fast-forward.py`: the hook
- `test_pre_push_fast_forward.py`: the test
- `.githooks/pre-push` (at the project root, not here): the shim git runs

## Tests

`python3 -I .praxis/factory/scripts/pre-push-fast-forward/test_pre_push_fast_forward.py` (scratch bare repositories, real git pushes with the hook installed): a new branch, a fast-forward, and a no-change push allowed; a forced rewrite refused (the ref named, origin unchanged); a deletion refused (the ref still there); a remote commit the pusher lacks refused even when forced; a push to another remote not checked; an unreadable line refused for origin and ignored for another remote. Prints ok.

## Conditions for Revision

It refuses a push that should go (for example a legitimate push from a shallow clone), it lets a rewrite through, or an override other than `--no-verify` is wanted.

## Domain Alignment

Reinforcing:
- Value: Reliability
- Practice: Verify Generated Output Before Committing

Ambiguous:
- none known

Contradictory:
- none known
