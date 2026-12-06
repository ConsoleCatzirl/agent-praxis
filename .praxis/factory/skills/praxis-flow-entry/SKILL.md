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

First match of:
- If all current live state is empty, continue to `praxis-flow-decompose`.
- If all current live state is in its final status state and there are no uncommitted changes to `.praxis/`, then clear the state using `praxis-flow-clear-state` and continue to `praxis-flow-decompose`.
- If the only defined state are Tasks, continue to `praxis-flow-plan`.
- If the only defined state are Tasks and Plans, continue to `praxis-flow-predict`.
- If the only defined state are Tasks, Plans, and Predictions, and at least one Prediction or Plan is neither Approved nor Rejected, then continue to `praxis-flow-discern`.
- If at least one Plan is Approved and all other Plans are either Approved or Rejected, continue to `praxis-flow-act`.
- If all Plans are Rejected, continue to `praxis-flow-analyze`.
- If all Plans have actualized Outcomes, continue to `praxis-flow-analyze`.
- If all actualized Plans and Outcomes have associated Analyses, continue to `praxis-flow-learn`.
- If all Analyses are Processed, continue to `praxis-flow-record`; when Record has written Learnings that are still Recorded, continue to `praxis-flow-report` instead, which marks them Reported before it clears the state.

Any other cases should be evaluated case-by-case.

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
