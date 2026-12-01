# Script: plan-counts

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Compute each factory product's plan and revision counts from history: the Plans that used it in its current revision and over all revisions, and how many revisions it has had.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/plan-counts/plan-counts.py [--root ROOT] [--current] [--write]`. For each row of `tracking/confidence/{skills,scripts,habits,hooks,agents,tools}.csv`:
- `version`: MAJOR.MINOR.PATCH (semver), 1.0.0 at the creating commit; then a commit with `Revision: breaking` is major, one with `Revision: feature` (or the earlier `Revision: major`) minor, and any other a patch; a commit before `MAJOR_SINCE` is minor; only a commit that changed the product's requirements, inputs, procedure or outputs is a revision: lines in a Markdown file's Requirements, Inputs, Procedure, Output(s) or Interface section, an agent definition's body or its `model:`, `effort:` or `tools:` line, or any line of another file but a test (`test_*`); a change elsewhere (Purpose, Origin, Tests, Notes, Evidence Notes, Domain Alignment, a description), or of only `Status:`, `Confidence:`, `confidence:` or `... modified:` lines, is none. An installed product's project files count: a directory moved there (its commits after the move), or a file symlinked there, such as an agent's definition (its commits but the one that wrote it). `--write` renames a `revision-count` column to `version`.
- `total-plan-count`: the Plans that used it in the recorded runs that end after its creation; `current-plan-count`: those in runs that end after its last major (breaking) revision or its creation (by commit ancestry in `.praxis`, by time in the project).
- A Plan used a product when its `Skill:` field names it, or the Plan, its Prediction, Outcome or Analysis names its path (`factory/<type>s/<name>/`), its file name (`<name>.py`, `<name>.sh`), or its name alone in backticks. A `praxis-flow-*` skill (but `praxis-flow-introspect`) and the products those skills name by path count in every Plan (an approximation). Bare names are not matched.
- `--current` also reads the run in progress at HEAD. Prints `<table> <name> <old> -> current/total/revisions` and `Changed: N`; `--write` writes the three columns, replacing `run-count` in a table that still has it. Read only otherwise. Exit 0.

Limits: a product used without being named in a Plan's records is not counted; uncommitted changes to an installed skill are not yet a revision (the project commits them at Record, after Learn); runs are granular, so Plans earlier in the run that revised a product count toward its current revision.

## Files

- `plan-counts.py`
- `test_plan_counts.py`

## Tests

`python3 -I .praxis/factory/scripts/plan-counts/test_plan_counts.py` (scratch repository: a promotion is not a revision, current and total plan counts across a revision, a product created after some runs, Flow skills and their products, `--current`, `--write` replacing `run-count`; after `MAJOR_SINCE`, a commit without the trailer is not a revision, one with `Revision: major` resets the current count, and a creation needs no trailer): ok. On the real history, 2026-11-22: 45 Plans in 10 runs; `plancheck` 45/45/2, `praxis-flow-learn` 16/45/7, `praxis-flow-clear-state` 12/21/3 (created in the third run), `praxis-flow-introspect` 2/2/10. An earlier version (`run-counts`) compared times and missed runs committed in the same second, caught by its test.

## Conditions for Revision

A count disagrees with a reading of the history (Learn's verification of automated output), or the state, tracking, or install layout changes.

## Domain Alignment

Reinforcing:
- Opinion: Automating a Task Beats Performing It
- Rule: Confidence Levels MUST Move Only on Evidence
- Value: Reliable Self-Knowledge

Ambiguous:
- none known

Contradictory:
- none known
