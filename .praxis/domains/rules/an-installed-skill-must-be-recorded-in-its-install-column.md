# Rule: An Installed Skill MUST Be Recorded in Its Install Column

Rule created: 2026-11-24T17:18:59-08:00
Rule modified: 2026-11-30T01:28:33-08:00

Status: Proposed

Confidence: Low

## Description

A skill MUST be in exactly one of `.praxis/factory/skills/` and `.claude/skills/<name>/`, and the `install` column of its row in `.praxis/tracking/confidence/skills.csv` MUST be `.claude/skills/` if and only if it is in `.claude/skills/<name>/`, and empty otherwise. A skill moves between the two only as `praxis-promote-factory` gives (High confidence, Medium for a `praxis-flow-*` skill, and out again only at None or when Retired), by a move that leaves nothing behind.

## Protection

The agent finds installed skills only in `.claude/skills/<name>/`, and the factory finds the rest in `.praxis/factory/skills/`; a copy in both places, or an install the table does not show, makes the two disagree about what the agent can use and which confidence applies.

`praxis-install-skill` carries out the move and the record together.

## Violation

A skill directory in both places; a skill in `.claude/skills/<name>/` whose `install` column is empty; an `install` column set for a skill that is not in `.claude/skills/<name>/`; a skill moved before `praxis-promote-factory` gives the move.

## Exceptions

None.

## Conditions for Revision

`praxis-promote-factory` changes its thresholds for installing, or the places skills live.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
