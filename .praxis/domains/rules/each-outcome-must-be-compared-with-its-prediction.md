# Rule: Each Outcome MUST Be Compared With Its Prediction

Rule created: 2026-11-20T21:33:18-08:00
Rule modified: 2026-11-22T02:07:54-08:00

Status: Proposed

Confidence: Low

## Description

Every performed Plan MUST have its Outcome compared with its Prediction in an Analysis, and the Result MUST guide what is learned.

## Protection

The value of predicting at all.

Predictions become decoration and the agent never finds out how well it anticipates.

`praxis-flow-analyze` writes an Analysis for every revision chain, including Rejected and Revised Plans.


## Violation

Closing a run with an Outcome that has no Analysis; recording an Analysis that never mentions the Prediction.

## Exceptions

None.

## Conditions for Revision

Analyses repeatedly add nothing beyond the Outcome.

## Domain Alignment

Reinforcing:
- Value: Honesty
- Value: Reliability
- Practice: Anticipate Before Acting
- Principle: Honest Self-Knowledge

Ambiguous:
- none known

Contradictory:
- none known
