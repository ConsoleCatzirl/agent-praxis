# Pattern: Introspect

Pattern created: 2026-11-24T17:17:58-08:00
Pattern modified: 2026-11-24T17:17:58-08:00

Status: Hypothesized

Confidence: Low

## Description

Analyze the whole history of runs for patterns the single-run review cannot see, write forecasts about the signals, and score the forecasts of earlier introspections against them.

## Origin

Written for this template as the Pattern behind introspection, with no recorded use.

## Context

The owner asks for introspection, or after several recorded runs.

## Procedure

1. Skill: `praxis-flow-introspect` (the analysis across runs)
2. Skill: `praxis-refine-forecast` (score earlier forecasts against their signals, and review the signals)
3. Skill: `praxis-create-forecast` (write the new forecasts, and adjust one in place)
4. Skill: `praxis-create-introspection` (record the introspection's item)
5. Skill: `praxis-refine-introspection` (correct or clear an item)

## Implementing Skills

- praxis-flow-introspect: the analysis across runs
- praxis-refine-forecast: scoring earlier forecasts and reviewing the signals
- praxis-create-forecast: writing the new forecasts
- praxis-create-introspection: recording the introspection's item
- praxis-refine-introspection: correcting or clearing an item

## Conditions for Revision

Its forecasts are routinely guaranteed by the history, or its findings are routinely not acted on.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- none known

## Domain Alignment

Reinforcing:
- Rule: Every Pattern MUST Be Implemented by at Least One Skill

Ambiguous:
- none known

Contradictory:
- none known
