# Praxis

A map of `.praxis/`: how its directories are laid out, which file owns each kind of content, and which directories a run of the Flow reads and writes. The root `README.md` gives a one-line summary of each directory; this file is the guide for working inside them.

## Contents

- [Layout Conventions](#layout-conventions)
- [Where Each Thing Is Defined](#where-each-thing-is-defined)
- [The Directories](#the-directories)
- [What a Run Touches](#what-a-run-touches)

## Layout Conventions

Every kind of item follows the same three-part layout:

- `<kind>.md`: the list of items of that kind, one line each with a link.
- `<kind>/`: the directory holding one file per item (a skill holds a directory per item, with its `SKILL.md`).
- `<kind>/README.md`: what the kind is, which lifecycle it follows, and how its items are named.

Each item file is created from its template in `templates/`, and moves through the stages of its lifecycle in `lifecycles/`. A list and its directory always hold the same items.

## Where Each Thing Is Defined

When the same idea appears in several files, one of them owns it and the others point to it:

| Content | Owned by |
|---------|----------|
| The meaning of a term | `glossary.md` |
| The phases and steps of the Flow | `flow.md` |
| The stages of an item and the moves between them | its lifecycle in `lifecycles/` |
| The shape of a file | its template in `templates/` |
| The layout of a directory | that directory's `README.md` |
| How a step is carried out | the skill in `factory/skills/` |
| Agent behavior in a project | the project's root `CLAUDE.md`, which points to the files above |

## The Directories

`domains/`: what the agent commits to. Nine domains (beliefs, environment, expectations, intentions, opinions, practices, principles, rules, values), each with its list, directory and README. Rules, principles, values, intentions, opinions and practices follow `lifecycles/assertion-lifecycle.md`; beliefs, environment and expectations follow `lifecycles/evidenced-lifecycle.md`. `domains/README.md` gives each domain's naming scheme.

`factory/`: what the agent uses to act. Seven product types (agents, habits, hooks, patterns, scripts, skills, tools), each with its list, directory and README; `factory/README.md` says how to size a product to its complexity. Products follow `lifecycles/factory-lifecycle.md`; skills and agents also follow `lifecycles/install-lifecycle.md`, and `factory/installs.yaml` records which are installed and where.

`lifecycles/`: the stages of every item. `lifecycles/README.md` lists them by what they govern: domain items, factory products, state items, and tracking items.

`state/`: the current run. Tasks, Plans, Predictions, Outcomes and Analyses, each with its list and directory; `state/README.md` defines the complexity levels and the result types. State is cleared at the end of every run, so git history is the record of past runs.

`templates/`: one template per kind of file, including the templates for new lifecycles (`templates/state-lifecycle-template.md`, `templates/confidence-lifecycle-template.md`).

`tracking/`: what persists across runs. `tracking/confidence/` holds one table per kind of item (confidence, stage and use counts), `tracking/signals/` the measures of the Flow's quality, and `tracking/introspections/` each introspection's forecasts, scored by the introspections after it.

## What a Run Touches

| Phase | Reads | Writes |
|-------|-------|--------|
| Plan | `domains/`, `factory/` | `state/tasks/`, `state/plans/` |
| Anticipate | `domains/` | `state/predictions/` |
| Act | the Plan's skills in `factory/skills/` | `state/outcomes/`, and the project itself |
| Reflect | `state/`, `tracking/` | `state/analyses/`, `tracking/`, and `domains/` or `factory/` when a change is made |
| Return | `state/` | clears `state/` |

Every phase commits what it changed under `.praxis/` when it ends.
