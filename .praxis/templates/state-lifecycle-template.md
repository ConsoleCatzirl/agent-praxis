---
description: template for files matching `.praxis/lifecycles/${state-type}-lifecycle.md`
---

# [ State ] Lifecycle

## Stages

- [ List of Stages ]

## Stage Flow

[ State-Machine Grammar, fenced as a code block. Each line has a stage or set of stages, followed by `->`, and then another stage or set of stages. Each line only has one `->`. ]

## Stage Promotion

Promotion through Flow State stages happens as each stage's named `praxis-flow-` skills progress through a flow iteration.

## Stage N: [ Stage ]

[ Brief description of what it means to be in this stage ]

### Entry Skills

Source stages and the skills that transition into this stage:

[ Previous Stage ]\:
- [ praxis-flow skills that enter this stage ]

### Exit Skills

Target stages and the skills that transition out of this stage:

[ Target Stage ]\:
- [ praxis-flow skills that exit this stage  ]

