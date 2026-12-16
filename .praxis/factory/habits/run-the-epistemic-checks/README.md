# Habit: Run the Epistemic Checks

Habit created: 2026-12-16T13:10:00-08:00
Habit modified: 2026-12-16T13:10:00-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Run the mechanical checks of domain fit and of the alignment graph.

## Origin

Steps 1 and 3 of `praxis-assess-epistemics`.

## Procedure

1. Script: [.praxis/factory/scripts/domainfit/domainfit.py](../../scripts/domainfit/domainfit.py) (items whose form does not fit their domain)
2. Script: [.praxis/factory/scripts/aligncheck/aligncheck.py](../../scripts/aligncheck/aligncheck.py) (the alignment graph)

## Interface

Takes nothing. Gives `Candidates: N` (domainfit) and `Findings: N` (aligncheck) with their lines; read only.

## Tests

Run once as written from this tree (2026-12-16, `python3 -B -I`), each step exit 0: `domainfit` printed `Candidates: 8`, and `aligncheck` printed `Findings: 0`.

## Conditions for Revision

A script it names changes its interface or is retired, or the skills that name it stop running the scripts together.

## Domain Alignment

Reinforcing:
- Value: Reliability
- Practice: Right-Size a Task to the Least Powerful Machine That Does It

Ambiguous:
- none known

Contradictory:
- none known
