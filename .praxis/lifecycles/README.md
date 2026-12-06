# Praxis Lifecycles

A lifecycle is the state machine of one kind of item: its stages, and the moves between them. Each lifecycle belongs to a family, and the template of the family decides what a stage says about what enters and leaves it.

## Families and Their Templates

- **State**: items that the Flow moves from stage to stage, from [.praxis/templates/state-lifecycle-template.md](../templates/state-lifecycle-template.md). Each stage names the skills that move an item into it and out of it, by source and target stage (Entry Skills and Exit Skills).
- **Domain**: domain items and factory products, from [.praxis/templates/domain-lifecycle-template.md](../templates/domain-lifecycle-template.md). Each stage names the confidence levels it allows, and the grammar of the moves into and out of it for each level (Entry Paths and Exit Paths).
- **Confidence**: the levels of confidence of a subject, from [.praxis/templates/confidence-lifecycle-template.md](../templates/confidence-lifecycle-template.md). Each level names the triggers that move a subject into it and out of it (Entry Levels and Exit Levels).


## Implicit Stages

Two stages implicitly exist for all lifecycles:
* **New**: Start state; initial creation.
* **Cleared**: Removal; end state.

## Flow Lifecycle

The phases of the Flow itself and the skills that move a run from one phase to the next; it has no stages and no template.

* [.praxis/lifecycles/flow-lifecycle.md](flow-lifecycle.md)

## Domain Lifecycles

Cover the items in [.praxis/domains/](../domains/), in the Domain family.

* [.praxis/lifecycles/assertion-lifecycle.md](assertion-lifecycle.md): asserted items
* [.praxis/lifecycles/evidenced-lifecycle.md](evidenced-lifecycle.md): evidenced items

## Factory Lifecycle

Covers the items in [.praxis/factory/](../factory/), in the Factory family.

* [.praxis/lifecycles/factory-lifecycle.md](factory-lifecycle.md)

## State Lifecycles

Cover the items in [.praxis/state/](../state/), in the State family.

* [.praxis/lifecycles/task-lifecycle.md](task-lifecycle.md)
* [.praxis/lifecycles/plan-lifecycle.md](plan-lifecycle.md)
* [.praxis/lifecycles/prediction-lifecycle.md](prediction-lifecycle.md)
* [.praxis/lifecycles/outcome-lifecycle.md](outcome-lifecycle.md)
* [.praxis/lifecycles/analysis-lifecycle.md](analysis-lifecycle.md)
* [.praxis/lifecycles/learning-lifecycle.md](learning-lifecycle.md): a learning of the run, Recorded and then Reported

## Tracking Lifecycles

Cover items in [.praxis/tracking/](../tracking/) that persist across runs, in the State family.

* [.praxis/lifecycles/forecast-lifecycle.md](forecast-lifecycle.md): an expectation about Signals, Identified until its first score and then Tracked
* [.praxis/lifecycles/signal-lifecycle.md](signal-lifecycle.md): a metric, Tracked until it is cleared
* [.praxis/lifecycles/introspection-lifecycle.md](introspection-lifecycle.md): an introspection's record, Recorded until it is cleared

## Confidence Lifecycle

Covers the confidence levels that stage promotion in the domain lifecycles depends on, in the Confidence family.

* [.praxis/lifecycles/confidence-lifecycle.md](confidence-lifecycle.md): the levels None to Complete and the triggers between them
