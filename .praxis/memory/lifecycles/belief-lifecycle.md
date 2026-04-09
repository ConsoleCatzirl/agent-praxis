# Belief Lifecycle

This document defines the lifecycle stages for beliefs held in beliefs.md. Every belief progresses through stages based on the evidence supporting it.

## Stages

- Hypothesized
- Evidenced
- Established
- Challenged
- Revised
- Abandoned

## Stage Flow

Hypothesized -> [ Evidenced | Abandoned ]
Evidenced -> [ Established | Abandoned ]
Established -> Challenged -> [ Established | Revised | Abandoned ]
Revised -> Challenged -> [ Revised | Abandoned ]

## Stage 1: Hypothesized

A belief is formed from a single observation or inference. It has not yet been confirmed by additional evidence.

**Entry trigger:** First occurrence of an observation that suggests a pattern or truth.
**Confidence:** Low
**Exit trigger:** A second independent observation supports the belief.

## Stage 2: Evidenced

The belief is supported by 2 or more independent observations. It is plausible but not yet consistently confirmed.

**Entry trigger:** Second supporting observation recorded.
**Confidence:** Medium
**Exit trigger:** Belief is consistently confirmed across many cycles, or contradicting evidence appears.

## Stage 3: Established

The belief has been confirmed repeatedly with no significant contradictions. It is treated as reliable for anticipation and decision-making.

**Entry trigger:** High confidence reached through consistent confirmation.
**Confidence:** High
**Exit trigger:** Contradicting evidence appears, or conditions change significantly.

## Stage 4: Challenged

Contradicting evidence has appeared. The belief is under review — it may be revised, or the contradiction may be explained away.

**Entry trigger:** An outcome contradicts the belief, or `introspect` flags inconsistency.
**Confidence:** Decreases from prior stage
**Exit trigger:** Contradiction is resolved (belief revised or contradiction explained).

## Stage 5: Revised

The belief has been updated based on new evidence (Revised).

- **Revised:** The statement is updated to reflect new understanding. The belief re-enters the lifecycle at Stage 1 or 2 depending on evidence strength.

**Entry trigger:** `introspect` proposes revision or abandonment; user approves via `consent`.

## Stage 6: Abandoned

The belief has been discarded as no longer supported (Abandoned) based on new evidence.

- **Abandoned:** The belief is removed from `beliefs.md`. The removal is logged in `belief-log.md`.

**Entry trigger:** `introspect` proposes revision or abandonment; user approves via `consent`.
