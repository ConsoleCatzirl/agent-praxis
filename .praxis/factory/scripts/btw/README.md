# Script: btw

Script created: 2026-12-16T12:15:00-08:00
Script modified: 2026-12-16T12:15:00-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

List the owner's BTWs for this project since a time, so that praxis-flow-analyze can say what each run's BTWs led to and praxis-flow-introspect can find the ones never followed up.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/btw/btw.py [--since <ISO time | .praxis revision>] [--project PATH]`. One line per BTW: its time, its session, the question; `btw: none` when there is none. Read only; it fails soft on a missing file or an entry it cannot read.

Limits:
`history.jsonl` is Claude Code's file, not the project's, and its format may change. Only the questions are there: a review says what was asked and what followed, not what was answered. Quote only a BTW's text into `.praxis/state/`, nothing else of the file.

## Files

- `btw.py`

## Tests

No test file. Smoke run from this tree (2026-12-16): `python3 -B -I .praxis/factory/scripts/btw/btw.py --since 2026-12-16` printed `btw: none` and exited 0.

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
