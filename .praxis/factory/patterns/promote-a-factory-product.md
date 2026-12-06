# Pattern: Promote a Factory Product

Pattern created: 2026-11-22T12:48:35-08:00
Pattern modified: 2026-11-22T17:07:32-08:00

Status: Hypothesized

Confidence: Medium

## Description

Move a factory product to a new stage and confidence when its evidence meets the factory lifecycle: review it and put the evidence in the commit message, then let `promote.py` write every record and, for a skill entering or leaving Stable, its link.

## Origin

Praxis Template.

## Context

A product's evidence matches a row of the table in `praxis-promote-factory`, or the owner asks for a promotion or retirement.

## Procedure

Match the product's evidence to a move the factory lifecycle allows; for Stable, review it; make the move without asking; write the move everywhere it is recorded, installing or uninstalling a skill when its confidence crosses an install threshold (the install path in its row, a symlink at its factory path); check.

## Implementing Skills

- praxis-promote-factory: a promotion, demotion or retirement of a factory product

## Conditions for Revision

A promoted product causes a detrimental or harmful outcome that its review should have caught, or `promote.py` writes a record the lifecycle does not allow.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Create a Praxis Component

## Domain Alignment

Reinforcing:
- none known

Ambiguous:
- none known

Contradictory:
- none known
