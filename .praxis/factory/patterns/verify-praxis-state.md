# Pattern: Verify Praxis State

Pattern created: 2026-11-16T23:03:00-08:00
Pattern modified: 2026-11-22T13:47:19-08:00

Status: Hypothesized

Confidence: Medium

## Description

Read the Status of each state domain item to determine the progress of the current iteration of the praxis flow.

## Origin

Praxis Template.

## Context

Verify state domain items before continuing this praxis-flow iteration.

## Procedure

Read the status of every state item against its lifecycle and check that every Plan has its Prediction, Outcome and Analysis and that everything is committed; report the run verified complete, the state cleared, or what is still in progress.

## Implementing Skills

- praxis-flow-verify-state: before clearing, and whenever the state of a run must be confirmed

## Conditions for Revision

* Frequent verification failures at the same step.
* Changes to state lifecycles.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Clear Praxis State

## Domain Alignment

Reinforcing:

Ambiguous:

Contradictory:

