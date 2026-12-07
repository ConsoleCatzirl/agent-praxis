---
name: praxis-flow-discern
description: Determine whether or not to act on a plan
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Discern

Review a Plan's Prediction and determine whether to act, alter the plan, or abort.

## Origin
Praxis Template

## Purpose
Review Plans and their Predictions for approval or rejection.

## When to Use
After creating a Prediction, before performing its Plan

## How it Works
Compare expected outcomes with domain items to determine a verdict.

## Requirements

Created Prediction

## Inputs

Created Prediction

## Procedure

As each Prediction is created:
1. Tell the user, in plain conversation, the Plan and Prediction you are about to evaluate: what the Plan will do and what its Prediction expects, so the user sees what is being judged. Give the verdict and its reasons the same way when you reach it.
2. Review the lists of domain items.
3. For any items relevant to the Prediction or its Plan, review the details for that item.
4. Assess the expected outcomes from the Prediction for violations with the relevant domain items, and write the Prediction Assessment in the Prediction, since Predict only anticipates: the items the Plan could affect, how the expected outcomes align with them, and any follow-up changes that should happen.
5. Check the Plan and its Prediction against every Asserted and Established domain item they bear on, by judgement ([.praxis/lifecycles/assertion-lifecycle.md](../../../lifecycles/assertion-lifecycle.md), [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md)): the items named in the Prediction Assessment, and any other item whose statement the Plan's steps or expected outcomes act or predict against.
   - Write each violation into the Prediction Assessment: the item, how the Plan would violate it, and the rationale when it is an exception; when none is found, say so and say what was read.
   - A violation of an item at Complete confidence is a blocker: send the Plan back to `praxis-flow-plan` for revision the first time, naming the item; when a revision violates the same item again, reject the Plan, which leaves its Tasks unfulfilled.
6. If any expected outcomes would be harmful, reject the Plan outright.
7. If any expected outcomes would be detrimental, send the Plan back to `praxis-flow-plan` for revision.
8. If any Tasks for the Plan would not be completed by the expected outcomes, send the Plan back to `praxis-flow-plan` for revision.
9. If there aren't any expected harmful or detrimental outcomes, and all listed Tasks would be completed, approve the Plan.

## Output

A conversational summary of the Plan and Prediction under review; the Prediction Assessment and the reason for approval or rejection.

## Success Criteria

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
