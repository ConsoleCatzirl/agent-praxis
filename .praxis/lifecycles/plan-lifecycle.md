# Plan Lifecycle

This document defines the lifecycle stages for plans tracked in `.praxis/state/plans.md`.
A Plan is a list of Tasks to perform during Act

## Stages

- Proposed
- Approved
- Rejected
- Completed
- Bypassed

## Stage Flow

```
New -> [ Proposed | Bypassed ]
Proposed -> [ Approved | Rejected ]
Approved -> Completed
[ Rejected | Completed | Bypassed ] -> Cleared
```

## Stage Promotion

Promotion through Flow State stages happens as each stage's named `praxis-flow-` skills progress through a flow iteration.

## Stage 1: Proposed

A list of Plans are written that complete all Task criteria.

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-plan`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Approved`:
- `praxis-flow-discern`

`Rejected`:
- `praxis-flow-discern`
- `praxis-flow-predict`

## Stage 2: Approved

The Plan is recorded and awaiting execution.

### Entry Skills

Source stages and the skills that transition into this stage:

`Proposed`:
- `praxis-flow-discern`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Completed`:
- `praxis-flow-act`

## Stage 3: Completed

All Plans have finished execution. Document Outcomes and any artifacts produced.

### Entry Skills

Source stages and the skills that transition into this stage:

`Approved`:
- `praxis-flow-act`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`

## Stage 4: Rejected

Plan will not be performed.

### Entry Skills

Source stages and the skills that transition into this stage:

`Proposed`:
- `praxis-flow-discern`
- `praxis-flow-predict`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`

## Stage 5: Bypassed

A Plan for all Trivial complexity Tasks, bypassing Predict and Discern

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-plan`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`
