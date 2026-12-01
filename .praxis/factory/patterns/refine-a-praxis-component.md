# Pattern: Refine a Praxis Component

Pattern created: 2026-11-21T01:10:20-08:00
Pattern modified: 2026-11-22T19:41:10-08:00

Status: Hypothesized

Confidence: Low

## Description

Change an existing Praxis component: a factory product (agent, habit, hook, Pattern, script, skill, or tool) with the `praxis-refine-<type>` skill for its type; a lifecycle or template, which has no refine skill of its own, through Pattern: Propagate a Rule Through Documents, since a change to it changes what the items it governs must be. A Pattern step that would be prose is written into a skill first, and the step names the skill (Rule: Every Pattern MUST Be Implemented by at Least One Skill).

## Origin

Praxis Template.

## Context

A Plan changes a product that exists: a new step in a skill, a fix or extension of a script.

## Procedure

Make the smallest change that fits the reason, using an existing product where one does the job; update the product's description and tracking row; classify the change as a major (breaking: how the product is used changes), minor (feature: what it does changes) or patch (fix: neither) revision, and say so in the commit's `Revision:` trailer (`glossary.md`); a major revision lowers its confidence one level from High, leaving its stage to the confidence (the hysteresis at Medium); the others lower nothing; run its tests and all the checks, and commit only when they pass, with the reason.

## Implementing Skills

- praxis-refine-skill: a skill
- praxis-refine-script: a script
- praxis-refine-habit: a habit
- praxis-refine-pattern: a Pattern
- praxis-refine-agent: an agent
- praxis-refine-hook: a hook
- praxis-refine-tool: a tool

## Conditions for Revision

A `praxis-refine-<type>` skill changes its procedure, or a refined product fails its checks after the commit (then look first at whether the skill used carries the Procedure's checks before its commit).

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Create a Praxis Component

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
