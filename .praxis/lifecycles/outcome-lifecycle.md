# Outcome Lifecycle

This document defines the lifecycle stages for outcomes tracked in `.praxis/state/outcomes.md`.
An Outcome is the list of effects and results from performing a Plan.

## Stages

- Actualized
- Analyzed
- Bypassed

## Stage Flow

```
New -> [ Actualized | Bypassed ]
Actualized -> Analyzed
[ Analyzed | Bypassed ] -> Cleared
```

## Stage Promotion

Promotion through Flow State stages happens as each stage's named `praxis-flow-` skills progress through a flow iteration.

## Stage 1: Actualized

The Outcome has been Actualized and documented in `.praxis/state/outcomes.md`

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-act`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Analyzed`:
- `praxis-flow-analyze`

## Stage 2: Analyzed

The outcome has been analyzed.

### Entry Skills

Source stages and the skills that transition into this stage:

`Actualized`:
- `praxis-flow-analyze`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`

## Stage 3: Bypassed

A Plan for all Trivial complexity Tasks, bypassing planning, prediction, and discernment

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-decompose`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`
