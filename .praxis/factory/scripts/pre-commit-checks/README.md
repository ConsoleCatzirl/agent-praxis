# Script: pre-commit-checks

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Before a commit to the `.praxis` repository, run every check of `checks.py` except the full test run, plus the tests of each staged script, and fail when a check is above its baseline or a test fails.

## Origin

Part of the template's script set.

## Interface

Event: a commit to the `.praxis` repository (git's pre-commit; this is a script, not an agent hook). Not installed as a git hook: the Flow's commit steps run it by path, `python3 -I .praxis/factory/scripts/pre-commit-checks/pre-commit-checks.py [--root ROOT] [--all-tests]`, and do not commit on exit 1.
- Runs `checks.py --only` every check but `tests` (about 1 s), then each `test_*.py` in `factory/scripts/<name>/` and `factory/hooks/<name>/` that has a staged file; `--all-tests` runs the full `tests` check instead (about 17 s).
- Prints the checks' lines, each test as `test ok` or `test FAILED` with its last lines, and `pre-commit-checks: ok` or `FAIL: do not commit`. Exit 0 or 1.
- Reads the working tree (stage what you check). Fails open: with no `checks.py` it says so and exits 0. Never blocks anything outside `.praxis`. Unlike a Claude Code hook it takes no event on stdin, so a malformed event does not apply.
- Read only; never commits.

## Files

- `pre-commit-checks.py`
- `test_pre_commit_checks.py`

## Tests

`python3 -I .praxis/factory/scripts/pre-commit-checks/test_pre_commit_checks.py` (scratch repository: fails open, clean, a check above its baseline, a staged script's test failing then passing, an unstaged script's test skipped): ok. On the real tree, 2026-11-22: 1.3 s; exit 1 naming `install` (the known Installed and Unstable finding) and `layoutcheck` (its own README not yet tracked), as expected before this commit. `checks.py`'s `tests` covers only [.praxis/factory/scripts/](../), so this hook's own test runs when it is staged.

## Conditions for Revision

A commit it passed breaks a check or a test (it missed something), or it refuses a commit that was sound; or it is Stable and the owner says to install it as a git hook.

## Domain Alignment

Reinforcing:
- Practice: Verify Generated Output Before Committing
- Practice: Commit Each Logical Change When It Is Complete and Checked
- Opinion: Automating a Task Beats Performing It

Ambiguous:
- none known

Contradictory:
- none known
