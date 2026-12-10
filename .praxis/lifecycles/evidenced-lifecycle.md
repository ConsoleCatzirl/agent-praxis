# Evidence-Based Lifecycle

This document defines the lifecycle stages for evidence-based items held in [.praxis/domains/](../domains/).
Every item progresses through stages based on the evidence supporting and/or contradicting it.

## Stages

- Hypothesized
- Evidenced
- Established
- Challenged
- Debunked

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> Hypothesized
Hypothesized -> [ Evidenced | Debunked ]
Evidenced -> [ Established | Challenged ]
Established -> Challenged
Challenged -> [ Evidenced | Established | Debunked ]
Debunked -> Cleared
```

## Stage Promotion

Stage promotion happens through the skill `praxis-promote-${item-or-product}` for that domain item or factory product.

## Stage 1: Hypothesized

An item is formed from observation or inference. It has not yet been confirmed by additional evidence. The item may need a major revision.

### Confidence Levels

Allowed confidence levels for this Stage:

- Low
- Medium

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
New -> Low
[ New | Hypothesized ] -> Medium
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Low | Medium ] -> Hypothesized
Medium -> Evidenced
None -> Debunked
```

## Stage 2: Evidenced

The item is supported by multiple independent observations. It is plausible but not yet consistently confirmed. The item may need refinement, or may be under review after refinement.

### Confidence Levels

Allowed confidence levels for this Stage:

- Medium
- High

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ Hypothesized | Challenged ] -> Medium
[ Evidenced | Challenged ] -> High
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Medium | High ] -> Evidenced
[ Medium | High ] -> Established
[ Low | Medium ] -> Challenged
```

## Stage 3: Established

The item has been confirmed repeatedly with no significant contradictions. It is treated as reliable for anticipation and decision-making.
The stage is always adhered to, and every violation is always reported: a violation is acting or predicting against what the item states, named in the Prediction Assessment when a Plan would cause it and in the Analysis when an outcome did.
It is not a violation when the evidence is contradictory: contradictory evidence lowers confidence as normal (the Challenged stage).
A violation of an item at Complete confidence is a blocker: Discern sends the Plan back for revision once, and a second violation of the same item rejects the Plan and leaves its Tasks unfulfilled, which the Analysis shows and Learn, Report and Record process as usual.

### Confidence Levels

Allowed confidence levels for this Stage:

- Medium
- High
- Complete

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ Evidenced | Established | Challenged ] -> Medium
[ Evidenced | Established ] -> High
Established -> Complete
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Medium | High | Complete ] -> Established
[ Medium | High ] -> Challenged
```

## Stage 4: Challenged

Contradicting evidence has appeared. The item is under review — it may be revised, or the contradiction may be explained away.

### Confidence Levels

Allowed confidence levels for this Stage:

- Low
- Medium

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ Evidenced | Challenged ] -> Low
[ Evidenced | Established | Challenged ] -> Medium
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Medium | High ] -> Evidenced
Medium -> Established
None -> Debunked
```

## Stage 5: Debunked

The item has been discarded as no longer supported (abandoned) based on new evidence or user request.

### Confidence Levels

Allowed confidence levels for this Stage:

- None

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ Hypothesized | Challenged ] -> None
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
None -> Cleared
```
