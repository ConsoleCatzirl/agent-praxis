# Script: state

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Change the status of a state item only as its lifecycle allows, list state items, and create one from its template.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/state/state.py [--root ROOT] list|set|new ...`. `list <kind>` prints `<name>: <status>`. `set <kind> <name> <status>` writes the status if the Stage Flow of the lifecycle gives that transition. `new <kind> <name> [--status S] [--field Label=value]` creates `state/<kinds>/<slug>.md` from the template and appends it to the list; a prediction, outcome or analysis gets `Plan: <name>` unless `--field Plan=` is given. `check reflect` is the gate of Learn, Record and Report: it prints each Task that is neither Rejected nor listed under `Tasks:` in a Plan that is not Rejected, and each Plan that is neither Rejected nor has an Outcome (matched by the Outcome's heading or `Plan:` line), and refuses when there is any. `check complete` is the gate of clearing (`praxis-flow-verify-state`, `praxis-flow-clear-state`): it prints each item whose status is not one the lifecycle's Stage Flow clears from (read from the `-> Cleared` lines), each Plan with no Prediction, and each Plan that is not Rejected with no Outcome or no Analysis, together with the findings of `check reflect`, and refuses when there is any; with no items it prints `ok: no state items`. `next` prints the skill of the next stage and the case of `praxis-flow-entry` that chose it (cases 2-11; cases 5 and 6 also route a Plan written mid-run, and case 7 also holds when some Plans are already Completed), or `none`. The stage-end moves check every move against the lifecycles before writing any: `act <plan>` (after the Outcome's text is written: Prediction Actualized, the Plan's Tasks and the Plan Completed; Bypassed items stay), `analyze <plan>` (after the Analysis has its Result: the Predictions of the Plan and of the Rejected Plans its Notes name, and the Outcome, Analyzed), `bypass <plan> <task>...` (a Bypassed Plan listing the Tasks at Trivial, its Bypassed Prediction and Outcome, the Tasks Approved then Completed), and `verdict <plan> approve|revise|reject [--note N]` (revise and reject need a note, written into the Plan as `Revise: N` or `Reject: N`; reject also rejects the Plan's Tasks). Exit 1 with `refused: <why>` on a refusal. Never commits.

`act <plan>` completes each Task its Plan lists only when no other live Plan (not Rejected, not Completed) lists it, so a Task shared by several Plans is Completed by the last of them. `act` on a Plan that is already Completed moves nothing and does not refuse.

`next` asks git whether `.praxis` has uncommitted changes with `git status --porcelain -- .`, limited to `.praxis`: when `.praxis` is a directory of the project's repository, git run there lists the whole repository, so an uncommitted `CLAUDE.md` or `.claude/` would make every run look unfinished.

## Files

- `state.py`
- `test_state.py`

## Tests

`python3 -I .praxis/factory/scripts/state/test_state.py` (14 tests on temporary roots: `next` through every case it decides, the stage-end moves and their refusals; `check complete` on a full run, a Rejected Plan, and the two recorded runs read from git; and the run of 2026-11-22 in which seven Tasks had no Plan, with copies of the real lifecycles and templates).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
