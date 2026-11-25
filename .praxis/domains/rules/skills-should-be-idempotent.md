# Rule: Skills SHOULD Be Idempotent

Rule created: 2026-11-24T18:38:16-08:00
Rule modified: 2026-11-24T18:38:16-08:00

Status: Proposed

Confidence: Medium

## Description

A skill SHOULD be safe to invoke more than once on the same input without harmful side effects.

## Protection

The April branch's technical standard for certified skills: a retry after an interruption must not do damage.

## Violation

A skill that duplicates or corrupts its output when run twice.

## Exceptions

None.

## Conditions for Revision

The adopting project's owner finds the rule impractical for their work, or in conflict with another.

## Domain Alignment

Reinforcing:
- Value: Idempotency

Ambiguous:
- none known

Contradictory:
- none known
