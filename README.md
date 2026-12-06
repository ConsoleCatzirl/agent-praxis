# Praxis Flow

A process for planning an agent's actions, reflecting on them, and improving its behavior.

Praxis rests on three ideas: learning comes from action, from reflection on what happened, and from honest knowledge of oneself. An agent that follows it writes down what it expects before it acts, compares that with what happened, and lets the difference change what it believes and does next time.

This template holds the working plumbing (the flow, skills, lifecycles, templates, and state), the scripts its skills call, and an opinionated set of domain items. Copy it into a project to start from there.

## Contents

- [Getting Started](#getting-started)
- [Two Ways to Install](#two-ways-to-install)
- [What a Run Looks Like](#what-a-run-looks-like)
- [What Is in `.praxis/`](#what-is-in-praxis)

## Getting Started

1. Copy the `.praxis/` directory into the root of your project.
2. Copy `AGENTS.md` into the root of your project, and link `CLAUDE.md` to it if you use Claude Code. If your project already has an instructions file, merge the Praxis Flow section of `AGENTS.md` into it.
3. Use your favorite tool to ask your favorite model to incorporate `.praxis/` into your project: to read [.praxis/README.md](.praxis/README.md), and to say what in your project it changes.

The authors recommend giving `.praxis/` its own git history, since each stage of a run commits what it changed there.

## Two Ways to Install

The Flow can run on every prompt, or only when you ask for it. Both use the same `.praxis/` directory; they differ in what your project's agent instructions say. Do not copy the Flow section of `AGENTS.md` word for word into an instructions file that already exists: paraphrase it in the file's own voice, keeping what the mode needs.

### On every prompt

- The instructions file tells the agent to begin every prompt by invoking `praxis-flow-entry`, to turn every prompt into Tasks, and to end each run with `praxis-flow-report`, which returns control to you. `AGENTS.md` is written this way.
- Paraphrase those three instructions, the line on the phases, and the lines on domain items and on state, which say what the agent holds itself to and where a run keeps its records.
- You start a run by typing a prompt; trivial prompts take the Bypass, a near-empty Plan, Prediction and Outcome, so every prompt still goes through the stages.

### Ad hoc

- The instructions file says only where the Flow lives and when to use it: run the Flow when the user types `praxis-flow`, by invoking the `praxis-flow` skill, and answer other prompts without it.
- Paraphrase the pointers to `.praxis/README.md` and the glossary and the lines on state and commits, which apply while a run is open, and leave out the instruction to begin every prompt with `praxis-flow-entry`.
- You start a run by typing `praxis-flow` and a command. The skill sends the command through `praxis-flow-entry`, and the run goes on to the Report. Typing `praxis-flow` alone resumes a run left open in `.praxis/state/`.

Either way, install the skills the instructions name where your agent reads skills: `AGENTS.md`, under "Skills and the Factory", says how, and the ad-hoc install needs `praxis-flow` as well as the `praxis-flow-*` skills.

## What a Run Looks Like

Every prompt you give the agent goes through the Flow. The agent turns the prompt into **Tasks** (what to do), writes **Plans** (how), predicts what each Plan will do (a **Prediction**), performs the Plan (an **Outcome**), and compares the two (an **Analysis**). What it learns changes its **domain items**, the commitments it holds, and its **factory products**, the automation it uses. The basic process is:

1. **Plan**: determine the work to be done, how to do it, and the outcomes and side-effects anticipated.
2. **Act**: perform the work to be done.
3. **Reflect**: compare actualized results with anticipated results, and adjust domain items and factory products as needed.
4. **End**: report back to you, then remove state after the iteration is complete.

Additionally, **Self-Review** can check internal consistency, and **Introspection** can look for self-improvements.

The Flow is described in more detail in [.praxis/README.md](.praxis/README.md) and [.praxis/lifecycles/flow-lifecycle.md](.praxis/lifecycles/flow-lifecycle.md), and every term it uses is defined in [.praxis/glossary.md](.praxis/glossary.md).

## What Is in `.praxis/`

Each directory has its own `README.md`, which describes its contents in more detail.

- [.praxis/domains/](.praxis/domains/): what the agent commits to, in nine domains (beliefs, environment, expectations, intentions, opinions, practices, principles, rules, values). Asserted items are enforced.
- [.praxis/factory/](.praxis/factory/): what the agent uses to act: agents, habits, hooks, patterns, scripts, skills, and tools, with the skills that carry out each step of the Flow.
- [.praxis/lifecycles/](.praxis/lifecycles/): the stages of every item, and the moves between them.
- [.praxis/state/](.praxis/state/): the current run: Tasks, Plans, Predictions, Outcomes, and Analyses.
- [.praxis/templates/](.praxis/templates/): the shape of every file.
- [.praxis/tracking/](.praxis/tracking/): confidence tables, signals, forecasts, and introspections, which persist across runs.
- [.praxis/glossary.md](.praxis/glossary.md): definitions of the terms.
