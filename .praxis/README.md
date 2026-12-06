# Agent Praxis Flow

Learning from our actions.

A self-improving agent framework built on the axioms that learning comes from action, reflection, and honest self-knowledge.

The Flow is not strictly linear: some conditions return it to an earlier phase before it proceeds. It can be read as a state machine or as a flow chart.

## Praxis Flow Phases

There are multiple Phases, each with its own skill flow:

1. `Plan`
2. `Act`
3. `Reflect`
4. `End`

The lifecycle of a Praxis Flow iteration follows [.praxis/lifecycles/flow-lifecycle.md](lifecycles/flow-lifecycle.md).
Use `praxis-flow-entry` for entry or re-entry: it reads the state of the run and says which skill comes next. Each skill of the Flow is named `praxis-flow-<step>`.

### Plan

Determine the Tasks, Plans to address them, and Predictions of Plan Outcomes.

- `praxis-flow-decompose` turns the user prompt into Tasks.
- `praxis-flow-plan` groups the Tasks into Plans. Each Plan is an ordered list of steps, each naming a Pattern and the skill that carries it out. When every Task of a prompt is trivial, the Plan, Prediction, and Outcome are Bypassed (near-empty) instead of the stages being skipped.
- `praxis-flow-predict` writes what each Plan is expected to do, in outcomes that can be observed.
- `praxis-flow-discern` reads each Prediction against the domain items and approves the Plan, sends it back to `praxis-flow-plan` for revision, or rejects it. A Plan is not acted on until its Prediction is Approved.

### Act

Perform the procedures of Approved Plans.

`praxis-flow-act` performs each Approved Plan after the Plans it depends on, and writes its Outcome. If a step fails, it stops, records what was done and what remains, and the remainder becomes new Tasks.

### Reflect

Analyze the Predictions and Outcomes for each Plan, suggest changes to Domain Items and Factory Products, and record what was learned.

- `praxis-flow-analyze` compares each Outcome with its Prediction, and gives its Result (the types are in [.praxis/state/analyses/README.md](state/analyses/README.md)).
- `praxis-flow-learn` reviews the Analyses, and changes or proposes changes to domain items, factory products, and tracking.
- `praxis-flow-record` commits what was learned.

### End

Report what happened to the user, then remove state related to Plans and Tasks that have been completed, analyzed, and recorded.

`praxis-flow-report` summarizes the run for the user. Its last step is `praxis-flow-clear-state`, which clears the state once `praxis-flow-verify-state` has confirmed that the run is complete. Git history is the record of past runs.

## Special Flow-Related Tasks

Some skills related to the operation of the Praxis Flow are meant to be run as standalone Tasks.

### Self-Review

Run the skill `praxis-flow-self-review` as a Task to perform a self-review of the Praxis Flow for correctness, consistency, and validity.

### Introspection

Run the skill `praxis-flow-introspect` as a Task to run a deep analysis of conversation and git history since the last introspection, looking for changes to domain items and factory products to propose.

## Working Inside `.praxis/`

A map of `.praxis/`: how its directories are laid out, which file owns each kind of content, and which directories a run of the Flow reads and writes. The root `README.md` gives a short map; this section is the guide for working inside them.

### Layout Conventions

Every kind of item follows the same three-part layout:

- `<kind>.md`: the list of items of that kind, one line each with a link.
- `<kind>/`: the directory holding one file per item (a skill holds a directory per item, with its `SKILL.md`).
- `<kind>/README.md`: what the kind is, which lifecycle it follows, and how its items are named.

Each item file is created from its template in [.praxis/templates/](templates/), and moves through the stages of its lifecycle in [.praxis/lifecycles/](lifecycles/). A list and its directory always hold the same items.

### Where Each Thing Is Defined

When the same idea appears in several files, one of them owns it and the others point to it:

| Content | Owned by |
|---------|----------|
| The meaning of a term | `glossary.md` |
| The phases and steps of the Flow | this file, and [.praxis/lifecycles/flow-lifecycle.md](lifecycles/flow-lifecycle.md) |
| The stages of an item and the moves between them | its lifecycle in [.praxis/lifecycles/](lifecycles/) |
| The shape of a file | its template in [.praxis/templates/](templates/) |
| The layout of a directory | that directory's `README.md` |
| The complexity levels | [.praxis/factory/README.md](factory/README.md) |
| The result types of an Analysis | [.praxis/state/analyses/README.md](state/analyses/README.md) |
| The confidence levels | [.praxis/tracking/confidence/README.md](tracking/confidence/README.md); the moves between them are in [.praxis/lifecycles/confidence-lifecycle.md](lifecycles/confidence-lifecycle.md) |
| How a step is carried out | the skill in [.praxis/factory/skills/](factory/skills/) |
| Agent behavior in a project | the project's root `CLAUDE.md`, which points to the files above |

### The Directories

[.praxis/domains/](domains/): what the agent commits to. Nine domains (beliefs, environment, expectations, intentions, opinions, practices, principles, rules, values), each with its list, directory and README. Rules, principles, values, intentions, opinions and practices follow [.praxis/lifecycles/assertion-lifecycle.md](lifecycles/assertion-lifecycle.md); beliefs, environment and expectations follow [.praxis/lifecycles/evidenced-lifecycle.md](lifecycles/evidenced-lifecycle.md). [.praxis/domains/README.md](domains/README.md) gives each domain's naming scheme.

[.praxis/factory/](factory/): what the agent uses to act. Seven product types (agents, habits, hooks, patterns, scripts, skills, tools), each with its list, directory and README; [.praxis/factory/README.md](factory/README.md) says how to size a product to its complexity, and where a product lives and is installed. Products follow [.praxis/lifecycles/factory-lifecycle.md](lifecycles/factory-lifecycle.md).

[.praxis/lifecycles/](lifecycles/): the stages of every item, and the phases of the Flow itself ([.praxis/lifecycles/flow-lifecycle.md](lifecycles/flow-lifecycle.md)). [.praxis/lifecycles/README.md](lifecycles/README.md) lists them by what they govern: domain items, factory products, state items, and tracking items.

[.praxis/state/](state/): the current run. Tasks, Plans, Predictions, Outcomes, Analyses and Learnings, each with its list and directory; [.praxis/factory/README.md](factory/README.md) defines the complexity levels and [.praxis/state/analyses/README.md](state/analyses/README.md) the result types. State is cleared at the end of every run, so git history is the record of past runs.

[.praxis/templates/](templates/): one template per kind of file, including the templates for new lifecycles ([.praxis/templates/state-lifecycle-template.md](templates/state-lifecycle-template.md) for state items, [.praxis/templates/domain-lifecycle-template.md](templates/domain-lifecycle-template.md) for domain items and factory products, [.praxis/templates/confidence-lifecycle-template.md](templates/confidence-lifecycle-template.md) for the confidence lifecycle).

[.praxis/tracking/](tracking/): what persists across runs. [.praxis/tracking/confidence/](tracking/confidence/) holds one table per kind of item (confidence, stage and use counts), [.praxis/tracking/signals/](tracking/signals/) the measures of the Flow's quality, [.praxis/tracking/forecasts/](tracking/forecasts/) the expectations about those signals with their scores, and [.praxis/tracking/introspections/](tracking/introspections/) the record of each introspection.

### What a Run Touches

| Phase | Reads | Writes |
|-------|-------|--------|
| Plan | [.praxis/domains/](domains/), [.praxis/factory/](factory/) | [.praxis/state/tasks/](state/tasks/), [.praxis/state/plans/](state/plans/), [.praxis/state/predictions/](state/predictions/) |
| Act | the Plan's skills in [.praxis/factory/skills/](factory/skills/) | [.praxis/state/outcomes/](state/outcomes/), and the project itself |
| Reflect | [.praxis/state/](state/), [.praxis/tracking/](tracking/) | [.praxis/state/analyses/](state/analyses/), [.praxis/tracking/](tracking/), and [.praxis/domains/](domains/) or [.praxis/factory/](factory/) when a change is made |
| End | [.praxis/state/](state/) | clears `state/` |

Every phase commits what it changed under `.praxis/` when it ends.
