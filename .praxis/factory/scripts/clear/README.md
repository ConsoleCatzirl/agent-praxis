# Script: clear

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Clear the per-run state of the Praxis Flow: remove every item in `state/<kinds>/` and reset the list files.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/clear/clear.py [--root ROOT] [--dry-run]`. Removes every item file in `state/{tasks,plans,predictions,outcomes,analyses,learnings}/` except `README.md`, and resets each `state/<kind>.md` list to its header and placeholder entry, which is an example entry written inside backticks (for tasks, one that names a file called task-name in the tasks directory) and not a link, since the file it names does not exist; a list that still holds the old linked placeholder is changed to it, a list with none gets it, and real entries (links) go; a list may use `*` or `-` bullets and keeps the one it has (the template branches' lists use `-`). Never commits.

## Files

- `__pycache__`
- `clear.py`
- `test_clear.py`

## Tests

`python3 -I .praxis/factory/scripts/clear/test_clear.py` (6 tests on temporary roots).

The placeholder entry is no longer a link, since the links check found it broken in every state list: the tests were changed first and failed on the earlier script (a clear left the old linked placeholder), and three were added (the new placeholder is kept and not doubled; a real entry is still a link and the placeholder is not; a list with `-` bullets, as the template branches' lists have, keeps its bullet). The test of praxis-flow-clear-state expects the new form after a clear.

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
