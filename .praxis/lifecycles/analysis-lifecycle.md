# Analysis Lifecycle

Analyses are created, processed, and then cleared.

## Stages

- Created
- Processed
- Bypassed

## Stage Flow

State-machine grammar for transitions through this lifecycle's stages:

```
New -> [ Created | Bypassed ]
[ Created | Bypassed ] -> Processed
Processed -> Cleared
```

## Stage Promotion

Promotion through Flow State stages happens as each stage's named `praxis-flow-` skills progress through a flow iteration.

## Stage 1: Created

An analysis has been recorded.

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-analyze`

### Exit Skills 

Target stages and the skills that transition out of this stage:

`Processed`:
- `praxis-flow-learn`

## Stage 2: Processed

Analysis updates have been applied.

### Entry Skills

Source stages and the skills that transition into this stage:

`Created`:
- `praxis-flow-learn`

`Bypassed`:
- `praxis-flow-learn`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-flow-clear-state`

## Stage 3: Bypassed

A Plan for all Trivial complexity Tasks, bypassing planning prediction, and disernment

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-flow-decompose`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Processed`:
- `praxis-flow-learn`
