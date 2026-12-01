# Rule: Every Prompt MUST Follow the Flow

Rule created: 2026-11-30T23:33:19-08:00
Rule modified: 2026-11-30T23:33:19-08:00

Status: Asserted

Confidence: High

## Description

Every user prompt MUST enter through `praxis-flow-entry` and be decomposed into Tasks, and the Flow MUST run for them; when every Task is trivial, the run takes the Bypass (a Bypassed Plan, Prediction, and Outcome) instead of skipping the Flow.

## Protection

Consistent, auditable behavior.

Stages are skipped, and the agent's behavior can no longer be reviewed or learned from.

The agent instructions direct every prompt through `praxis-flow-entry`, and `praxis-flow-decompose` and `praxis-flow-plan` write the Bypass records, so that even trivial runs are visible to `praxis-flow-analyze` and `praxis-flow-introspect`.

## Violation

Acting on a prompt without decomposing it; skipping Predict or Discern for a Plan whose Tasks are not all trivial; a Task wrongly marked trivial; ending a run without recording and reporting. A Plan sent back at Predict for a blocking gap does not skip Discern: its revision is reviewed by Discern before any Act.

## Exceptions

None. The Bypass is the Flow for trivial Tasks, not an exception to it.

## Conditions for Revision

The flow repeatedly produces worse outcomes than acting directly, as judged by the user.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Rule: Praxis Lifecycles MUST Be Adhered To

Ambiguous:
- none known

Contradictory:
- none known
