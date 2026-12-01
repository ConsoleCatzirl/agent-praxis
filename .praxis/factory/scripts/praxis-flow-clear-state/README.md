# Script: praxis-flow-clear-state

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

End a Flow run: refuse unless the run is complete and committed, clear its state, and commit `Clear state` with the run's summary.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/praxis-flow-clear-state/praxis-flow-clear-state.py [--root ROOT] [--body FILE|-] [--trailer LINE ...] [--dry-run]`. Refuses (exit 1, the findings on stdout) when `state.py check complete` reports any finding or the repository has any uncommitted change. The commit body is FILE (the summary `praxis-flow-report` wrote; `-` reads stdin), or else is built from the state: each Plan with its status and Result, then each Task with its status. Each `--trailer` is appended after a blank line. Removes the items with `clear/clear.py`, then commits `state/` with the subject `Clear state`. With no state items it commits nothing. `--dry-run` prints the message and the files to remove and changes nothing. Never pushes.

## Files

- `praxis-flow-clear-state.py`
- `test_praxis-flow-clear-state.py`

## Tests

`python3 -I .praxis/factory/scripts/praxis-flow-clear-state/test_praxis-flow-clear-state.py` (7 tests on temporary git repositories: empty state, a complete run with a built body, a body file with a trailer, a body from stdin, an incomplete run, an uncommitted change, a dry run).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, the commit messages it writes stop matching `CLAUDE.md` ("Clear state", with the iteration's summary as the body), or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Practice: Right-Size a Task to the Least Powerful Machine That Does It
- Practice: Commit Each Logical Change When It Is Complete and Checked

Ambiguous:
- none known

Contradictory:
- none known
