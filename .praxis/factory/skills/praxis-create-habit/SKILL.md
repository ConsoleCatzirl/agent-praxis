---
name: praxis-create-habit
description: Create a new habit in `.praxis/factory/habits/`, an ordered list of scripts, hooks, tools or other habits at Structural or below, with its list entry and tracking row. Use when a sequence of deterministic products recurs in skills or runs, or a skill needs one.
confidence: Low
complexity: Qualitative
implements:
  - Create a Praxis Component
  - Track Confidence
---

# Skill: Praxis Create Habit

Create a new habit in the factory.

## Origin
Praxis Template

## Purpose
Give a recurring sequence of deterministic products one name, a tracked confidence and a checked level, so that skills run it the same way every time.

## When to Use
When the same sequence of scripts, hooks, tools or habits recurs in the steps of skills or in the Plans of several runs, or a skill being written needs one. A sequence that needs judgement between its steps is a skill, not a habit.

## How it Works
The skill checks that the habit is needed and deterministic, writes its README from [.praxis/templates/habit-template.md](../../../templates/habit-template.md), registers it with `add-item`, and checks it with `complexitycheck.py`.

## Requirements
- The sequence: every step a script, hook, tool or habit that exists.
- [.praxis/templates/habit-template.md](../../../templates/habit-template.md), [.praxis/factory/habits/README.md](../../habits/README.md) and [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md) have been read.

## Inputs
The habit's name, its steps, and the skills or runs where the sequence recurs.

## Procedure
1. Read the following files if they are not already in context: [.praxis/templates/habit-template.md](../../../templates/habit-template.md), [.praxis/factory/habits/README.md](../../habits/README.md), [.praxis/factory/habits.md](../../habits.md), [.praxis/domains/rules/every-habit-step-must-name-a-factory-product-other-than-a-skill-or-agent.md](../../../domains/rules/every-habit-step-must-name-a-factory-product-other-than-a-skill-or-agent.md), and [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md).
2. Check [.praxis/factory/habits.md](../../habits.md) for a habit with the same name or the same steps. If one exists, stop and use `praxis-refine-habit`.
3. Check every step: it names a script, hook, tool or habit that exists, never a skill, an agent or a Pattern, and nothing between two steps needs judgement. If a step needs judgement, stop: the sequence belongs in a skill (`praxis-create-skill`), which may name a smaller habit.
4. Scaffold it with `python3 -I .praxis/factory/scripts/factory/factory.py create habit ${habit} --purpose "<one sentence>" --complexity <level> --origin "<the Task or Plan>"` (`--dry-run` first when unsure): it writes the README from the template with both timestamps, Status `Unstable` and Confidence `Low`, lists the habit and adds its tracking row at `Unstable`, `Low`, `0`. A habit whose files already exist is listed and tracked with `python3 -I .praxis/factory/scripts/add-item/add-item.py --register habit ${habit}` instead. Then write the README's Procedure (one numbered step per product, by type and path, a habit by its name), Interface (what it takes and gives), Tests (a run of the sequence and its result), Conditions for Revision and Domain Alignment; set Complexity to the highest level of its steps (Regex, Mechanical or Structural) in the scaffold command.
5. Run the sequence once as written, and record the result under Tests; fix any step that cannot be run as written.
6. Change each skill whose steps run the sequence to name the habit by path (`praxis-refine-skill`).
7. Run `python3 -I .praxis/factory/scripts/checks/checks.py`: it must exit 0 (its complexitycheck reports a step that names a skill, an agent, a Pattern or nothing, a cycle, and a level above Structural).
8. Commit the habit, its list entry, its tracking row and the skills that now name it as one logical change with `git -C .praxis`.

## Output
A new habit under [.praxis/factory/habits/](../../habits/), its list entry and tracking row, the skills that name it, and a commit.

## Success Criteria
- Every step names a script, hook, tool or habit that exists, and none needs judgement.
- The declared Complexity equals the highest of its steps and is not above Structural.
- `checks.py` exits 0.

## Domain Alignment

Aligned
- Rule: Every Habit Step MUST Name a Factory Product Other Than a Skill or Agent
- Practice: Right-Size a Task to the Least Powerful Machine That Does It

Unaligned
- none known

## Related Skills

- praxis-refine-habit
- praxis-create-script
- praxis-create-skill
- praxis-refine-skill

## Troubleshooting

### Issue: The sequence needs a decision between steps

Identifying:
A step's input depends on reading or judging the previous step's output.

Solution:
Split it: the deterministic runs become habits, and a skill holds the decision and names the habits.

## Notes

None yet.
