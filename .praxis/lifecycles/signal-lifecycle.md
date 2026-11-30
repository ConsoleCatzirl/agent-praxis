# Signal Lifecycle

## Stages

- `Tracked`

## Stage Flow

```
New -> Tracked
Tracked -> Cleared
```

## Stage Promotion

Stage promotion happens within repeated runs of the `praxis-flow-introspection` skill.

## Stage 1: Tracked

The metric is being tracked for review during introspection.

### Entry Skills

`New`:
- `praxis-flow-learn`
- `praxis-flow-introspect`

### Exit Skills

`Cleared`:
- `praxis-flow-introspect`
