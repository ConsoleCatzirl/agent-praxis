# Introspection Lifecycle

An introspection's item in [.praxis/tracking/introspections/](../tracking/introspections/) holds its scope, its blind spots, its findings, its suggestions and its notes. The forecasts it makes are items of their own ([.praxis/lifecycles/forecast-lifecycle.md](forecast-lifecycle.md)), scored by the introspections after it, so introspection is held to the outcomes that follow it.

## Stages

- Recorded

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> Recorded
Recorded -> Cleared
```

## Stage Promotion

Stage promotion happens within repeated runs of the `praxis-flow-introspect` skill.

## Stage 1: Recorded

The item is written. It stays as the record of what that introspection read and found: the end of its Scope is the marker the next introspection starts from.

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-create-introspection`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-refine-introspection` (on the owner's word; git keeps the item)
