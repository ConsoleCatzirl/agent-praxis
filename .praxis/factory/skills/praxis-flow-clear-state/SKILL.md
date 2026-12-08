---
name: praxis-flow-clear-state
description: Clear previous praxis state
confidence: Low
complexity: Qualitative
implements:
  - Clear Praxis State
---

# Skill: Praxis Clear

Prepare a new Praxis Flow run by clearing out previous state in `.praxis/state/`.

## Origin
Praxis Template

## Purpose
Remove any named Tasks, Plans, Predictions, Outcomes, Analyses, and Learnings from state, keeping only header/stub files

Remove previous state in preparation for the next Flow iteration

## When to Use
After recording and reporting a Flow iteration, and occasionally abandoning state to start fresh.

## How it Works
Once the run is complete, the skill writes the iteration's summary, removes every state item, and commits the removal with the summary as its message, so git history keeps the record of the run.

## Requirements
State has been recorded and reported

## Inputs
None

## Procedure
1. If the current iteration is not complete, abort.
2. Summarize the Tasks and Plans for this iteration, this will be our git commit message.
3. Remove all items from `.praxis/state/*/${items}`.
4. Commit the removal with a description of the completed tasks and plans.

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
