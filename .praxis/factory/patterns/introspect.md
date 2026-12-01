# Pattern: Introspect

Pattern created: 2026-11-20T22:07:39-08:00
Pattern modified: 2026-11-30T16:53:30-08:00

Status: Hypothesized

Confidence: Low

## Description

Follow introspection over the whole history, write the tracking changes the evidence supports, and propose the rest.

## Origin

Praxis Template.

## Context

When the user asks for introspection, or after several recorded runs.

## Procedure

Score the forecasts that earlier introspections made against the values of their Signals in the runs since (`praxis-refine-forecast`), and review the Signals through them. Read the whole history since then: confidence, Patterns, products, candidates for extraction, Signals, domain changes and contradictions, and the conformance of each run; then set the problems the owner had to point out beside what the runs' own Analyses caught, each one missed being a blind spot. Triage every finding into what to write now, what to propose to the owner, and what to report only; end with falsifiable forecasts for the next introspection to score; record it all as the Outcome.

## Implementing Skills

- praxis-flow-introspect: introspection, when the owner asks or after several runs
- praxis-refine-forecast: the scoring of forecasts against their Signals, and the review of the Signals
- praxis-create-forecast: a forecast, and the in-place adjustment of one
- praxis-create-introspection: an introspection's item
- praxis-refine-introspection: corrections to an item, and clearing one

## Conditions for Revision

`praxis-flow-introspect` changes how it is run.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- none known

## Domain Alignment

Reinforcing:
- Value: Transparency
- Rule: Every Prompt MUST Follow the Flow

Ambiguous:
- none known

Contradictory:
- none known
