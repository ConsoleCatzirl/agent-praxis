# Learning Lifecycle

This document defines the lifecycle stages for learnings tracked in `.praxis/state/learnings.md`.
A Learning is one thing the run learned, written down when the run is recorded and shown to the user when the run is reported.

## Stages

- Recorded
- Reported

## Stage Flow

```
New -> Recorded
Recorded -> Reported
Reported -> Cleared
```

## Stage Promotion

Promotion through Flow State stages happens as each stage's named `praxis-flow-` skills progress through a flow iteration.

## Stage 1: Recorded

The Learning has been written in `.praxis/state/learnings/` from what the run's Analyses and `praxis-flow-learn` found, and has not yet been told to the user.

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-record`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Reported`:
- `praxis-flow-report`

## Stage 2: Reported

The Learning has been given to the user in the summary of `praxis-flow-report`.

### Entry Skills

Source stages and the skills that transition into this stage:

`Recorded`:
- `praxis-flow-report`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`
