# Script: statuscheck

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Check that each lifecycle's Stages list equals its Stage Flow, and that `<Status> <Item>` phrases in skills name a stage of that item's lifecycle.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/statuscheck/statuscheck.py [--root ROOT]`. Prints findings and `Findings: N`; exit 1 if any.

Reads every skill through `install.skill_files`, installed ones included, and names an installed skill's file as `factory/skills/<name>/SKILL.md`.

## Files

- `statuscheck.py`

## Tests

Run it on the live tree.

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
