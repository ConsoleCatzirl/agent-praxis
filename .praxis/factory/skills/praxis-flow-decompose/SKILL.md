---
name: praxis-flow-decompose
description: Decompose user prompt into tasks
confidence: Low
complexity: Qualitative
implements:
  - Propose a Design in Conversation, Then Run It as a Flow Task
---

# Skill: Praxis Decompose

Decompose the user prompt into a list of Tasks.

## Origin
Praxis Template

## Purpose

Create Tasks based on the user prompt.

## When to Use

When a user submits a prompt, before any action is taken.

## How it Works

## Requirements

Coherent user prompt

## Inputs

Coherent user prompt

## Procedure

1. Read the following files if they aren't already in context:
   - `.praxis/state/README.md`
   - [.praxis/factory/README.md](../../README.md)
2. Identify all Tasks contained in the user prompt, asking the user for any needed clarity.
3. Look for implicit Tasks: for each Task from step 2, ask what must exist or be done before it can be done that the prompt does not name, such as a factory product (a script, skill, hook or Pattern) to create first, or a file to read or a state to establish. Write each such prerequisite as its own Task, not as a step or criterion inside the Task that needs it, so that it is planned, predicted, performed and analyzed on its own. Name the prerequisites in the dependent Task's Notes (`Depends on Task: <name>`) so that `praxis-flow-plan` can order them. A prerequisite the prompt does name is an ordinary Task; a step that is a part of the Task's own work stays in the Task.
4. Create each Identified Task and each implicit Task with `python3 -I .praxis/factory/scripts/state/state.py` `new task "<name>"` (it builds the file in `.praxis/state/tasks/` from [.praxis/templates/task-template.md](../../../templates/task-template.md), sets the status from the lifecycle, and lists it), and write the criteria, purpose, and notes into the file.
5. Tell the user, in plain conversation, the Tasks you identified: each one's name and what it asks, which of them are implicit and what each is a prerequisite of and why, and anything you set aside or read in a particular way (an ambiguous phrase, a name taken to mean another), so that the user sees them and a misreading can be corrected at the interview of `praxis-flow-plan` (its step 7) or whenever the user says so.
6. Continue to `praxis-flow-plan`.

## Output

One or more Identified Tasks, and a conversational summary of them for the user

## Success Criteria

All Tasks inferred from the user prompt are written to state, each Task that depends on an implicit prerequisite names it in its Notes, and the user has been told which Tasks they are and which are implicit.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
