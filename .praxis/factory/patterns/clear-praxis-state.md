# Pattern: Clear Praxis State

Pattern created: 2026-11-16T23:37:00-08:00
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

At the end of a run, once it is recorded and reported, verify that every state item is in a stage its lifecycle clears from and that everything is committed, then remove the run's state items and commit the clearing with the run's summary as its message. If the run is not complete, stop and report what is not.

## Implementing Skills

- praxis-flow-clear-state: the end of every run, as the last step of the Report stage, or when the owner abandons a run

## Conditions for Revision

Frequent verification failures at the same step.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Verify Praxis State

## Domain Alignment

Reinforcing:

Ambiguous:

Contradictory:

