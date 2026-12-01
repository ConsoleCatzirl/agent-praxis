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

`python3 -I .praxis/factory/scripts/clear/clear.py [--root ROOT] [--dry-run]`. Removes every item file in `state/{tasks,plans,predictions,outcomes,analyses}/` except `README.md`, and resets each `state/<kind>.md` list to its header and placeholder entry. Never commits.

## Files

- `__pycache__`
- `clear.py`
- `test_clear.py`

## Tests

`python3 -I .praxis/factory/scripts/clear/test_clear.py` (3 tests on temporary roots).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
