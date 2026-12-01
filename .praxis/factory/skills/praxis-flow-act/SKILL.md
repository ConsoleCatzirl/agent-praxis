---
name: praxis-flow-act
description: Perform an approved Plan and record the Outcome
confidence: High
complexity: Qualitative
---

# Skill: Praxis Act

Perform an approved Plan and record the Outcome 

## Origin
Praxis Template

## Purpose
Actualize (perform or act on) the Plan

## When to Use
When a Plan and its Prediction are Approved, before the Reflect phase

## How it Works
Follow the Procedures in any Approved Plans.

## Requirements

Approved or Bypassed Plan and related Prediction

## Inputs

Approved or Bypassed Plan

## Procedure

1. When any Plan is marked Bypassed or Approved, perform the Bypassed Plans first, to complete their Trivial Tasks.
2. Review the Approved Plans to determine an appropriate order (a Plan after the Plans it depends on).
3. For each Approved Plan, in that order, perform the Plan's procedure.
4. As each Approved Plan completes:
   1. Create its Outcome with `python3 -I .praxis/factory/scripts/state/state.py` `new outcome "<Plan Name>" --field "Plan=<Plan Name>"` (from [.praxis/templates/outcome-template.md](../../../.praxis/templates/outcome-template.md), in `.praxis/state/outcomes/`) and write the results into it.
   2. Run `python3 -I .praxis/factory/scripts/state/state.py act "<Plan Name>"`: it marks the Prediction Actualized, the Plan's Tasks Completed and the Plan Completed, and refuses, writing nothing, until the Outcome's text is written or when a move is not in a lifecycle.
   3. Summarize the Outcome.
5. If a step fails, the Plan has to stop partway, or the user redirects after approval:
   1. Stop acting. Discern does not review an Approved Plan again.
   2. Record in the Outcome what was done and what remains, and mark the Plan Completed with that Outcome (the Analysis compares it with the Prediction).
   3. For the remainder, create new Tasks or a new Plan through `praxis-flow-decompose` and `praxis-flow-plan`, which go through Predict and Discern as usual.

## Output

An Outcome for each Plan actualized.

## Success Criteria

An Outcome is documented for each Plan, and all Tasks are Completed

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
