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

1. Run `python3 -I .praxis/factory/scripts/state/state.py check reflect`. If it reports any finding, stop: a Task is in no Plan and not Rejected, or a Plan has no Outcome and is not Rejected. Return to `praxis-flow-entry` and finish Plan and Act for them first.
2. Summarize all current Plans, Outcomes, Analyses, Learnings, and any other changes that happened during this flow iteration.
3. Give the summary to the user.
4. Mark each Recorded Learning Reported with `python3 -I .praxis/factory/scripts/state/state.py set learning "<name>" Reported`, and commit the change under `.praxis/` (the clear-state script refuses an uncommitted change and a Recorded Learning).
5. As the last tool call, run the Pattern [.praxis/factory/patterns/clear-praxis-state.md](../../patterns/clear-praxis-state.md): `praxis-flow-verify-state`, then `praxis-flow-clear-state` with the summary as the commit body (its script's `--body`). If verification fails, or the script refuses, stop and report what is incomplete instead of clearing.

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
