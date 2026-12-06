---
name: praxis-flow-record
description: Record what we learned from our analysis
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Record

Write changes to relevant praxis domains and tracking.

## Origin
Praxis Template

## Purpose
Maintain a record of changes to any and all aspects of this Praxis Flow

## When to Use
After Learning, before returning control to the user

## How it Works

## Requirements

## Inputs

Current state, tracking, and domains

## Procedure

1. Write a Learning for each thing the run learned, from its Analyses and the changes `praxis-flow-learn` made: create an item in `.praxis/state/learnings/` using the template [.praxis/templates/learning-template.md](../../../templates/learning-template.md), with the status Recorded, and write its Plans, What Was Learned and Changes Made into it. A run that learned nothing writes none.
2. If there are any uncommitted changes to `.praxis/`, create one commit per logical change.

## Output

A Recorded Learning for each thing the run learned, and git commits

## Success Criteria

A Learning is written for each thing the run learned, and all changes to files under `.praxis/` are committed to git.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
