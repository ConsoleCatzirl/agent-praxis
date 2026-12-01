---
name: praxis-flow-decompose
description: Decompose user prompt into tasks
confidence: Low
complexity: Qualitative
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
3. Create an item in `.praxis/state/tasks/` for each Identified Task using the template [.praxis/templates/task-template.md](../../../templates/task-template.md).
4. Tell the user, in plain conversation, the Tasks you identified: each one's name and what it asks, and anything you set aside or read in a particular way (an ambiguous phrase, a name taken to mean another), so a misreading is corrected before the Plan is made.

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
