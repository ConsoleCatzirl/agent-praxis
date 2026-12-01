# Pattern: Add or Refine a Signal

Pattern created: 2026-11-21T01:10:20-08:00
Pattern modified: 2026-11-22T13:47:19-08:00

Status: Hypothesized

Confidence: Low

## Description

Add a Signal to [.praxis/tracking/signals/](../../tracking/signals/), or change one, from [.praxis/templates/signal-template.md](../../templates/signal-template.md): a description, a metric a script computes (extending `flow-signals.py` when the metric is mechanical), its purpose, and its values; list it in [.praxis/tracking/signals.md](../../tracking/signals.md); check cohesion and templates.

## Origin

Praxis Template.

## Context

A reflection, introspection or Learn finds a part of the Flow that no Signal measures, or a Signal that measures it badly.

## Procedure

Write or revise the Signal so that its metric can be computed by a script, list it, extend the script that computes it, compute it over the recorded runs, and check.

## Implementing Skills

- praxis-create-signal: a new or revised Signal

## Conditions for Revision

A Signal added by this Pattern cannot be computed, or reads the same in every run (it does not discriminate).

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Track Confidence

## Domain Alignment

Reinforcing:
- none known

Ambiguous:
- none known

Contradictory:
- none known
