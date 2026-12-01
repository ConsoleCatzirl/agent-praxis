# Rule: An Installed Skill MUST Be Recorded in Its Install Column

Rule created: 2026-11-24T17:18:59-08:00
Rule modified: 2026-11-30T15:38:48-08:00

Status: Proposed

Confidence: Low

## Description

A skill's files MUST be in exactly one of `.praxis/factory/skills/<name>/` and `.claude/skills/<name>/`: in the first while it is not installed, and in the second while it is, when `.praxis/factory/skills/<name>` MUST be a symlink to them. The `install` column of its row in [.praxis/tracking/confidence/skills.csv](../../tracking/confidence/skills.csv) MUST be `.claude/skills/<name>` if and only if it is installed, and empty otherwise. A skill moves between the two only as `praxis-promote-factory` gives (High confidence, Medium for a `praxis-flow-*` skill, and out again only at None or when Retired), by a move that leaves nothing behind but the symlink.

## Protection

The agent finds installed skills only in `.claude/skills/<name>/`, and the factory finds every skill by its own path in [.praxis/factory/skills/](../../factory/skills/); a copy in both places, an install the table does not show, or an installed skill whose factory path does not lead to its files makes the two disagree about what the agent can use and which confidence applies.

`promote.py` and `install.py` carry out the move and the record together.

## Violation

A skill directory in both places; an installed skill whose factory path is not a symlink to its files, or an uninstalled one whose factory path is a symlink; a skill in `.claude/skills/<name>/` whose `install` column is empty; an `install` column set for a skill that is not in `.claude/skills/<name>/`; a skill moved before `praxis-promote-factory` gives the move.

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
