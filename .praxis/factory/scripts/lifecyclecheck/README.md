# Script: lifecyclecheck

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Check that each lifecycle is a valid state machine whose prose agrees with its Stage Flow: heading levels as the template gives, Stages list equal to the stage sections, every stage reachable from New and able to reach Cleared, Exit and Entry Paths equal to the Stage Flow's edges, and skill names that exist.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/lifecyclecheck/lifecyclecheck.py [--root ROOT] [--graph]`. Skips the confidence lifecycle (Levels, not Stages). A labelled exit equal to the stage itself is a confidence move within the stage and is allowed. `--graph` prints each lifecycle's edges. Prints `file: message` lines and `Findings: N`; exit 1 if any. Read only.

A skill a lifecycle names may be installed (in `.claude/skills/<name>/`) as well as in `factory/skills/`. Test: a clean lifecycle naming an installed skill.

## Files

- `lifecyclecheck.py`: the script
- `test_lifecyclecheck.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/lifecyclecheck/test_lifecyclecheck.py` (a clean lifecycle has no findings; a missing skill, an exit not in the Stage Flow, an unreachable stage, a dead end, a stage missing from the Stages list, and a wrong heading level are each found).

A note in parentheses on an Entry Paths line names no stage, even with a colon in it.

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
