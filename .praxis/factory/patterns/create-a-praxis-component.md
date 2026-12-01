# Pattern: Create a Praxis Component

Pattern created: 2026-11-21T00:11:27-08:00
Pattern modified: 2026-11-22T19:02:28-08:00

Status: Hypothesized

Confidence: Medium

## Description

Create a new Praxis component with the `praxis-create-<type>` skill for its type: a factory product (agent, habit, hook, Pattern, script, skill, or tool), which starts Unstable (a Pattern, Hypothesized) at Low, listed in `.praxis/factory/<type>s.md` with its confidence row; or a lifecycle or template for a new kind of item, named where its items are described. Each passes the checks before it is committed. A Pattern's general procedure is carried out by skills (Rule: Every Pattern MUST Be Implemented by at Least One Skill).

## Origin

Praxis Template.

## Context

A Plan needs a factory product that does not exist yet, or the owner asks for one.

## Procedure

Check that no component already does the job; choose the type it calls for (a habit or script for deterministic work, a skill for judgement or to implement a Pattern, a Pattern for a general procedure, a lifecycle for a new kind of item's stages, a template for its form); write it from its type's template; register it where its type is listed (a product's list entry and tracking row at its starting stage and confidence, a lifecycle's README entry); run all the checks; commit.

## Implementing Skills

- praxis-create-skill: a skill
- praxis-create-script: a script
- praxis-create-habit: a habit
- praxis-create-pattern: a Pattern
- praxis-create-agent: an agent
- praxis-create-hook: a hook
- praxis-create-tool: a tool
- praxis-create-lifecycle: a lifecycle for a new kind of item (not a product, but the same Pattern: written from a template, checked, and registered)
- praxis-create-template: a template for a new kind of item

## Conditions for Revision

A `praxis-create-<type>` skill changes its procedure, or a product created by this Pattern fails its checks after it was committed.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Add Domain Entry

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
