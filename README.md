# Praxis Flow

A process for planning an agent's actions, reflecting on them, and improving its behavior.

Praxis rests on three ideas: learning comes from action, from reflection on what happened, and from honest knowledge of oneself. An agent that follows it writes down what it expects before it acts, compares that with what happened, and lets the difference change what it believes and does next time.

This template holds the working plumbing (the flow, skills, lifecycles, templates, and state) with only the domain items that plumbing needs. Copy it into a project to start from there.

## Contents

- [Key Terms](#key-terms)
- [Nested READMEs](#nested-readmes)
- [Getting Started](#getting-started)
- [How the Flow Runs](#how-the-flow-runs)
- [Directory Structure](#directory-structure)

## Key Terms

- **Task**: something the user asked for.
- **Plan**: an ordered list of steps that completes one or more Tasks.
- **Prediction**: the expected results of a Plan, written before the Plan is performed.
- **Outcome**: what happened when the Plan was performed.
- **Analysis**: the comparison of an Outcome with its Prediction.
- **Domain Item**: an entry in one of the categories under [.praxis/domains/](.praxis/domains/).
- **Factory Product**: automation created in one of the categories under [.praxis/factory/](.praxis/factory/).

`.praxis/state/README.md` describes the state types, [.praxis/domains/README.md](.praxis/domains/README.md) the domain items, and [.praxis/factory/README.md](.praxis/factory/README.md) the factory products. Other terms belong in [`.praxis/glossary.md`](.praxis/glossary.md), which defines the terms the Flow uses.

## Nested READMEs

Subdirectories have their own README.md files describing the contents of the subdirectory in more detail.

## Getting Started

1. Add a copy of `.praxis` to the root of your project.
2. Use your favorite tool to ask your favorite model to incorporate `.praxis` into your project.

The authors recommend giving the directory dedicated git history.

## How the Flow Runs

Every user prompt goes through the Flow, which is described in [`.praxis/README.md`](./.praxis/README.md) and [`.praxis/lifecycles/flow-lifecycle.md`](./.praxis/lifecycles/flow-lifecycle.md). Each step is a skill named `praxis-flow-<step>`; `praxis-flow-entry` reads the current state and says which step comes next. The basic process is:

1. **Plan**: determine the work to be done, how to do it, and the outcomes and side-effects anticipated.
2. **Act**: perform the work to be done.
3. **Reflect**: compare actualized results with anticipated results, and adjust domain items and factory products as needed.
4. **End**: report back to the user, then remove state after iteration completion.

Additionally, **Self-Review** can check internal consistency, and **Introspection** can look for self-improvements.

## Directory Structure

Everything related to the Praxis Flow can be found in `.praxis/`:

```tree
.praxis/
├── domains/
│   ├── beliefs/
│   ├── environment/
│   ├── expectations/
│   ├── intentions/
│   ├── opinions/
│   ├── practices/
│   ├── principles/
│   ├── rules/
│   └── values/
├── factory/
│   ├── agents/
│   ├── habits/
│   ├── hooks/
│   ├── patterns/
│   ├── scripts/
│   ├── skills/
│   └── tools/
├── lifecycles/
├── state/
│   ├── analyses/
│   ├── outcomes/
│   ├── plans/
│   ├── predictions/
│   └── tasks/
├── templates/
├── tracking/
│   ├── confidence/
│   ├── introspections/
│   └── signals/
└── glossary.md
```

- `.praxis/`: Base directory for everything related to Praxis Flow
- [.praxis/glossary.md](.praxis/glossary.md): Definitions for key Praxis Flow terms
- [.praxis/domains/](.praxis/domains/): Each subdirectory is a category of domain items.
- [.praxis/factory/](.praxis/factory/): The Automation Factory: automating repeated tasks
- [.praxis/lifecycles/](.praxis/lifecycles/): State-machine grammars describing allowed transitions for each component
- `.praxis/state/`: State tracking for each run through the Praxis Flow
- [.praxis/templates/](.praxis/templates/): Templates for all aspects of the Praxis Flow
- [.praxis/tracking/](.praxis/tracking/): Tracking the confidence / quality of domain items, factory products, and the flow itself.

**Note**: The names and number of domain categories is highly subjective, and changing them can have significant impact on how an agent responds to the flow. The directory structure of the [.praxis/domains/](.praxis/domains/) subdirectory essentially encodes the framing for epistemic commitments for the project.
