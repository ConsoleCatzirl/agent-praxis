# Pattern: Extract Lower-Complexity Components

Pattern created: 2026-11-22T11:20:59-08:00
Pattern modified: 2026-11-22T13:47:19-08:00

Status: Hypothesized

Confidence: Medium

## Description

Move a part of a factory product that needs a lower complexity level than its product gives it into a product of its own at that level, and have the original product run it. The part is a whole skill none of whose steps needs judgement (it becomes a script), a run of steps a script could do, or a part of a script another product needs alone. Step 1 finds and records the candidates and chooses which to extract now; when none is chosen, the Pattern ends after step 1, which is how a search on its own (over all skills, or during introspection) uses it.

## Origin

Praxis Template.

## Context

A Plan names a product with a part below its level, or a search over the factory is due (the owner asks, or introspection runs).

## Procedure

Rate the steps of the products in scope; record each part that needs a lower level than its product gives it as a candidate; for each candidate chosen, create the product at the part's level, have the original run it and declare its level again, and check the levels. With no candidate chosen, the search alone is the result.

## Implementing Skills

- praxis-find-lower-complexity-components: the search, and the choice of what to extract

## Conditions for Revision

An extraction leaves the original product harder to follow or to run than before, or the candidates the search finds are repeatedly not worth extracting.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Create a Praxis Component
- Pattern: Refine a Praxis Component

## Domain Alignment

Reinforcing:
- none known

Ambiguous:
- none known

Contradictory:
- none known
