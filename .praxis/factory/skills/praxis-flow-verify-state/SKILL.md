---
name: praxis-flow-verify-state
description: Verify current praxis state
confidence: Low
complexity: Structural
implements:
  - Verify Praxis State
---

# Skill: Praxis Verify State

Determine the state of the current flow iteration.

## Origin
Praxis Template

## Purpose
Verify understanding of the current iteration state.

## When to Use
Iteration state needs to be confirmed.

## How it Works
Run `state.py check complete`, which reads every state item against its lifecycle, and check that `.praxis/` has nothing uncommitted.

## Requirements
None

## Inputs
None

## Procedure

1. Run `python3 -I .praxis/factory/scripts/state/state.py check complete`. It prints `ok: no state items` when the state is cleared, `ok` when every item is in a stage its lifecycle clears from and every Plan has its Prediction and, unless it was Rejected, its Outcome and Analysis; otherwise one line per finding.
2. Run `git -C .praxis status --porcelain` and check that it prints nothing: every change to `.praxis/` is committed.
3. If either step reports anything, stop and summarize the in-progress Tasks and Plans from its findings and from `state.py list task` and `state.py list plan`.
4. Report that the current iteration is verified complete, or that state is cleared.

## Output
Current state of Tasks and Plans.

## Success Criteria
Either every check passes and the iteration is reported verified complete, or a failed check stops the skill with a summary of the in-progress Tasks and Plans. Nothing is changed.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
