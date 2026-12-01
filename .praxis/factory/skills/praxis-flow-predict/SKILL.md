---
name: praxis-flow-predict
description: Predict anticipated outcomes for the current Plan
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Predict

Predict anticipated outcomes for the current Plan

## Origin
Praxis Template

## Purpose

Predict anticipated outcomes for the current Plan

## When to Use

After creating Plans, before discerning Plan approval

## How it Works

## Requirements

One or more Proposed Plans in `.praxis/state/plans.md`.

## Inputs

One or more Proposed Plans

## Procedure

1. Start as each Plan is created or revised, and do the steps below for each.
2. Read the Plan's procedure and list the expected outcomes and side-effects, each specific and observable (Practice: State Falsifiable Anticipated Outcomes). Only anticipate: do not weigh them against the domain items, call them good or harmful, or recommend a verdict. That judgement is `praxis-flow-discern`'s.
3. Create the Prediction with `python3 -I .praxis/factory/scripts/state/state.py` `new prediction "<Plan Name>"` (in `.praxis/state/predictions/`) and write the outcomes into its Anticipated Outcomes; leave its Prediction Assessment as the template has it, since Discern writes it; Discern changes its status with `set prediction`.

## Output

A Prediction in `.praxis/state/predictions.md` for each Plan in `.praxis/state/plans.md`.

## Success Criteria

All Plans have Predictions whose Anticipated Outcomes are written and whose Prediction Assessment is left for Discern

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
