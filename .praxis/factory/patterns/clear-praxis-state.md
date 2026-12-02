# Pattern: Clear Praxis State

Pattern created: 2026-11-16T23:37:00-08:00
Pattern modified: 2026-11-24T17:15:25-08:00

Status: Hypothesized

Confidence: Medium

Complexity: Structural

## Description

Read the Status of each state domain item to determine the progress of the current iteration of the praxis flow.

## Origin

Initial implementation.

## Context

At the end of a run, as the last step of `praxis-flow-report`, or when the user asks to start fresh or to abandon the run.

## Purpose

Verify state domain items before continuing this praxis-flow iteration.

## Procedure

1. Pattern: Verify Praxis State
2. Skill: `praxis-flow-clear-state`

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

