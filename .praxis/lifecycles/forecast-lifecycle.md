# Forecast Lifecycle

A forecast is an expectation about a Signal: what its per-run values will show over the runs that follow. Its item in [.praxis/tracking/forecasts/](../tracking/forecasts/) holds the expectation, the finding behind it, and a table of its scores, one row for each time it was scored against the Signals' values. Introspection writes, scores and adjusts forecasts, and so is held to the outcomes that follow it. The Signals themselves are updated in `praxis-flow-learn`, every run.

## Signals

- Every forecast relates to at least one Signal, and the Metric of that Signal names the per-run value the forecast cites. A forecast with no Signal is not valid, because nothing records the values it is scored against.
- A Signal may have no forecast.
- When a Signal is cleared, each forecast that relates only to it is cleared with it, or is given another Signal first.

## Scores

A score is a row of the Scores table, and its result is Hit, Miss, Null or Unscorable:

- Hit or Miss: the window holds the number of runs the forecast names, and the expectation held or did not.
- Null: the window holds fewer runs than the forecast names, so the expectation cannot be decided yet; the row says the value so far. The next score replaces a Null row.
- Unscorable: no Signal records the metric, so there are no values to read.

Any row is a score, so a forecast with a Null row is Tracked.

## Adjusting

A forecast that no longer fits is adjusted in place, and the rationale is written in the message of the commit that changes it. Its rows so far are compressed to one aggregate row of the previous scores: the date of the adjustment, Scored by `adjustment`, the window from the first run to the last run of the rows replaced, Value `-`, and Result the counts of the results replaced (for example `Hit 2, Miss 1`). New scores count the runs from the adjustment, and the forecast stays Tracked. An aggregate row is not a final score of the new expectation.

## Stages

- Identified
- Tracked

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

The forecast is written and has no score yet: its Scores table has no row. Its expectation may be corrected in place like any adjustment.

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

At least one score exists: the Scores table has a row.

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
