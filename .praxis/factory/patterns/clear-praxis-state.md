# Pattern: Clear Praxis State

Pattern created: 2026-11-16T23:37:00-08:00
Pattern modified: 2026-11-22T13:47:19-08:00

Status: Hypothesized

Confidence: Medium

## Description

Verify the state of the current iteration of the praxis flow, then remove every state item and commit the removal with the iteration's summary as its message.

## Origin

Praxis Template.

## Context

Clear the state of a finished or abandoned iteration, so that the next praxis-flow iteration starts empty and git history keeps the record of the run.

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

