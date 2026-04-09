# Task Lifecycle

Tasks are units of work created during the Plan phase of the Praxis Flow.

## Stages

- Create
- Pending
- In Progress
- Blocked
- Complete
- Finalized

## Stage Flow

Create -> [ Pending | Blocked ]
Pending -> In Progress -> [ Complete | Blocked ]
Complete -> Finalized

## Stage 0: Create

A task is created from a prompt action. Define:
- Task description
- Sub-tasks (if any)
- Dependencies on other tasks
- Priority relative to other tasks

## Stage 1: Pending

The task is recorded and awaiting execution. Dependencies must be satisfied before moving to In Progress.

## Stage 2: In Progress

The task is being executed. Log significant steps and any blockers encountered.

## Stage 3: Blocked

The task cannot proceed due to unmet dependencies or external factors. Document the blocker and conditions for unblocking.

## Stage 4: Complete

All sub-tasks are finished. Document outcomes and any artifacts produced.

## Stage 5: Finalized

The task is complete and all reflection has been recorded. The task can be archived.
