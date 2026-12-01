---
name: praxis-flow-analyze
description: Analyze the outcome of performing a plan
confidence: High
complexity: Qualitative
---

# Skill: Praxis Analyze

Compare the actualized outcomes with predicted outcomes.

## Origin
Praxis Template

## Purpose
Compare predicted results with actualized results

## When to Use
After performing the current Plans

## How it Works
Compare the list of expected and actualized outcomes to determine surprises and result classification.

## Requirements

Either an Actualized Prediction and its Actualized Outcome, or a Rejected Prediction.

## Inputs

Either an Actualized Prediction and its Actualized Outcome, or a Rejected Prediction.

## Procedure

1. Start as each Outcome is created in `.praxis/state/outcomes/`, and do the steps below for each.
2. Review the Outcome's Plan, and that Plan's Prediction.
3. Review any revisions of the Outcome's Plan and their Predictions.
4. Create a new Analysis with `python3 -I .praxis/factory/scripts/state/state.py` `new analysis "<Plan Name>" --field "Plan=<Plan Name>"` (from [.praxis/templates/analysis-template.md](../../../.praxis/templates/analysis-template.md), in `.praxis/state/analyses/`), and write its Surprises, Unfulfilled, Result, Domain Misalignment and Other Notes.
5. Run `python3 -I .praxis/factory/scripts/state/state.py analyze "<Plan Name>"`: it marks the Predictions of the Plan and of the Rejected Plans its Notes name Analyzed, and the Outcome Analyzed (Bypassed items stay Bypassed), and refuses until the Analysis has its Result.
6. Summarize any surprises.

## Output

A Created Analysis.

## Success Criteria

Analysis is successfully written to state.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
