# Pattern: Clear Praxis State

Pattern created: 2026-11-16T23:37:00-08:00
Pattern modified: 2026-11-24T17:15:25-08:00

Status: Hypothesized

Confidence: Medium

## Description

Verify the state of the current iteration of the praxis flow, then remove every state item and commit the removal with the iteration's summary as its message.

## Origin

Initial implementation.

## Context

At the end of a run, as the last step of `praxis-flow-report`, or when the user asks to start fresh or to abandon the run.

## Purpose

Clear the state of a finished or abandoned iteration, so that the next praxis-flow iteration starts empty and git history keeps the record of the run.

## Procedure

1. Pattern: Verify Praxis State
2. Skill: `praxis-flow-clear-state`

## Implementing Skills

- praxis-flow-clear-state: clearing the state of a finished run after it is verified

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

