# Script: checks

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Run the factory's check scripts in one call, and fail when any count rises above its recorded baseline.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/checks/checks.py [--only NAME,...] [--update-baseline]`. Runs hygiene, tmplcheck, complexitycheck, refcheck, install, termcheck, statuscheck, lifecyclecheck, layoutcheck, aligncheck, links and tests (every script's tests) (or the named ones), and prints one line per check: `name N`, with `(baseline B)` when B is not 0, and `ABOVE BASELINE` or `ERROR` (no count printed). The output of each check above its baseline or in error follows. Exit 1 when any is, else 0. `baseline.csv` (`check,count`) holds the accepted counts; `--update-baseline` writes the current ones, to be committed with the reason. `--scripts` and `--baseline` point elsewhere, for tests. Not run: `domainfit` (it lists candidates, not findings) and `plancheck` (Plans, at Plan time). Never commits.

## Files

- `baseline.csv`
- `checks.py`
- `test_checks.py`

## Tests

`python3 -I .praxis/factory/scripts/checks/test_checks.py` (6 tests with fake checks: all clean, above baseline with the check's output, at baseline, a check that crashes, `--only` and an unknown name, `--update-baseline`).

## Conditions for Revision

A check is added to or removed from the factory, a check's last line changes form, or the baseline hides a finding that should have been fixed.

## Domain Alignment

Reinforcing:
- Practice: Commit Each Logical Change When It Is Complete and Checked
- Practice: Verify Generated Output Before Committing
- Practice: Filter Command Output to What Is Needed

Ambiguous:
- none known

Contradictory:
- none known
