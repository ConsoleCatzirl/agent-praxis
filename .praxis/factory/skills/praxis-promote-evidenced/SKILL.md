---
name: praxis-promote-evidenced
description: Move an evidence-based item (belief, environment, expectation, pattern) between lifecycle stages (Hypothesized, Evidenced, Established, Challenged, Debunked, Cleared) when its evidence meets the conditions. Use when an item's status or confidence should change.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Promote Evidenced

Promote, challenge, or debunk an evidence-based item.

## Origin
Praxis Template

## Purpose
Move an item only on independent evidence, and record that evidence.

## When to Use
When an Analysis, introspection, self-reflection, or the user shows evidence that a belief, environmental condition, expectation, or pattern should change stage.

## How it Works
The skill reads the item and its Evidence Notes, finds the move the evidence supports in the table below, and checks it against [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md) and [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md). Evidence is independent when it comes from a differing situation: several uses inside one Flow run are one piece of evidence. Domain items change through `praxis-refine-<domain>`; patterns through `praxis-refine-pattern`.

| Move | Confidence | Evidence required |
|------|-----------|-------------------|
| New to Hypothesized | Low | The first observation or inference that suggests a pattern or truth |
| New to Hypothesized | Medium | A direct user request or statement; a Low item confirmed once |
| Hypothesized to Evidenced | Medium | Independent supporting evidence, and none contradicting; or a Challenged item (Medium) judged correct, with or without changes |
| Evidenced to Established | Medium | Consistent confirmation without contradiction |
| Evidenced to Established | High | A Challenged High item judged correct without alteration |
| Established to Established | High or Complete | Resilience across a variety of contexts; exceptional consistency; a Complete item contradicted once returns to High |
| Evidenced or Established to Challenged | Low or Medium | Counter-evidence appears; the context or conditions change significantly; introspection flags an inconsistency; a direct user request |
| Challenged to Evidenced | Medium or High | The item is altered to resolve the contradiction and supporting evidence follows |
| Challenged to Established | Medium or High | The contradiction is resolved with the item upheld |
| Hypothesized or Challenged to Debunked | None | The item is deemed unfounded; a direct user request |
| Debunked to Cleared | None | The item is removed from `.praxis/` and the change committed to git |

## Requirements
An existing item in a domain or in [.praxis/factory/patterns/](../../patterns/) that follows the evidence-based lifecycle, and evidence for the move.

## Inputs
The item, the proposed move, and the evidence (state files, commits, or user statements).

## Procedure
1. Read the item, its Evidence Notes (a summary), the commit messages that carry its evidence (`git log --grep`), [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md), and [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md) if they are not already in context.
2. Count the independent pieces of evidence for and against, and match them to a row of the table. If no row matches, stop: the item does not move.
3. Check the move: the stage move is an edge of the Stage Flow in [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md), the confidence move is a path in [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md), and the new stage allows the new confidence. If any check fails, stop.
4. A domain item moving to Debunked or Cleared is judged case by case, like any domain change (`CLAUDE.md`, "Domain and Tracking Changes"); a move up through Evidenced and Established is a tracking change and needs none. An item from a direct user statement is not demoted on the agent's authority.
5. Put the evidence in the commit message and revise the summary in the item's Evidence Notes (the count of independent pieces and the reason, no dated line), then write the new Status, Confidence and `modified` time into the item and its row in `.praxis/tracking/confidence/${table}.csv` (beliefs, expectations, patterns).
6. Commit as one logical change.

## Output
An item at its new stage and confidence, with its summary in Evidence Notes revised and the evidence in the commit message, an updated tracking row, and a commit.

## Success Criteria
- The move is a legal path and matches a row of the table.
- Evidence is independent, and its sources are named.
- The tracking row agrees with the item.

## Domain Alignment

None recorded yet; the domain lists are still being populated.

## Related Skills

- praxis-refine-belief
- praxis-refine-expectation
- praxis-refine-environment
- praxis-refine-pattern
- praxis-promote-assertion
- praxis-flow-learn

## Troubleshooting

### Issue: Evidence from one run counted several times

Identifying:
The supporting uses are all in the same Flow run.

Solution:
Count them once.

### Issue: Contradicting evidence for an Established item

Identifying:
An Outcome contradicts an item at High or Complete.

Solution:
Move it to Challenged, not to Debunked; Debunked needs the item to have been unfounded.

## Notes

None yet.
