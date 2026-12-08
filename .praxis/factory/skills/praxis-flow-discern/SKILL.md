---
name: praxis-flow-discern
description: Determine whether or not to act on a Plan: read its Prediction against the domains and give a verdict of Approve, Revise, or Reject, with reasons. Use after a Prediction is Created and before its Plan is performed.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Discern

Review a Plan's Prediction and decide whether to act, send the Plan back for revision, or reject it.

## Origin
Praxis Template

## Purpose
Review Plans and their Predictions for approval, revision, or rejection, so that nothing harmful is performed and every Task would be met.

## When to Use
After a Prediction is Created, before its Plan is performed.

## How it Works
The skill compares the Prediction's anticipated outcomes with the domain items and with the Plan's Tasks, and gives one verdict. It runs in the session; delegating it to a fresh agent is deferred.

## Requirements
A Created Prediction, its Plan, and the Plan's Tasks. Discern only evaluates Plans whose Prediction is Created: an Approved Plan is not reviewed again.

## Inputs
The Prediction in `.praxis/state/predictions/`, its Plan in `.praxis/state/plans/`, and the Tasks in `.praxis/state/tasks/`.

## Procedure

1. Take each Plan whose Prediction is Created, and do the steps below for it.
2. Tell the user, in plain conversation, the Plans and Predictions you are evaluating, before you judge them: for each Plan what it will do (its Tasks and its steps, a sentence each) and what its Prediction anticipates, so the user sees what is about to be approved. Give the verdict and its reasons the same way when you reach it.
3. Review the lists of domain items (`.praxis/domains/*.md`), and the details of any item relevant to the Prediction or the Plan.
4. Write the Prediction Assessment in the Prediction, since Predict only anticipates: scan the domains and name the items the Plan could affect, how its anticipated outcomes align with them, and any follow-up changes that should happen.
5. Check every Task's criteria against the anticipated outcomes and the Plan's procedure. Check the Prediction's key facts by reading or running a read-only command, not from memory; a fact you could not check is marked unverified.
6. Check the Plan and its Prediction against every Asserted and Established domain item they bear on, by judgement (qualitative: no script reads it; [.praxis/lifecycles/assertion-lifecycle.md](../../../lifecycles/assertion-lifecycle.md), [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md)): the items named in the Assessment of step 4, and any other item whose statement the Plan's steps or anticipated outcomes act or predict against.
   - Write each violation into the Prediction Assessment: the item, how the Plan would violate it, and the rationale when it is an exception; when none is found, say so and say what was read.
   - A violation of an item below Complete confidence is reported and does not by itself decide the verdict: the other steps decide, and the departure is named, as the lifecycle's exception allows.
   - A violation of an item at Complete confidence is a blocker: Revise the Plan the first time, naming the item in the `Revise:` note; when a revision (its Notes cite the Rejected Plan, whose `Revise:` note names the item) violates the same item again, Reject it, which marks its Tasks Rejected so that they stay unfulfilled for the Analysis.
7. Choose one verdict:
   - **Approve**: no anticipated outcome is harmful, none is detrimental enough to need a change, and every criterion of every Task would be met as written. Mark the Plan Approved and its Prediction Approved, and continue to `praxis-flow-act`.
   - **Revise**: nothing is harmful, but the Plan is insufficient (for example some criteria would go unmet, or an outcome is detrimental) and another revision is likely to make progress. Mark the Plan and its Prediction Rejected with a note beginning `Revise:` that says exactly what the next Plan must address, then return to `praxis-flow-plan`. The new Plan cites the Rejected one in its Notes.
   - **Reject**: mark the Plan and its Prediction Rejected, and mark the affected Tasks Rejected, and continue to `praxis-flow-analyze`. Reject when any anticipated outcome would be harmful, or when revising is no longer likely to make progress.
   - Revising is no longer likely to make progress when:
      - the same concern keeps coming back after revision;
      - a revision fixes one concern only by creating another;
      - a revision ignores the reasoning recorded for the Plan it replaces;
      - the Tasks cannot be satisfied without a change to the Tasks or to a domain, which only the user can make.
     Record this in the reasoning so the user can see why revising stopped.
   - Never approve a Plan on a condition. If a step needs a decision from the user first (approving a list, choosing between options), ask the user at Discern, or split the Plan so that the step is its own Plan whose Prediction awaits the answer.
   - Revise (not Reject) also when:
      - the user proposes a different path that still serves the same Tasks, before the Plan is Approved;
      - the Plan would violate an item at Complete confidence for the first time (step 6).
   - Reject (not Revise) when the Plan would be harmful, when revising is no longer making progress, when a revision violates the same item at Complete confidence again (step 6), or when the user's different path changes the Tasks themselves: reject the Plan and Prediction, mark the affected Tasks Rejected, and write the new Tasks with `praxis-flow-decompose`.
   - When the user answers a question the Plan asked, apply the answer: the verdict follows from what the Plan would now do. If it is unclear whether a message changes the path or only answers a question, ask the user one question.
   - When a review finds that a Task's criterion is wrong as stated (a count, a contradiction with another criterion), correct the Task and say so in its Notes, with the user's consent when the change alters what the user asked for.
8. Say what would have changed the verdict, and record the reasons in the Prediction Assessment so the user can see why.
9. Commit every Revise before the new Plan is written, quoting the user's words or the cause: `git -C .praxis add state` then `git -C .praxis commit -m "Revise plan: <Plan Name>" -m "<reason>"` (the subject at most 50 characters, the reason in the body: [.praxis/templates/commit-revise-plan-template.md](../../../templates/commit-revise-plan-template.md)), so `git log` keeps the revision history after state is cleared.
10. Set the statuses with `python3 -I .praxis/factory/scripts/state/state.py verdict "<Plan Name>" approve|revise|reject --note "<reason>"` (the note is required for revise and reject, and is written into the Plan as `Revise: ...` or `Reject: ...`; reject also marks the Plan's Tasks Rejected). Use `set` only for a single correction.

## Output
A conversational summary of the Plans and Predictions under review; a verdict with reasons in the Prediction Assessment; the Plan and Prediction Approved or Rejected (a Revise or Reject carrying its note); a commit for every Revise.

## Success Criteria
- Every verdict follows from the anticipated outcomes, the Tasks' criteria, and the domain items, and names what would have changed it.
- The user was told which Plans and Predictions were under review, and the verdict with its reasons.
- No Plan is approved on a condition.
- A Revise says exactly what the next Plan must address, and is committed before the new Plan is written.
- Every violation of an Asserted or Established item found by step 6 was named in the Assessment, and one at Complete confidence was handled as a blocker.

## Domain Alignment

None recorded yet; the domain lists are still being populated.

## Related Skills

- praxis-flow-plan
- praxis-flow-predict
- praxis-flow-act
- praxis-flow-analyze
- praxis-flow-decompose

## Troubleshooting

### Issue: Plan only partly fulfills its Tasks

Identifying:
Some Task criteria have no matching anticipated outcome.

Solution:
Revise, with the unmet criteria as the reason.

### Issue: Harmful outcome

Identifying:
An anticipated outcome is harmful.

Solution:
Reject, continue to `praxis-flow-analyze`, and surface it to the user in `praxis-flow-report`.

### Issue: A Plan would violate an Asserted or Established item

Identifying:
Step 6 found that the Plan acts or predicts against an item.

Solution:
Below Complete confidence, name the violation in the Assessment and let the other steps decide the verdict. At Complete confidence, Revise the first time and Reject a revision that violates the same item again.

### Issue: Revisions are not converging

Identifying:
A new revision repeats a concern from an earlier Rejected Plan, or trades one concern for another.

Solution:
Reject instead of revising again, and say in the reasoning what kept recurring. If the cause is a Task or domain conflict, ask the user.

### Issue: Prediction is missing or incomplete

Identifying:
A Plan has no Prediction, or Anticipated Outcomes is empty.

Solution:
Send the Plan to `praxis-flow-predict`; do not give a verdict.

## Notes

None yet.
