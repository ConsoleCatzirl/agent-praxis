# Rule: Praxis Lifecycles MUST Be Adhered To

Rule created: 2026-11-30T23:33:19-08:00
Rule modified: 2026-11-30T23:33:19-08:00

Status: Asserted

Confidence: High

## Description

Every change of a Praxis item's status MUST follow its lifecycle in [.praxis/lifecycles/](../../lifecycles/): from a stage to a stage that the lifecycle's Stage Flow gives, by the skills and through the paths that the lifecycle names for that edge, and with no stage skipped; the scripts that move a status refuse a move the lifecycle does not give, and a person or an agent that edits a status by hand MUST make the same move the script would.

It states the conduct that Rule: Praxis Records MUST Conform to Their Templates and Lifecycles states of the records.

## Protection

Predictable state: every stage of every item is one that the lifecycle's skills entered by their own steps, so the history of an item reads as the lifecycle and a check can tell a skipped or invented move.

A status that no lifecycle allows, or reached by a skipped stage, makes the lifecycles describe what is not done, and the checks, signals and Analyses that read them mislead.

A script that moves a status refuses a move the Stage Flow does not give; the Flow's `praxis-flow-analyze` records each violation of an Asserted rule in the Analysis.

## Violation

Setting a status to a stage the lifecycle does not give from the current one; skipping a stage (for example acting on a Plan whose Prediction is not Approved, or marking a Task Completed without its Plan's Outcome); editing a status by hand where a script exists for the move; a skill or script that moves an item through a path its lifecycle does not name. The violation is recorded in the Analysis with its rationale.

## Exceptions

None.

## Conditions for Revision

A lifecycle repeatedly forces a move that the owner judges wrong for the item; the answer is to revise the lifecycle first, through Pattern: Propagate a Rule Through Documents, and then to move the item.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Rule: Every Prompt MUST Follow the Flow

Ambiguous:
- none known

Contradictory:
- none known
