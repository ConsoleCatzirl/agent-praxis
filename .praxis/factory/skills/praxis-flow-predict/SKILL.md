---
name: praxis-flow-predict
description: Predict anticipated outcomes for the current Plan
confidence: High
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
2. Assess the Plan's procedure and list the expected outcomes and side-effects.
3. Create the Prediction with `python3 -I .praxis/factory/scripts/state/state.py` `new prediction "<Plan Name>"` (in `.praxis/state/predictions/`) and write them into it; Discern changes its status with `set prediction`.

## Output

A Prediction in `.praxis/state/predictions.md` for each Plan in `.praxis/state/plans.md`.

## Success Criteria

All Plans have Predictions

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
