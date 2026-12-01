---
name: praxis-flow-clear-state
description: Clear previous praxis state
confidence: High
complexity: Structural
implements:
  - Clear Praxis State
---

# Skill: Praxis Clear

Prepare a new Praxis Flow run by clearing out previous state in `.praxis/state/`.

## Origin
Praxis Template

## Purpose
Remove previous state in preparation for the next Flow iteration

## When to Use
After recording and reporting a Flow iteration, and occassionally abandoning state to start fresh.

## How it Works
The script [.praxis/factory/scripts/praxis-flow-clear-state/praxis-flow-clear-state.py](../../../.praxis/factory/scripts/praxis-flow-clear-state/praxis-flow-clear-state.py) does the whole procedure: it refuses unless the run is complete (`state.py check complete`) and `.praxis/` has no uncommitted change, removes every Task, Plan, Prediction, Outcome, and Analysis (keeping the README and list files), and commits `Clear state` with the run's summary as the body. The skill is the entry point the Flow names; it is Structural by the script it runs.

## Requirements
State has been recorded and reported

## Inputs
None

## Procedure
1. Write the run's summary from `praxis-flow-report` to a file in the scratchpad directory; when there is none (the user asked to abandon the run), skip this step and the script builds the body from the state.
2. Run `python3 -I .praxis/factory/scripts/praxis-flow-clear-state/praxis-flow-clear-state.py --body FILE`, adding `--trailer "<line>"` for each commit attribution line the session asks for, and leaving out `--body` when step 1 was skipped. Run it with `--dry-run` first when unsure what it will remove.
3. If the script refuses, stop: remove and commit nothing by hand, report the findings it printed (the items not in a stage that is cleared, the missing Outcomes or Analyses, or the uncommitted paths), and return to `praxis-flow-entry`.

## Output
Empty state

## Success Criteria
No live iteration-specific state, and a `Clear state` commit whose body is the run's summary.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
