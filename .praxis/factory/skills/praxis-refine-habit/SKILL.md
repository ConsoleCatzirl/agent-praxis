---
name: praxis-refine-habit
description: Change an existing habit in `.praxis/factory/habits/`, keeping every step deterministic and its level at Structural or below, with its README and tracking row updated. Use when a habit's steps, a product it names, or its purpose changes.
confidence: Low
complexity: Qualitative
implements:
  - Refine a Praxis Component
---

# Skill: Praxis Refine Habit

Change a habit in the factory.

## Origin
Praxis Template

## Purpose
Keep a habit right as the products it names change: the smallest change that fits the reason, with its level and its users kept in step.

## When to Use
When a product a habit names changes or is retired, a skill needs the habit to do a little more or less, or the habit fails as written.

## How it Works
The skill classifies the change, edits the README, recomputes the level, updates the tracking row, and checks the habit and the skills that name it.

## Requirements
The habit exists in [.praxis/factory/habits/](../../habits/) and has a row in [.praxis/tracking/confidence/habits.csv](../../../tracking/confidence/habits.csv).

## Inputs
The habit's name and the reason for the change.

## Procedure
1. Read the following files if they are not already in context: `.praxis/factory/habits/${habit}/README.md`, its row in [.praxis/tracking/confidence/habits.csv](../../../tracking/confidence/habits.csv), [.praxis/templates/habit-template.md](../../../templates/habit-template.md), and [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md).
2. Classify the change: a fix (the habit does not do what its README says), an extension (add the fewest steps; if its Purpose would no longer fit in one sentence, create a second habit with `praxis-create-habit`), or a step that would need judgement (stop: that belongs in a skill).
3. Edit the README: the Procedure, then Complexity as the highest level of its steps (never above Structural), Interface, Tests, and run `python3 -I .praxis/factory/scripts/factory/factory.py touch habit ${habit}` for the `modified` timestamp.
4. Run the sequence once as written and record the result under Tests.
5. Update the row in [.praxis/tracking/confidence/habits.csv](../../../tracking/confidence/habits.csv): a major revision ([.praxis/glossary.md](../../../glossary.md), "Major revision") of a habit at High lowers it to Medium (a minor or patch revision changes no confidence) and keeps it Stable (factory lifecycle, the hysteresis at Medium), with `python3 -I .praxis/factory/scripts/promote/promote.py habit ${habit} --confidence Medium`; the plan and revision counts are left to `plan-counts.py` (Learn).
6. Read each skill that names the habit (`grep -rl "factory/habits/${habit}/" .praxis/factory/skills`) and fix any step the change breaks (`praxis-refine-skill`).
7. Run `python3 -I .praxis/factory/scripts/checks/checks.py`: it must exit 0.
8. Commit the habit, its row and any skill changed as one logical change with `git -C .praxis`, giving the reason in the message. The commit carries the trailer of its kind: `Revision: breaking` for a major revision, `Revision: feature` for a minor one, and `Revision: fix` or none for a patch ([.praxis/glossary.md](../../../glossary.md), "Major revision").

## Output
The changed habit, its tracking row, any skill that names it, and a commit.

## Success Criteria
- Every step still names a script, hook, tool or habit that exists, and none needs judgement.
- The declared Complexity equals the highest of its steps and is not above Structural.
- `checks.py` exits 0.

## Domain Alignment

Aligned
- Rule: Every Habit Step MUST Name a Factory Product Other Than a Skill or Agent

Unaligned
- none known

## Related Skills

- praxis-create-habit
- praxis-refine-skill
- praxis-promote-factory

## Troubleshooting

### Issue: A product the habit names was retired

Identifying:
`checks.py` reports a step with no level, or a path that does not exist.

Solution:
Replace the step with the product that superseded it, or retire the habit if nothing does.

## Notes

None yet.
