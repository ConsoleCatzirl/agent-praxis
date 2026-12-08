---
name: praxis-flow-plan
description: Create a Plan for a list of Tasks
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Plan

Determine an appropriate list of patterns and one-off skills, tools, and commands to address each current Task.

## Origin
Praxis Template

## Purpose
Establish a sequence of Patterns to fulfill a set of Tasks

## When to Use
After decomposing a prompt into Tasks, before anticipating a prediction

## How it Works

## Requirements

Tasks decomposed from a user prompt

## Inputs

Tasks in `.praxis/state/tasks.md`

## Procedure

1. Read each Task in `.praxis/state/tasks/${task}.md`.
2. For any Identified Trivial Tasks (`.praxis/state/README.md`, "Complexity Levels"; a Task asking for falsifiable synthesis or analysis is never Trivial, even when the answer is only conversation): create a Bypassed Plan listing them at Trivial, with its Bypassed Prediction and Bypassed Outcome, and mark the Tasks Approved, then Completed. Then complete the Tasks (the answer, the explanation) and write what was done into the Outcome.
3. Read the following files if they are not already in context:
   - `.praxis/{domains,factory}/*md`
4. Read any existing Plans in `.praxis/state/plans/`, noting the Plan status and the Tasks it completes.
5. For every Identified Task, new or left from an earlier prompt (every Task in `.praxis/state/tasks/` that is not Completed or Rejected goes into a Plan of this run or is Rejected with a Note naming the reason; none is set aside):
   1. Review the Task for any major violations with domain items, if any are found then mark the Task Rejected with a Note naming the reason, otherwise mark it Approved.
6. Create a Bypassed Plan for any Approved Trivial Tasks.
7. Interview the user for clarity on the other Approved Tasks, before grouping them: what is open or ambiguous in their criteria, which of several ways of meeting them the user wants, and every choice a Plan would otherwise write as a step that waits on the user, since Discern does not approve a Plan on a condition. Put each question as a choice prompt, a recommendation first, wherever the answer is the user's to give; write each answer into its Task's Notes and plan from it. When nothing is unclear, say so to the user in a line and continue.
8. For any other Approved Tasks, current or pre-existing, group the Tasks based on dependency and similarity.
9. For each group of Tasks, create a Plan to complete those Tasks:
   1. A Rejected Plan covering the same Tasks can be informative; a revision cites the Rejected Plan it revises in its Notes.
   2. The Procedure for a Plan stays an ordered list of numbered steps (the Rule on the form of a Procedure covers skills, habits, and Patterns, not Plans), each naming a Pattern and the skill that implements it chosen for this situation: `N. Pattern: <name> — Skill: <skill> (<what it does here>)`. The Plan's Complexity is the highest level of those skills.
   3. A Pattern is a general procedure, written in lists, tables, and diagrams; its Implementing Skills list the skills that carry it out, each for a situation, and a skill's steps may name habits, scripts and other products.
   4. Identify appropriate existing Patterns to complete the Tasks for this Plan, prioritizing based on confidence, and for each the implementing skill that fits the situation.
   5. If no existing Pattern can address a current Task:
      1. If an existing Pattern can address the Task with minimal change to the Pattern, preserving the original purpose for the Pattern, add that minimal change to the Plan.
      2. If a Pattern fits but none of its skills fits the situation, write a new implementing skill ([.praxis/factory/skills/praxis-create-skill/SKILL.md](../praxis-create-skill/SKILL.md)) in a Plan this Plan depends on.
      3. If no existing Pattern is appropriate for modification, create a new Pattern ([.praxis/factory/skills/praxis-create-pattern/SKILL.md](../praxis-create-pattern/SKILL.md)) with at least one implementing skill, existing or new; a new skill is created in a Plan this Plan depends on.
   6. Create the Plan from [.praxis/templates/plan-template.md](../../../templates/plan-template.md) in `.praxis/state/plans/` (a Bypassed Plan takes the status Bypassed), add its entry to `.praxis/state/plans.md`, and change its status only by moves the lifecycle gives.
   7. Before the Plan is committed, check by hand what a script would: every path it names resolves, every edit anchor occurs exactly once, every count it states is confirmed by a command, each step's skill exists and implements the Pattern it names, and the Plan's Complexity is the highest level of its skills; resolve what you find. A skill that a Plan this one depends on creates does not exist yet: say so in this Plan's Notes instead of resolving it.

## Output

One or more Plans in `.praxis/state/plans.md`

## Success Criteria

Plans have been written to state

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
