# Signal Lifecycle

## Stages

- Tracked

## Stage Flow

```
New -> Tracked
Tracked -> Cleared
```

## Stage Promotion

Stage promotion happens within repeated runs of the `praxis-flow-introspect` skill. A Signal's values are not a stage: `praxis-flow-learn` writes them every run, under the Signal's Values heading.

## Stage 1: Tracked

The metric is being tracked. `praxis-flow-learn` updates its values every run, and introspection reviews its quality through the forecasts about it ([.praxis/lifecycles/forecast-lifecycle.md](forecast-lifecycle.md)): whether its values show what the forecasts need. A Signal may have no forecast; every forecast has at least one Signal.

### Entry Skills

`New`:
- `praxis-flow-learn`
- `praxis-flow-introspect`

### Exit Skills

`Cleared`:
- `praxis-flow-introspect`
