# Habit: Run the Semantic Checks

Habit created: 2026-12-16T13:10:00-08:00
Habit modified: 2026-12-16T13:10:00-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Run the mechanical checks of terms, status words, lifecycle graphs and complexity levels.

## Origin

Steps 1, 3, 5 and 7 of `praxis-assess-semantics`.

## Procedure

1. Script: [.praxis/factory/scripts/termcheck/termcheck.py](../../scripts/termcheck/termcheck.py) (retired terms and definition sites; `--definitions`)
2. Script: [.praxis/factory/scripts/statuscheck/statuscheck.py](../../scripts/statuscheck/statuscheck.py) (status words against the lifecycles)
3. Script: [.praxis/factory/scripts/lifecyclecheck/lifecyclecheck.py](../../scripts/lifecyclecheck/lifecyclecheck.py) (the lifecycle graphs)
4. Script: [.praxis/factory/scripts/complexitycheck/complexitycheck.py](../../scripts/complexitycheck/complexitycheck.py) (levels, habits, Patterns and their skills)

## Interface

Takes nothing (`--definitions` for termcheck). Gives each check's lines and `Findings: N`; read only.

## Tests

Run once as written from this tree (2026-12-16, `python3 -B -I`), each step exit 0 and `Findings: 0`: `termcheck`, `statuscheck`, `lifecyclecheck` and `complexitycheck`.

## Conditions for Revision

A script it names changes its interface or is retired, or the skills that name it stop running the scripts together.

## Domain Alignment

Reinforcing:
- Value: Reliability

Ambiguous:
- none known

Contradictory:
- none known
