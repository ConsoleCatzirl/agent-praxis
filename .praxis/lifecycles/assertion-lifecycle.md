# Assertion-Based Lifecycle

This document defines the assertion-based lifecycle stages.

## Stages

- Proposed
- Asserted
- Questioned
- Abandoned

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

## Stage 1: Proposed

An item has been identified, but its importance or validity is in question.
The item is informative, but not required.

### Confidence Levels

Allowed confidence levels for this Stage:

- Low
- Medium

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

## Stage 2: Asserted

The item is asserted and enforced: it is always adhered to, and every violation is always reported.
A violation is named in the Prediction Assessment when a Plan would cause it and in the Analysis when an outcome did; an exception requires a documented rationale.
A violation of an item at Complete confidence is a blocker: Discern sends the Plan back for revision once, and a second violation of the same item rejects the Plan and leaves its Tasks unfulfilled, which the Analysis shows and Learn, Report and Record process as usual.

### Confidence Levels

Allowed confidence levels for this Stage:

- High
- Complete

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

## Stage 3: Questioned

The item is under review for correctness, importance, and fitness.
The item is informative, but not enforced.

### Confidence Levels

Allowed confidence levels for this Stage:

- Low
- Medium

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

## Stage 4: Abandoned

The item is deemed incorrect, unimportant, or unfit, with stated rationale.
The item or its rationale remains useful for arbitrary synthesis.

### Confidence Levels

Allowed confidence levels for this Stage:

- None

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
