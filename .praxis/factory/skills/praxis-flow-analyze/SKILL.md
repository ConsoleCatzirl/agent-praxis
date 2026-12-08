---
name: praxis-flow-analyze
description: Analyze the outcome of performing a plan
confidence: Low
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

As Outcomes are created in `.praxis/state/outcomes/`:
  1. Review the Outcome's Plan, and that Plan's Prediction.
  2. Review any revisions of the Outcome's Plan and their Predictions.
  3. Check the Outcome against every Asserted and Established domain item it bears on, by judgement ([.praxis/lifecycles/assertion-lifecycle.md](../../../lifecycles/assertion-lifecycle.md), [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md)): the Plan's commits and files, the statements of its Outcome, and the violations that Discern named in the Prediction Assessment.
     - Write each departure under Domain Misalignment with its rationale when it is an exception; name only the items that were not adhered to, and write "None." when none was, putting what was read under Other Notes.
     - For an item at Complete confidence a departure is a blocker: list the Task under Unfulfilled (a Plan that Discern rejected for a second violation of the same item leaves its Tasks Rejected, and the Analysis of its Rejected Prediction lists them as Unfulfilled).
  4. Create a new Analysis in `.praxis/state/analyses/` from the template [.praxis/templates/analysis-template.md](../../../templates/analysis-template.md).
  5. Mark the relevant Predictions Analyzed.
  6. Mark the Outcome Analyzed.
  7. Tell the user, in plain conversation, the Outcome and its Analysis, one summary for each Analysis as it is created and not once for all of them: what the Plan did, what happened against what was anticipated, the Surprises, anything Unfulfilled, and the Result.

## Output

A Created Analysis, and a conversational summary of its Outcome and Analysis for the user.

## Success Criteria

Analysis is successfully written to state, and the user has been told its Outcome and Result. Each departure from an Asserted or Established item is named under Domain Misalignment, and an item at Complete confidence leaves its Task under Unfulfilled.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
