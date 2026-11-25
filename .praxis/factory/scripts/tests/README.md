# Script: tests

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Run the tests of every factory script in one call, in parallel, and count the failures.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/tests/tests.py [--scripts DIR] [--jobs N]`. Runs each `factory/scripts/*/test_*.py` with `python3 -I`, N at a time (default: the CPUs); a test fails on a non-zero exit or after 300 s. Prints each failing test's path and last lines, `Tests: P passed, F failed` and `Findings: F`; exit 1 if any failed. `checks.py` runs it. Read only.

## Files

- `tests.py`
- `test_tests.py`

## Tests

`python3 -I .praxis/factory/scripts/tests/test_tests.py` (3 tests with fake test files: all pass, a failure counted with its output, none). On the real tree: 20 test files pass in about 15 s.

## Conditions for Revision

The test files change their naming, or the run grows slow enough that `checks.py` should run the tests only on request.

## Domain Alignment

Reinforcing:
- Practice: Verify Generated Output Before Committing
- Practice: Commit Each Logical Change When It Is Complete and Checked

Ambiguous:
- none known

Contradictory:
- none known
