# Pattern: Promote a Factory Product

Pattern created: 2026-11-24T19:09:56-08:00
Pattern modified: 2026-11-24T19:09:56-08:00

Status: Hypothesized

Confidence: Low

## Description

Move a factory product to a new stage and confidence when its evidence meets the factory lifecycle: review it and record the evidence, then let `promote.py` write every record and, for a skill entering or leaving Stable, its link.

## Origin

Taken from the workspace's Pattern of the same name, without its run evidence; no recorded use on this branch.

## Context

A product's evidence matches a row of the table in `praxis-promote-factory`, or the owner asks for a promotion or retirement.

## Procedure

Match the product's evidence to a move the factory lifecycle allows; for Stable, review it; make the move without asking; write the move everywhere it is recorded, installing or uninstalling a skill when its confidence crosses an install threshold (the install path in its row, a symlink at its factory path); check.

1. Skill: `praxis-promote-factory` (a promotion, demotion or retirement of a factory product)

## Conditions for Revision

A promoted product causes a detrimental or harmful outcome that its review should have caught, or `promote.py` writes a record the lifecycle does not allow.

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
