# Script: complexitycheck

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Check each Pattern's and live Plan's Complexity against the highest level of its products (the max rule), and the `complexity` column of `patterns.csv` against the files.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/complexitycheck/complexitycheck.py [--root ROOT] [--verbose]`.
- **Habits:** every step names a script, hook, tool or habit, never a skill, an agent, a Pattern or prose; there are no cycles; the declared level equals the highest of its steps and is at most Structural.
- **Skills:** the skills in `factory/skills/` and the installed ones in the workspace's `.claude/skills/<name>/`; each skill declares a level, at least the level of any habit or script its Procedure names by path.
- **Patterns:** a Pattern has no Complexity and at least one implementing skill, and its Implementing Skills agree with the skills' `implements:`.
- **Plans:** each live Plan (not a Rejected one, which the rules keep unedited) step `Pattern: <name> — Skill: <skill>` names a skill that implements the Pattern, and the Plan's Complexity is the highest of its skills.

Prints `file: message` lines and `Findings: N`; `--verbose` also prints each habit's declared and computed level. Exit 1 if any. Read only.

A live Plan's step and its Complexity are checked against the skills now and as of the start of the run (the last `Clear state` commit); a finding is kept only when the step is invalid at both times. Skills at the start are read from `.praxis` with git, and an installed skill from the workspace repository's `.claude/skills/<name>/` at its last commit before that time (for a run that began before the move-install process, a skill that was then a symlink in `.praxis`, at the target of the link); commits seconds apart in the two repositories could be read in the wrong order.

## Files

- `complexitycheck.py`: the script
- `test_complexitycheck.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/complexitycheck/test_complexitycheck.py` (6 tests on temporary roots: a consistent tree, habit faults, a habit cycle and a Qualitative habit, a skill below a product it runs, Patterns and implementers that disagree, a Plan's steps and level).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Practice: Right-Size a Task to the Least Powerful Machine That Does It
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
