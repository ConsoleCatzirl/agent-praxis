# Factory Lifecycle

## Stages

- `Unstable`
- `Stable`
- `Retired`

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> Unstable
Unstable -> [ Stable | Retired | Cleared ]
Stable -> [ Unstable | Retired ]
Retired -> [ Unstable | Cleared ]
```

## Stage 1: `Unstable`

### Confidence Levels

Allowed confidence levels for this Stage:

- `Low`
- `Medium`

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ New | Retired ] -> Low
[ New | Stable | Retired ] -> Medium
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Low | Medium ] -> [ Unstable | Retired ]
High -> Stable
None -> [ Retired | Cleared ]
```

## Stage 2: `Stable`

### Confidence Levels

Allowed confidence levels for this Stage:

- `High`
- `Complete`

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ Unstable | Stable ] -> High
Stable -> Complete
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
Medium -> Unstable
High -> [ Stable | Retired ]
Complete -> [ Stable | Retired ]
```

## Stage 3: Retired

No longer in active use, but useful as a reference.

### Confidence Levels

Allowed confidence levels for this Stage:
 
- `Any`

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
Unstable -> [ None | Low | Medium ]
Stable -> [ High | Complete ]
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ None | Low | Medium ] -> Unstable
[ High | Complete ] -> Stable
```
