# Forecast Lifecycle

A forecast is an expectation about a Signal: what its per-run values will show over the runs that follow. Its item in `.praxis/tracking/forecasts/` holds the expectation, the finding behind it, and a table of its scores, one row per time it was scored against the Signals. Introspection writes and scores forecasts, and so is held to the outcomes that follow it. The Signals themselves are updated in `praxis-flow-learn`, every run.

## Signals

- Every forecast relates to at least one Signal. A forecast with no Signal is not valid, because nothing records the values it is scored against.
- A Signal may have no forecast.
- When a Signal is cleared, each forecast that relates only to it is cleared with it, or is given another Signal first.

## Stages

- `Identified`
- `Tracked`

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> Identified
Identified -> Tracked
Identified -> Cleared
Tracked -> Tracked
Tracked -> Cleared
```

## Stage Promotion

Stage promotion happens within repeated runs of the `praxis-flow-introspect` skill, which scores the forecasts against the values its Signals have gained since.

## Stage 1: Identified

The forecast is written and has no score yet: its Scores table has no row. Its expectation may be corrected in place.

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-create-forecast`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Tracked`:
- `praxis-refine-forecast`

`Cleared`:
- `praxis-refine-forecast`

## Stage 2: Tracked

At least one score exists: the Scores table has a row. A score is Hit, Miss, Too early (fewer runs than its window), or Unscorable (the metric is not in the Signals' values). A forecast with a score is never changed; a forecast that should change is adjusted by a new forecast that names it, and the earlier one stays as the record of how well it saw ahead.

### Entry Skills

Source stages and the skills that transition into this stage:

`Identified`:
- `praxis-refine-forecast`

`Tracked`:
- `praxis-refine-forecast`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Tracked`:
- `praxis-refine-forecast`

`Cleared`:
- `praxis-refine-forecast`
