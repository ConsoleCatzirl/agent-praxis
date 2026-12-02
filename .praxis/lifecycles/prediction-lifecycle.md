# Prediction Lifecycle

This document defines the lifecycle stages for predictions tracked in `.praxis/state/predictions.md`.
Predictions are anticipations of task outcomes made during the Plan phase.

## Stages

- Created
- Approved
- Rejected
- Actualized
- Analyzed
- Bypassed

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> [ Created | Bypassed ]
Created -> [ Rejected | Approved ]
Approved -> Actualized
[ Rejected | Actualized ] -> Analyzed
[ Analyzed | Bypassed ] -> Cleared
```

## Stage Promotion

Promotion through Flow State stages happens as each stage's named `praxis-flow-` skills progress through a flow iteration.

## Stage 1: Created

Anticipated outcomes are documented in `.praxis/state/predictions/`

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-predict`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Rejected`:
- `praxis-flow-discern`

`Approved`:
- `praxis-flow-discern`

## Stage 2: Rejected

Anticipated Outcomes are detrimental or harmful. No Actualized Outcomes.
The Plan must not be performed.

### Entry Skills

Source stages and the skills that transition into this stage:

`Created`:
- `praxis-flow-discern`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Analyzed`:
- `praxis-flow-analyze`

## Stage 3: Approved

This Prediction's Plan is approved and ready to be performed.

### Entry Skills

Source stages and the skills that transition into this stage:

`Created`:
- `praxis-flow-discern`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Actualized`:
- `praxis-flow-act`

## Stage 4: Actualized

Actualized outcomes are documented in `.praxis/state/outcomes/`

### Entry Skills

Source stages and the skills that transition into this stage:

`Approved`:
- `praxis-flow-act`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Analyzed`:
- `praxis-flow-analyze`

## Stage 5: Analyzed

Anticipated and Actualized outcomes (or rejection reason) have been compared and learnings have been documented.

### Entry Skills

Source stages and the skills that transition into this stage:

`Rejected`:
- `praxis-flow-analyze`

`Actualized`:
- `praxis-flow-analyze`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`

## Stage 6: Bypassed

A Plan for all Trivial complexity Tasks, bypassing planning, prediction, and discernment

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-decompose`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`
