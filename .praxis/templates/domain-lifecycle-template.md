---
description: template for the lifecycles of domain items and factory products: `.praxis/lifecycles/{assertion,evidenced,factory}-lifecycle.md`.
---

# [ Assertion | Evidenced ] Lifecycle

## Stages

- [ List of Stages ]

## Stage Flow

[ State-Machine Grammar, fenced as a code block. Each line has a stage or set of stages, followed by `->`, and then another stage or set of stages. Each line only has one `->`. ]

## Stage Promotion

Stage promotion happens through the skill `praxis-promote-${item-or-product}` for that domain item or factory product.

## Stage N: [ Stage ]

[ Brief description of what it means to be in this stage ]

### Confidence Levels

Allowed confidence levels for this Stage:

- [ All allowed Confidence Levels for this Stage ]

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

[ state-machine grammar, fenced as a code block. Each line has a source stage or set of stages, followed by `->`, and then an allowed target confidence level ]

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

[ state-machine grammar, fenced as a code block. Each line has a confidence level or set of levels, followed by `->`, and then a target stage. ]

