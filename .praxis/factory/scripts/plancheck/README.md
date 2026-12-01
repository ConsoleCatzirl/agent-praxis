# Script: plancheck

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Give `praxis-flow-plan` a mechanical check of a Plan's text before it is committed: paths resolve, quoted edit anchors occur exactly once, stated counts are listed to confirm.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/plancheck/plancheck.py [--root ROOT] [--plan NAME]`. Checks each Proposed Plan in `state/plans/`, or the one named. Read only; fails soft; exit 0.

## Files

- `plancheck.py`

## Tests

Run `python3 -I .praxis/factory/scripts/plancheck/test_plancheck.py` (a scratch Plan: a missing path is reported, including a name that looks like a branch of the former project process; a template or Claude branch of the Praxis project is not).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
