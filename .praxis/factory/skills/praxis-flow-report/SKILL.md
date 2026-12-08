---
name: praxis-flow-report
description: Conversationally summarize Plans, Predictions, Analysis, and Learnings for this action
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Report

Conversationally summarize Plans, Predictions, Analysis, and Learnings for this action.

## Origin
Praxis Template

## Purpose
Summarize this run of the Praxis Flow for the user

## When to Use
Final stage in the Praxis Flow before returning control to the user

## How it Works
The skill writes the summary of the iteration, gives it to the user, and then clears the state with the Pattern `clear-praxis-state` (verify, then clear), so that the iteration's summary becomes the body of the `Clear state` commit.

## Requirements
The iteration has been recorded by `praxis-flow-record`, and all changes to `.praxis/` are committed.

## Inputs

The most recent run of the Praxis Flow

## Procedure

1. Summarize all current Plans, Outcomes, Analyses, Learnings, and any other changes that happened during this flow iteration.
2. Give the summary to the user.
3. Mark each Recorded Learning Reported, and commit the change under `.praxis/` (a Learning is cleared only from Reported).
4. As the last step, run the Pattern [.praxis/factory/patterns/clear-praxis-state.md](../../patterns/clear-praxis-state.md): `praxis-flow-verify-state`, then `praxis-flow-clear-state` with the summary as the commit message. If verification fails, or the clearing is refused, stop and report what is incomplete instead of clearing.

## Output

Conversational summary, and cleared state committed as `Clear state`.

## Success Criteria

Summary provided to the user, and `.praxis/state/` cleared, or the reason it was not.

## Domain Alignment

## Related Skills

- praxis-flow-record
- praxis-flow-verify-state
- praxis-flow-clear-state

## Troubleshooting

## Notes

None yet.
