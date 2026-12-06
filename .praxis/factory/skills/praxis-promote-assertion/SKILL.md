---
name: praxis-promote-assertion
description: Move an assertion-based domain item (rule, principle, value, intention, opinion, practice) between lifecycle stages (Proposed, Asserted, Questioned, Abandoned, Cleared) when its evidence meets the conditions. Use when an item's status or confidence should change.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Promote Assertion

Promote, question, or abandon an assertion-based domain item.

## Origin
Praxis Template

## Purpose
Move an item only when the evidence required by the lifecycle is present, and record that evidence.

## When to Use
When an Analysis, introspection, self-reflection, or the user suggests that a rule, principle, value, intention, opinion, or practice should change stage: be asserted, questioned, abandoned, or cleared.

## How it Works
The skill reads the item, finds the move the evidence supports in the table below, and checks the move is a legal path in [.praxis/lifecycles/assertion-lifecycle.md](../../../lifecycles/assertion-lifecycle.md) and [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md). A move into Asserted, Abandoned, or Cleared needs the user's consent; the item's file and list are then updated through `praxis-refine-<domain>`.

| Move | Confidence | Evidence required |
|------|-----------|-------------------|
| New to Proposed | Low | Pattern recognition during learn; an indirect user statement |
| New to Proposed | Medium | A direct user statement with uncertainty; pattern recognition during introspection; the item has had a major revision |
| New or Proposed to Asserted | High | A direct user statement; or the item is tightly coupled with at least one other Asserted item, or two Established evidence-based items, and supports a helpful outcome |
| Asserted to Asserted | Complete | A direct user statement with certainty |
| Asserted to Questioned | Low or Medium | The item is a repeated source of contradiction; the user questions it or its consequences; it is a source of ambiguity (Medium) |
| Questioned to Asserted | High | The item's correctness, importance, and fitness are re-affirmed |
| Questioned to Proposed | Low or Medium | The item is revised for correctness, importance, or fitness |
| Any of Proposed, Asserted, Questioned to Abandoned | None | An explicit user request; the item is shown to be harmful or detrimental; three or more unresolvable contradictions |
| Abandoned to Cleared | None | The item is no longer useful for synthesis |

## Requirements
An existing item in [.praxis/domains/](../../../domains/), in a domain that follows the assertion-based lifecycle, and evidence for the move.

## Inputs
The item, the proposed move, and the evidence (state files, commits, or user statements).

## Procedure
1. Read the item, [.praxis/lifecycles/assertion-lifecycle.md](../../../lifecycles/assertion-lifecycle.md), and [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md) if they are not already in context.
2. Match the evidence to a row of the table. If no row matches, stop: the item does not move.
3. Check the move: the stage move is an edge of the Stage Flow in [.praxis/lifecycles/assertion-lifecycle.md](../../../lifecycles/assertion-lifecycle.md), the confidence move is a path in [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md), and the new stage allows the new confidence. If any check fails, stop.
4. For a move into Asserted, Abandoned, or Cleared, judge case by case whether the owner's word is needed (`CLAUDE.md`, "Domain and Tracking Changes"). Present a contradiction between Asserted items as thesis, antithesis, and a proposed synthesis ([.praxis/glossary.md](../../../glossary.md)) before abandoning either.
5. Put the evidence in the commit message and revise the item's summary of it (through `praxis-refine-<domain>`; no dated line), then write the new Status, Confidence and `modified` time into the item. For Cleared, remove the file with `git rm` and delete its entry in `.praxis/domains/${domain}.md`.
6. Commit as one logical change; for Cleared, git history is the record.

## Output
An item at its new stage and confidence, with its evidence in the commit message and its summary revised.

## Success Criteria
- The move is a legal path and matches a row of the table.
- The evidence is in the commit message and the item's summary is revised.
- Consent was obtained where required.
- A Cleared item is gone from its domain list and directory.

## Domain Alignment

None recorded yet; the domain lists are still being populated.

## Related Skills

- praxis-refine-rule
- praxis-refine-principle
- praxis-refine-value
- praxis-refine-intention
- praxis-refine-opinion
- praxis-refine-practice
- praxis-promote-evidenced
- praxis-flow-learn

## Troubleshooting

### Issue: The only evidence is one run

Identifying:
All of the support for the move is from a single Flow run.

Solution:
Do not move the item; record the observation and wait for independent evidence, unless the user directs the move.

### Issue: The user has asserted the item directly

Identifying:
The item came from a direct user statement and the evidence argues for a lower stage.

Solution:
Do not demote it on the agent's authority; present the evidence and let the user decide.

## Notes

None yet.
