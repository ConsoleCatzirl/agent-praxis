---
name: praxis-flow-entry
description: Prompt entry-point for determining current Flow stage
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Start or Resume

## Origin
Praxis Template

## Purpose
Resume previous Tasks or start new ones

## When to Use
Immediately after receiving a prompt from the user

## How it Works
Review current state to determine the current phase and stage

## Requirements
User prompt

## Inputs
User prompt and current state

## Procedure

1. Read the Tasks' statuses with `python3 -I .praxis/factory/scripts/state/state.py list task`. If the prompt brings a new request (not an answer to a question the Flow asked, nor a request to continue) while some Tasks are neither Completed nor Rejected, continue to `praxis-flow-decompose` for the new request; `praxis-flow-plan` then plans or rejects every open Task, old and new.
2. Otherwise run `python3 -I .praxis/factory/scripts/state/state.py next` and continue with the skill it prints. It decides the other cases from the statuses of the state items and whether `.praxis/` has uncommitted changes (the cases are listed in its docstring): empty state (Decompose); all items in a stage that is cleared (a Learning is cleared once Reported) with nothing uncommitted (Record, then Report, which clears the state, so that a run re-entered after Learn is still recorded and reported; a new request is decomposed after that); only Tasks, or a Task in no Plan, such as one Learn wrote for an issue in the automation's output (Plan); a Plan waiting for Predict or Discern; an Approved Plan and none waiting (Act); all Plans Rejected, or an Outcome with no Analysis (Analyze); Analyses not all Processed (Learn); all Processed (Record; Report instead when Record has written Learnings that are still Recorded, which Report marks Reported before it clears the state).
3. If it prints `none`, evaluate the state case by case, and say in the next stage's record which stage was chosen and why.

## Output
None

## Success Criteria

The next Flow stage is clearly identified

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
