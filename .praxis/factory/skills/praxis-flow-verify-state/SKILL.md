---
name: praxis-flow-verify-state
description: Verify current praxis state
confidence: Low
complexity: Structural
implements:
  - Verify Praxis State
---

# Skill: Praxis Verify State

Determine the state of the current flow iteration.

## Origin
Praxis Template

## Purpose
Read the contents of `.praxis/state/` and report on its state.

Verify understanding of the current iteration state.

## When to Use
Iteration state needs to be confirmed.

## How it Works
The skill reads the status of every state item, checks each against the stages its lifecycle allows at the end of a run, and checks that `.praxis/` has nothing uncommitted. It changes nothing.

## Requirements
None

## Inputs
None

## Procedure

1. Read the Status of each state domain item, and if there aren't any then report that state is cleared.
2. If any of the following verifications fail, stop and provide a summary of in-progress Tasks and Plans.
3. Verify every Task is Completed or Rejected.
4. Verify every Plan is Completed or Bypassed.
5. Verify every Plan has a Prediction.
6. Verify every Prediction is Analyzed or Bypassed.
7. Verify every Prediction has an Outcome and an Analysis.
8. Verify every Outcome is Analyzed or Bypassed.
9. Verify every Analysis is Processed or Bypassed.
10. Verify every Learning is Reported.
11. Verify all changes to `.praxis/` are committed.
12. Report that the current iteration is verified complete.

## Output
Current state of Tasks and Plans.

## Success Criteria
Either every check passes and the iteration is reported verified complete, or a failed check stops the skill with a summary of the in-progress Tasks and Plans. Nothing is changed.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
