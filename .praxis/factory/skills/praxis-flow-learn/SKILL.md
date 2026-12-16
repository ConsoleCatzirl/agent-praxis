---
name: praxis-flow-learn
description: Learn from our outcome analysis
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Learn

Review the results of the analysis for appropriate changes in tracking or domains.

## Origin
Praxis Template

## Purpose
Review Outcome Analyses to update the tracking and propose changes to the domains

## When to Use
After Outcomes have been analyzed, before recording and reporting on this Flow iteration.

## How it Works

## Requirements

Analyzed Outcomes for all Approved Plans.

## Inputs

Created or Bypassed Analyses

## Procedure

1. Once all Approved or Bypassed Plans have Created or Bypassed Analyses:
  1. Review each Plan, Prediction, Outcome, and Analysis for:
    - Semantic and epistemic consistency across domain items, highlighting contradictions and ambiguity.
    - Identifying new factory products.
    - Identifying changes to domain items.
  2. Summarize the review.
2. Verify the automation's output, which also verifies the automation:
  1. List the automated output the run relied on: each script, habit, hook or tool it ran, from the Outcomes and the commands of the run, with the result it took from each (a count, a status, a generated file or message, a check that passed).
  2. Check each result against what the run read or did, by a read or a read-only command, not from memory: a count against a `grep` or a read of the files, a status move against the state file and the lifecycle, a generated text against its source, a passing check against a defect the run knows of.
  3. Record each disagreement as an issue of the product that produced it (its output was wrong, so the product is), with the evidence. A product whose output held is evidence for its confidence; one whose output was wrong is evidence against it.
  4. If there is any issue, create a Task for each (Type: Automation fix; the product, the wrong output and the evidence in its Notes), leave the Analyses unprocessed, and return to `praxis-flow-plan`: the new Tasks go through Plan, Predict, Discern, Act and Analyze, and Learn runs again over the whole run.
  5. Include what the verification found in the summary of the review.
3. Review the overall quality of this iteration of the flow.
4. Apply changes to confidence tables. Update the Signals every run: add a line, newest first, to each Signal's Values heading in [.praxis/tracking/signals/](../../../tracking/signals/) with the date, the run's last commit, and each per-run value by name ([.praxis/lifecycles/signal-lifecycle.md](../../../lifecycles/signal-lifecycle.md)). Forecasts about a Signal are scored against these values by introspection, not here.
5. Prompt the user with any proposed domain item or factory product changes, and name every domain change already made in this run. Make each change with the skill for it, which defines the procedure once: `praxis-create-<domain>` and `praxis-refine-<domain>` for a domain item, `praxis-promote-assertion` or `praxis-promote-evidenced` for its stage, and `praxis-create-<type>`, `praxis-refine-<type>` and `praxis-promote-factory` for a factory product.

## Output

Potential updates across `.praxis/`.

## Success Criteria
Analyses for this iteration have been processed for praxis updates.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
