# Script: flow-signals

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Report from the git history of `.praxis` what each recorded run's state and commits say: Plans by status and revised, First-Pass Plan Approval, Results and their consistency with the Surprises, Surprises, items missing template fields, Tracking Freshness, Stage Commits, Self-Work Share (commits in the outer repositories), Complexity Spread, and Recurring Misalignment (domain items named in Domain Misalignment); then totals; and on request the check scripts' finding counts (Structural Debt). The Signals in [.praxis/tracking/signals/](../../../tracking/signals/) name it as their metric.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/flow-signals/flow-signals.py [--root ROOT] [--since REV] [--checks] [--current [--write]]`. `--current` reads the run in progress at HEAD as if it ended there (it makes an unreferenced commit whose parent is HEAD to stand in for the run's `Clear state`; no ref or file changes; uncommitted changes are not seen); `--write`, with `--current`, appends one dated line for the run to the Values of each Signal it computes (Structural Debt only with `--checks`), and prints `Signal values written: N`. A recorded run ends at a `Clear state` commit and is read from its parent; its commits are those after the previous `Clear state` (for the first run after the restructure that range includes the carry-over commits). Result Consistency follows the definitions in `state/analyses/README.md` (Accurate: no Surprises and nothing Unfulfilled; Helpful and Inaccurate: Surprises only; Incomplete: Unfulfilled only; Harmful: any). Self-Work Share counts the commits of the outer repositories (the project repository and each project repository) between the run's first commit and its `Clear state`, leaving out a commit whose paths are all under `.claude/` (Flow work). Tracking Freshness also counts the lines added to [.praxis/tracking/signals/](../../../tracking/signals/). `--checks` runs hygiene, tmplcheck, statuscheck, lifecyclecheck, layoutcheck, refcheck, termcheck, complexitycheck and aligncheck on the current tree. Runs from before the per-item state layout are skipped and counted. Read only, except `--write`.

## Files

- `flow-signals.py`
- `test_flow_signals.py`

## Tests

`python3 -I .praxis/factory/scripts/flow-signals/test_flow_signals.py` (two scratch repositories with one recorded run each: revisions and chains, Result Consistency both ways, tracking rows, own and folded stage commits, Complexity Spread, Recurring Misalignment).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
