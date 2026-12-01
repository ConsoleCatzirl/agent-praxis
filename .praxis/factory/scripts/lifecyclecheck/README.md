# Script: lifecyclecheck

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Check that each lifecycle is a valid state machine whose prose agrees with its Stage Flow: heading levels as the template gives, Stages list equal to the stage sections, every stage reachable from New and able to reach Cleared, Exit and Entry Paths equal to the Stage Flow's edges, and skill names that exist.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/lifecyclecheck/lifecyclecheck.py [--root ROOT] [--graph]`. Skips the confidence lifecycle (Levels, not Stages) and the flow lifecycle (phases). Reads the wording of the file's family: a state lifecycle has `### Entry Skills` and `### Exit Skills` by source and target stage, whose sources and targets must be the Stage Flow's edges and whose skills must agree on both sides of an edge; a domain lifecycle (assertion, evidenced, factory) has `### Entry Paths` and `### Exit Paths` as grammars. A file with the other family's wording is reported. A labelled exit equal to the stage itself is a confidence move within the stage and is allowed. `--graph` prints each lifecycle's edges. Prints `file: message` lines and `Findings: N`; exit 1 if any. Read only.

A skill a lifecycle names may be installed (in `.claude/skills/`) as well as in [.praxis/factory/skills/](../../skills/). Test: a clean lifecycle naming an installed skill. Tests: a clean lifecycle of each family, 11 planted defects in a state lifecycle and 5 in a domain lifecycle.

## Files

- `lifecyclecheck.py`: the script
- `test_lifecyclecheck.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/lifecyclecheck/test_lifecyclecheck.py` (a clean lifecycle has no findings; a missing skill, an exit not in the Stage Flow, an unreachable stage, a dead end, a stage missing from the Stages list, and a wrong heading level are each found).

A note in parentheses on an Entry Paths line names no stage, even with a colon in it (Plan: Teach the checks branch names and stage notes, 2026-11-23).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Rule: Every Prompt MUST Follow the Flow

Ambiguous:
- none known

Contradictory:
- none known
