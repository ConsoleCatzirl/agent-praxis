# Agent Praxis Flow

Learning from our actions.

A self-improving agent framework built on the axioms that learning comes from action, reflection, and honest self-knowledge.

The flow is not strictly linear, some conditions may cause flow to return to earlier phases before proceeding.

One framing is as a state machine; another is a flow chart.

## Praxis Flow Phases

There are multiple Phases, each with its own skill flow:

1. `Plan`
2. `Act`
3. `Reflect`
4. `Clear`

The Phases are not strictly linear.
The lifecycle of a Praxis Flow iteration follows `.praxis/lifecycles/flow-lifecycle`.
Use `praxis-flow-entry` for entry or re-entry.

### Plan

Determine the Tasks, Plans to address them, and Predictions of Plan Outcomes.

### Act

Perform the procedures of Approved Plans.

### Reflect

Analyze the Predictions and Outcomes for each Plan, suggest changes to Domain Items and Factory Products, and summarize what happened and any learnings.

### Clear

Remove state related to Plans and Tasks that have been completed, analyzed, and recorded.

## Special Flow-Related Tasks

Some skills related to the operation of the Praxis Flow are meant to be run as standalone Tasks.

### Self-Review

Run the skill `praxis-flow-self-review` as a Task to perform a self-review of the Praxis Flow for correctness, consistency, and validity.

### Introspection

Run the skill `praxis-flow-introspect` as a Task to run a deep analysis of conversation and git history since the last introspection, looking for changes to domain items and factory products to propose.

