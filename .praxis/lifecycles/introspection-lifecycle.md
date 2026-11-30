# Introspection Lifecycle

An introspection's item in `.praxis/tracking/introspections/` holds its scope marker, the runs it read, its blind spots, and its forecasts. It is written by the introspection itself and scored by the introspections after it, so introspection is held to the outcomes that follow it.

## Stages

- `Recorded`

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> Recorded
Recorded -> Cleared
```

## Stage Promotion

Stage promotion happens within repeated runs of the `praxis-flow-introspection` skill.

## Stage 1: Recorded

The item is written and some forecast is not yet final. A later introspection may write partial scores (Too early) and the item stays Recorded.

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-create-introspection`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Scored`:
- `praxis-review-introspection`

## Stage 2: Scored

Every forecast has a final score. The item stays as the record of how well that introspection saw ahead.

### Entry Skills

Source stages and the skills that transition into this stage:

`[ Recorded | Scored ]`:
- `praxis-review-introspection`

### Exit Skills

Target stages and the skills that transition out of this stage:

`[ Scored | Cleared ]`:
- `praxis-review-introspection`
