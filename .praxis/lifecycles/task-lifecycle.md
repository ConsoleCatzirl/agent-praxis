# Task Lifecycle

Tasks are created by `praxis-flow-decompose` in the Plan phase of the Praxis Flow, with the purpose and criteria for the Plans created by `praxis-flow-plan` in the same phase.

## Stages

- Identified
- Approved
- Rejected
- Completed

## Stage Flow

```
New -> Identified
Identified -> [ Approved | Rejected ]
Approved -> [ Completed | Rejected ]
[ Completed | Rejected ] -> Cleared
```

## Stage Promotion

Promotion through Flow State stages happens as each stage's named `praxis-flow-` skills progress through a flow iteration.

## Stage 0: Identified

The Tasks for the Plan Actions are documented.

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-decompose`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Approved`:
- `praxis-flow-plan`
- `praxis-flow-discern`

`Rejected`:
- `praxis-flow-plan`
- `praxis-flow-predict`

## Stage 1: Approved

The task is recorded and awaiting execution. Its Plan's dependencies must be Completed before it is performed.

### Entry Skills

Source stages and the skills that transition into this stage:

`Identified`:
- `praxis-flow-plan`
- `praxis-flow-discern`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Completed`:
- `praxis-flow-act`

`Rejected`:
- `praxis-flow-discern`

## Stage 2: Completed

All sub-tasks are finished. Document outcomes and any artifacts produced.

### Entry Skills

Source stages and the skills that transition into this stage:

`Approved`:
- `praxis-flow-act`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`

## Stage 3: Rejected

Tasks will not be performed.

### Entry Skills

Source stages and the skills that transition into this stage:

`Identified`:
- `praxis-flow-plan`
- `praxis-flow-predict`

`Approved`:
- `praxis-flow-discern`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`
