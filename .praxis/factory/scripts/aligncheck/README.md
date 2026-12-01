# Script: aligncheck

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Build the Domain Alignment graph of domain items, Patterns, and factory products, and report dangling and dead references, one-way contradictions, and confidences outside their stage's range, with candidate lists for the epistemic assessment.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/aligncheck/aligncheck.py [--root ROOT] [--candidates]`. Prints findings, a count of each kind of candidate, and `Findings: N`; with `--candidates` it lists each candidate (one-way pairs, items nothing names, Asserted items no product names, products with no alignment, Ambiguous and Contradictory pairs, overlapping names, prose summaries in place of links). Exit 1 if any finding. Read only.

Reads every skill through `install.skill_files`, installed ones included, naming an installed skill's file as `factory/skills/<name>/SKILL.md`.

## Files

- `aligncheck.py`: the script
- `test_aligncheck.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/aligncheck/test_aligncheck.py` (a consistent tree has no findings; a dangling reference, a reference to a Questioned item, a one-way contradiction, and an Asserted item at Low are each found; a one-way Reinforcing pair is listed as a candidate).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Value: Reliable Self-Knowledge
- Principle: Synthesis of Contradictions
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
