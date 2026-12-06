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

## Requirements

## Inputs

The most recent run of the Praxis Flow

## Procedure

1. Summarize all current Plans, Outcomes, Analyses, Learnings, and any other changes that happened during this flow iteration.
2. Give the summary to the user.
3. Mark each Recorded Learning Reported, and commit the change under `.praxis/` (a Learning is cleared only from Reported).

## Output

Conversational summary

## Success Criteria

Summary provided to the user

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
