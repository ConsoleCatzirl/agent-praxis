# Praxis State

State related to the current iteration of the Praxis Flow itself.

## List of State Types

A list of state types in the order they are created:

- **Tasks**: What to do, decomposed from the user prompt.
- **Plans**: How to complete Tasks.
- **Predictions**: Expected outcomes for each Plan.
- **Outcomes**: Recorded outcomes after performing each Plan.
- **Analyses**: Comparisons of Predictions and Outcomes.
- **Learnings**: What the run learned, written by `praxis-flow-record` (Recorded) and given to the user by `praxis-flow-report` (Reported).

A Plan takes steps towards fulfilling one or more Tasks.
A Plan gets a Prediction.
An Approved (or Bypassed) Plan gets an Outcome.
A Plan with an Outcome gets an Analysis.
Plans can depend on other Plans.

## Complexity Levels and Result Types

The Complexity levels that Tasks, Plans, and factory products are categorized into are defined in [.praxis/factory/README.md](../factory/README.md). The types of Result that an Analysis gives are defined in [.praxis/state/analyses/README.md](analyses/README.md).

## List of State Items

For each state type, a list of state items can be found at `.praxis/state/${type}.md`,
with links to more information for each at `.praxis/state/${type}/${task-or-plan-name}.md`,
which are created from `.praxis/templates/${type}-template.md`.

## State Item Lifecycles

Each state type has its own lifecycle defined at `.praxis/lifecycles/${type}-lifecycle.md`.
