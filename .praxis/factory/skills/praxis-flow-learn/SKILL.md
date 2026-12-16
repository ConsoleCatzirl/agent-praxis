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

1. Run `python3 -I .praxis/factory/scripts/state/state.py check reflect`. If it reports any finding, stop: a Task is in no Plan and not Rejected, or a Plan has no Outcome and is not Rejected. Return to `praxis-flow-entry` and finish Plan and Act for them first.
2. Once all Approved or Bypassed Plans have Created or Bypassed Analyses, review each Plan, Prediction, Outcome, and Analysis for:
   - Semantic and epistemic consistency across domain items, highlighting contradictions and ambiguity.
   - Identifying new factory products.
   - Identifying changes to domain items.
3. Check the domains, factory, and tracking with `python3 -I .praxis/factory/scripts/checks/checks.py` (every check and every script's tests against their baselines; exit 1 names the check above it), and use `python3 -I .praxis/factory/scripts/flow-signals/flow-signals.py --current` for the run's Signals. Scripts report; they do not change domains or tracking.
4. Verify the automation's output, which also verifies the automation:
   1. List the automated output the run relied on: each script, habit, hook or tool it ran, from the Outcomes and the commands of the run, with the result it took from each (a count, a status, a generated file or message, a check that passed).
   2. Check each result against what the run read or did, by a read or a read-only command, not from memory: a count against a `grep` or a read of the files, a status move against the state file and the lifecycle, a generated text against its source, a passing check against a defect the run knows of.
   3. Record each disagreement as an issue of the product that produced it (its output was wrong, so the product is), with the evidence. A product whose output held is evidence for its confidence; one whose output was wrong is evidence against it.
   4. If there is any issue, create a Task for each with `python3 -I .praxis/factory/scripts/state/state.py new task "<name>"` (Type: Automation fix; the product, the wrong output and the evidence in its Notes), leave the Analyses unprocessed, and return to `praxis-flow-plan`: the new Tasks go through Plan, Predict, Discern, Act and Analyze, and Learn runs again over the whole run. `state.py next` routes a Task in no Plan back to Plan.
5. Summarize the review, with what the scripts found and what the verification of step 4 found.
6. Review the overall quality of this iteration of the flow.
7. Apply the run's evidence to tracking, every run:
   1. Commit what the run has changed under `.praxis/` so far: the scripts below read HEAD.
   2. Plan and revision counts: run `python3 -I .praxis/factory/scripts/plan-counts/plan-counts.py --current --write`, and check the counts of two products this run used against its Plans (as in step 4).
   3. Confidence: for each factory product, Pattern, and evidence-based domain item this run used, put the evidence (the Plan and its Result, and the evidence of step 4 for each product checked) in this stage's commit message, and for a product or a Pattern let `python3 -I .praxis/factory/scripts/factory/factory.py evidence <type> <name> "<text>"` print the line for it; revise the file's summary (the count of independent runs and the reason for the level) only when the count or the level changes, so that no dated line is added to a file, and move its confidence where [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md) gives a path, with `python3 -I .praxis/factory/scripts/promote/promote.py` (the stage follows the confidence: [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md)). Where the level stays, say why in the commit message.
   4. Signals: run `python3 -I .praxis/factory/scripts/flow-signals/flow-signals.py --current --write --checks`: it appends one dated line for this run to each Signal it computes. Its `Signal values written: N` must equal the number of Signals listed in [.praxis/tracking/signals.md](../../../tracking/signals.md); write any it could not by hand, with the reason.
   5. Commit the tracking changes.
8. Prompt the user with any proposed domain item or factory product changes, and name every domain change already made in this run. Make each change with the skill for it, which defines the procedure once: `praxis-create-<domain>` and `praxis-refine-<domain>` for a domain item, `praxis-promote-assertion` or `praxis-promote-evidenced` for its stage, and `praxis-create-<type>`, `praxis-refine-<type>` and `praxis-promote-factory` for a factory product.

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
