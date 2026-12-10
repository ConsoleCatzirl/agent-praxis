# Factory Lifecycle

Medium confidence belongs to both Unstable and Stable, with hysteresis: the stage changes only when confidence crosses out of Medium. A move from Medium to High makes an Unstable product Stable; a move from Medium to Low makes a Stable product Unstable. A move from Low to Medium keeps a product Unstable, and a move from High to Medium keeps it Stable. A major (breaking) revision of a product lowers its confidence (a Stable product at High goes to Medium) and leaves its stage alone; a minor (feature) or patch (fix) revision changes neither.

## Stages

- Unstable
- Stable
- Retired

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> Unstable
Unstable -> [ Stable | Retired | Cleared ]
Stable -> [ Unstable | Retired ]
Retired -> [ Unstable | Cleared ]
```

## Stage Promotion

Stage promotion happens through the skill `praxis-promote-${item-or-product}` for that domain item or factory product.

## Stage 1: Unstable

### Confidence Levels

Allowed confidence levels for this Stage:

- Low
- Medium

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ New | Stable | Retired ] -> Low
[ New | Retired ] -> Medium
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Low | Medium ] -> [ Unstable | Retired ]
High -> Stable
None -> [ Retired | Cleared ]
```

## Stage 2: Stable

### Confidence Levels

Allowed confidence levels for this Stage:

- Medium
- High
- Complete

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
Stable -> Medium
[ Unstable | Stable ] -> High
Stable -> Complete
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Medium | High | Complete ] -> [ Stable | Retired ]
Low -> Unstable
```

## Stage 3: Retired

No longer in active use, but useful as a reference.

A fall of confidence from Low to None is a retirement: the product moves from Unstable to Retired at None in the same move, and an installed product is uninstalled with it.

### Confidence Levels

Allowed confidence levels for this Stage:
 
- Any

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
Unstable -> [ None | Low | Medium ]
Stable -> [ Medium | High | Complete ]
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ None | Low | Medium ] -> Unstable
Any -> Cleared
```
