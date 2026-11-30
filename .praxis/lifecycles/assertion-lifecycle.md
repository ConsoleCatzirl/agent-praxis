# Assertion-Based Lifecycle

This document defines the assertion-based lifecycle stages.

## Stages

- `Proposed`
- `Asserted`
- `Questioned`
- `Abandoned`

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> [ Proposed | Asserted ]
Proposed -> [ Asserted | Abandoned ]
Asserted -> [ Questioned | Abandoned ]
Questioned -> [ Asserted | Proposed | Abandoned ]
Abandoned -> Cleared
```

## Stage Promotion

Stage promotion happens through the skill `praxis-promote-${item-or-product}` for that domain item or factory product.

## Stage 1: `Proposed`

An item has been identified, but it's importance or validity is in question.
The item is informative, but not required.

### Confidence Levels

Allowed confidence levels for this Stage:

- `Low`
- `Medium`

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ New | Questioned ] -> Low
[ New | Proposed | Questioned ] -> Medium
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Low | Medium ] -> Proposed
High -> Asserted
None -> Abandoned
```

## Stage 2: `Asserted`

The item is asserted and enforced.
Violations trigger immediate notification and remediation.
Exceptions required documented rationale.

### Confidence

Allowed confidence levels for this Stage:

- `High`
- `Complete`

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ New | Asserted | Proposed | Questioned ] -> High
Asserted -> Complete
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ High | Complete ] -> Asserted
Medium -> Questioned
None -> Abandoned
```

## Stage 3: `Questioned`

The item is under review for correctness, importance, and fitness.
The item is informative, but not enforced.

### Confidence Levels

Allowed confidence levels for this Stage:

- `Low`
- `Medium`

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ Asserted | Questioned ] -> Low
[ Asserted | Questioned ] -> Medium
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
High -> Asserted
[ Low | Medium ] -> Proposed
None -> Abandoned
```

## Stage 4: `Abandoned`

The item is deemed incorrect, unimportant, or unfit, with stated rationale.
The item or it's rationale remains useful for arbitrary synthesis.

### Confidence Levels

Allowed confidence levels for this Stage:

- `None`

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ Proposed | Asserted | Questioned ] -> None
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
None -> Cleared
```

