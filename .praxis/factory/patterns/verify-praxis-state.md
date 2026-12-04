# Pattern: Verify Praxis State

Pattern created: 2026-11-16T23:03:00-08:00
Pattern modified: 2026-11-24T17:15:25-08:00

Status: Hypothesized

Confidence: Medium

## Description

Read the Status of each state domain item to determine the progress of the current iteration of the praxis flow.

## Origin

Initial implementation.

## Context

Before the state is cleared, and whenever the progress of the current run needs to be confirmed.

## Purpose

Verify state domain items before continuing this praxis-flow iteration.

## Procedure

1. Skill: `praxis-flow-verify-state`


## Implementing Skills

- praxis-flow-verify-state: verifying that a run is complete and committed

## Conditions for Revision

- Frequent verification failures at the same step.
- Changes to state lifecycles.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Clear Praxis State

## Domain Alignment

Reinforcing:

Ambiguous:

Contradictory:

