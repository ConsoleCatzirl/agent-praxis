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
   - [.praxis/factory/README.md](../../../.praxis/factory/README.md)
2. Identify all Tasks contained in the user prompt, asking the user for any needed clarity.
3. Create each Identified Task with `python3 -I .praxis/factory/scripts/state/state.py` `new task "<name>"` (it builds the file in `.praxis/state/tasks/` from [.praxis/templates/task-template.md](../../../.praxis/templates/task-template.md), sets the status from the lifecycle, and lists it), and write the criteria, purpose, and notes into the file.
4. Tell the user, in plain conversation, the Tasks you identified: each one's name and what it asks, and anything you set aside or read in a particular way (an ambiguous phrase, a name taken to mean another), so a misreading is corrected before `praxis-flow-plan`.

## Output

One or more Identified Tasks, and a conversational summary of them for the user

## Success Criteria

All Tasks inferred from the user prompt are written to state, and the user has been told which they are.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
