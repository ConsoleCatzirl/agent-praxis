# Pattern: Add or Refine a Signal

Pattern created: 2026-11-24T19:09:56-08:00
Pattern modified: 2026-11-24T19:09:56-08:00

Status: Hypothesized

Confidence: Low

## Description

Add a Signal to `.praxis/tracking/signals/`, or change one, from `templates/signal-template.md`: a description, a metric a script computes (extending `flow-signals.py` when the metric is mechanical), its purpose, and its values; list it in `tracking/signals.md`; check cohesion and templates.

## Origin

Taken from the workspace's Pattern of the same name, without its run evidence; no recorded use on this branch.

## Context

A reflection, introspection or Learn finds a part of the Flow that no Signal measures, or a Signal that measures it badly.

## Procedure

Write or revise the Signal so that its metric can be computed by a script, list it, extend the script that computes it, compute it over the recorded runs, and check.

1. Skill: `praxis-create-signal` (a new or revised Signal)

## Conditions for Revision

A Signal added by this Pattern cannot be computed, or reads the same in every run (it does not discriminate).

## Evidence Notes

None yet: taken from the workspace's Pattern, without its evidence.

## Confidence Alignment

Correlated confidence levels:
- none known

## Domain Alignment

Reinforcing:
- none known

Ambiguous:
- none known

Contradictory:
- none known
