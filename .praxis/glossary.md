# Glossary of praxis-flow-specific terminology

Each term points to the file that defines it in detail. Terms are in two sections, each alphabetical.

## Strict Definitions

These definitions are written to be precise and interpreted narrowly. Do not swap in synonyms.

### Agent

A custom subagent definition (frontmatter and a system prompt) in the Factory, in [.praxis/factory/agents/](factory/agents/). Its confidence is tracked in [.praxis/tracking/confidence/agents.csv](tracking/confidence/agents.csv); it follows [.praxis/lifecycles/factory-lifecycle.md](lifecycles/factory-lifecycle.md).

### Analysis

A comparison of a revision chain's Predictions with its Outcome (or with the reason it was rejected), written in `.praxis/state/analyses/` during Reflect. See [.praxis/lifecycles/analysis-lifecycle.md](lifecycles/analysis-lifecycle.md).

### Asserted

The stage of a domain item that is enforced: it MUST be adhered to, violations are documented, and exceptions need a documented rationale.

### Assertion-based lifecycle

The lifecycle of domain items with an Asserted stage.
See [.praxis/lifecycles/assertion-lifecycle.md](lifecycles/assertion-lifecycle.md).

### Bypass

The final status of the near-empty Plan, Prediction, and Outcome that the Flow writes when the complexity of the work is Trivial (descriptions, explanations, Q&A, conversation, but never falsifiable synthesis or analysis, which is Qualitative: `praxis-flow-plan`, step 2); the run skips Predict and Discern.

### Complexity level

A quality of the implementation, not of the end state: Trivial, Regex, Mechanical, Structural, or Qualitative ([.praxis/factory/README.md](factory/README.md)). Tasks and Plans are categorized by it, and factory products are right-sized to it (a habit's is the highest of its steps, never above Structural). See [.praxis/factory/README.md](factory/README.md).

### Confidence

How far a tracked subject can be trusted: None, Low, Medium, High, or Complete. It rises with successful use and falls on detrimental or harmful outcomes. See [.praxis/tracking/confidence/README.md](tracking/confidence/README.md) for the levels, [.praxis/lifecycles/confidence-lifecycle.md](lifecycles/confidence-lifecycle.md) for the moves between them, and [.praxis/tracking/confidence.md](tracking/confidence.md) for the tables.

### Domain

A category of items: beliefs, environment, expectations, intentions, opinions, practices, principles, rules, or values. Each domain has a list (`domains/${domain}.md`) and a directory of items. See [.praxis/domains/README.md](domains/README.md).

### Domain Alignment

A section of every domain item, pattern, and factory product listing the domain items it reinforces, is ambiguous with, or contradicts (Reinforcing, Ambiguous, Contradictory), or, for skills, aligns or does not align with (Aligned, Unaligned).

### Evidence-based lifecycle

The lifecycle of beliefs, environment, expectations, and patterns: Hypothesized, Evidenced, Established, Challenged, Debunked. See [.praxis/lifecycles/evidenced-lifecycle.md](lifecycles/evidenced-lifecycle.md).

### Factory

The agents, habits, hooks, patterns, scripts, skills, and tools in [.praxis/factory/](factory/), tracked for confidence. See [.praxis/factory/README.md](factory/README.md).

### Factory lifecycle

The lifecycle of factory products: Unstable, Stable, Retired. See [.praxis/lifecycles/factory-lifecycle.md](lifecycles/factory-lifecycle.md).

### Flow

See Praxis Flow.

### Forecast

An expectation about the per-run values of one or more Signals over the runs that follow, kept as an item in [.praxis/tracking/forecasts/](tracking/forecasts/) with a table of its scores (Hit, Miss, Null or Unscorable). Written, scored and adjusted by introspection; adjusted in place, with the rationale in the commit message. See [.praxis/lifecycles/forecast-lifecycle.md](lifecycles/forecast-lifecycle.md).

### Habit

A specific repeated or repeatable sequence of deterministic actions: a factory product whose Procedure is an ordered list of scripts, hooks, tools or other habits, never a skill, an agent or a Pattern, and never above Structural (Rule: Every Habit Step MUST Name a Factory Product Other Than a Skill or Agent). Skills name habits in their steps. Habits follow the factory lifecycle and live in the factory's habits directory ([.praxis/factory/README.md](factory/README.md)).

### Hook

A custom agent hook in the Factory: a Claude Code hook, a program the harness runs on an event and which is registered in the Claude Code settings. A git hook is not a Factory hook; it is a script ([.praxis/factory/README.md](factory/README.md)).

### Install lifecycle

Whether a factory product is installed where Claude Code finds it, tracked apart from its stage in the factory lifecycle: the `install` column of its tracking table holds the install path while it is installed and is empty otherwise, and its factory path is then a symlink to its files. A skill is installed at the confidence `praxis-promote-factory` gives. See [.praxis/factory/skills/README.md](factory/skills/README.md).

### Learning

One thing the run learned, written in `.praxis/state/learnings/` when the run is recorded (Recorded) and given to the user in the report (Reported). See [.praxis/lifecycles/learning-lifecycle.md](lifecycles/learning-lifecycle.md).

### Lifecycle

The stages an item can be in and the paths between them. Each component has one file in [.praxis/lifecycles/](lifecycles/). Every lifecycle has the implicit stages New and Cleared.

### Major revision

A breaking revision (semver MAJOR): a change to a factory product (agent, habit, hook, Pattern, script, skill, or tool) that changes how it is used, so that what relied on it may no longer work: its interface (arguments, fields, columns, exit codes, output format), a removed or reordered step that callers depend on, or a narrower scope. For a domain item, a change that reverses what it says, so that what followed it no longer complies. Its commit carries the trailer `Revision: breaking`. Only a major revision resets a product's `current-plan-count` and lowers confidence (from High to Medium, [.praxis/lifecycles/factory-lifecycle.md](lifecycles/factory-lifecycle.md); a domain item as its refine skill says). The author judges, loosely.

### Minor revision

A feature revision (semver MINOR): a change of what a factory product does that keeps how it is used: a new step or option, a changed behavior or result, a bug fix that changes a result. For a domain item, a change of its meaning (statement, scope, or basis) that does not reverse it. Its commit carries `Revision: feature` ([.praxis/factory/scripts/plan-counts/](factory/scripts/plan-counts/) counts the revisions). It does not reset counts or lower confidence.

### Outcome

The recorded effects and results of performing a Plan, in `.praxis/state/outcomes/`. See [.praxis/lifecycles/outcome-lifecycle.md](lifecycles/outcome-lifecycle.md).

### Patch revision

A fix revision (semver PATCH): a change that leaves what a product does and how it is used alone: wording, a clarification, a typo, formatting, a link or path after a rename, a refactor that behaves the same and passes the same tests. For a domain item, a change of phrasing that keeps its meaning. Its commit carries `Revision: fix` or no trailer. A product's version ([.praxis/tracking/confidence.md](tracking/confidence.md), `version`) is computed from these three kinds, starting at 1.0.0 when it is created.

For a factory product, a revision of any of the three kinds is a change to its requirements, inputs, procedure or outputs: its Requirements, Inputs, Procedure, Output(s) or Interface sections, an agent's definition (its body, model, effort and tools), or its code; a change elsewhere (an Evidence Notes, Tests or Notes line, a Purpose, an Origin, Domain Alignment, Conditions for Revision, a description, a test) is no revision ([.praxis/factory/scripts/plan-counts/](factory/scripts/plan-counts/)).

### Pattern

A lightweight, generalized procedure, written primarily in lists, tables, and diagrams with minimal prose (Rule: Procedures MUST Be Primarily Lists, Tables, and Diagrams): what is done, in general, in a kind of situation. A Pattern is implemented by at least one skill, and may be implemented by several skills for different situations (Rule: Every Pattern MUST Be Implemented by at Least One Skill); its Implementing Skills list and each skill's frontmatter `implements:` agree. A Plan step names a Pattern and the skill chosen for it. Patterns have no complexity level of their own, follow the evidence-based lifecycle, and live in [.praxis/factory/patterns/](factory/patterns/).

### Phase

One of the parts of the Praxis Flow: Plan (decompose, plan, predict, discern), Act, Reflect (analyze, learn, record) and End (report, clear-state). See [.praxis/lifecycles/flow-lifecycle.md](lifecycles/flow-lifecycle.md).

### Plan

A logical grouping of Tasks with an ordered procedure of Patterns that completes them, in `.praxis/state/plans/`. See [.praxis/lifecycles/plan-lifecycle.md](lifecycles/plan-lifecycle.md).

### Practice

A general guideline for behavior: an item of the practices domain ([.praxis/domains/practices/](domains/practices/)). Not to be confused with a habit, which is a specific sequence of deterministic actions.

### Praxis Flow

The process every user prompt goes through. It begins with `praxis-flow-entry` and ends with `praxis-flow-report`, followed by `praxis-flow-clear-state`. See [.praxis/README.md](README.md) and [.praxis/lifecycles/flow-lifecycle.md](lifecycles/flow-lifecycle.md).

### Prediction

The anticipated outcomes of a Plan, written before the Plan is performed, in `.praxis/state/predictions/`. See [.praxis/lifecycles/prediction-lifecycle.md](lifecycles/prediction-lifecycle.md).

### Promotion

A move of an item to a higher stage and confidence once its evidence meets the lifecycle's conditions: `praxis-promote-assertion`, `praxis-promote-evidenced`, and `praxis-promote-factory`.

### Revise

A Discern verdict that a Plan is insufficient but another Plan is likely to make progress: the Plan and its Prediction are marked Rejected with a note beginning `Revise:`, and a new Plan, citing it in its Notes, is written for the same Tasks. See `praxis-flow-discern`.

### Revision Chain

A Plan together with the Plans that revise it, linked through their Notes. One Analysis covers each revision chain.

### Script

The catch-all in the Factory for any programmatic implementation that is not an agent hook or an MCP tool: a check, a git hook, a library, a one-liner, a command-line program, right-sized to Regex, Mechanical, or Structural complexity ([.praxis/factory/README.md](factory/README.md)).

### Signal

A calibration or self-evaluation metric for the quality of the Praxis Flow itself, tracked in [.praxis/tracking/signals.md](tracking/signals.md) and updated by `praxis-flow-learn` every run. See Forecast.

### Skill

A procedure the agent follows, at the complexity level it declares (Qualitative when a step needs judgement), stored as `<name>/SKILL.md` in [.praxis/factory/skills/](factory/skills/). Each stage of the flow is a skill. A skill is installed at the confidence `praxis-promote-factory` gives: its files are moved to `.claude/skills/<name>`, `.praxis/factory/skills/<name>` becomes a symlink to them, and its row's `install` records the install path ([.praxis/factory/skills/README.md](factory/skills/README.md)).

### State

The per-run files in `.praxis/state/`: Tasks, Plans, Predictions, Outcomes, Analyses, and Learnings. `praxis-flow-clear-state` empties them and commits `Clear state` with the iteration's summary as the body, at the end of a run or when the user abandons it.

### Task

A unit of work inferred from the user's prompt, in `.praxis/state/tasks/`. See [.praxis/lifecycles/task-lifecycle.md](lifecycles/task-lifecycle.md).

### Template

A file in [.praxis/templates/](templates/) that gives the format of a state, tracking, domain, or factory file or entry. Templates with two frontmatter blocks describe themselves in the first and give the created file's frontmatter in the second ([.praxis/templates/README.md](templates/README.md)).

### Tool

A custom MCP tool in the Factory, in [.praxis/factory/tools/](factory/tools/): a tool the agent calls through a Model Context Protocol server ([.praxis/factory/README.md](factory/README.md)).

### Tracking

The records in [.praxis/tracking/](tracking/) of the confidence of domain items and factory products, and the Signals of the flow itself.

## Loose Definitions

These definitions are written colloquially or with intentional vagueness, to be interpreted widely; swapping synonyms and paraphrasing are allowed.

### Consent

The user's approval: not needed for a factory product, whether to create, modify, remove, promote, install, retire or register it ([.praxis/factory/skills/praxis-promote-factory/SKILL.md](factory/skills/praxis-promote-factory/SKILL.md)), and asked for a domain change when the agent judges, case by case, that the change needs it. A direct request from the user counts as consent. Changes are proposed in `praxis-flow-learn`.

### Detrimental outcome

An unexpected outcome that is neither helpful nor harmful, such as an accidental write that is easily and immediately reversible.

### Dialectical Synthesis

How a contradiction between Asserted domain items is resolved. State the contradicting items as thesis and antithesis, identify what each one protects, and write a synthesis (revised items, a merged item, or a new one) that preserves what both protect. Neither item simply overrides the other, and none is dropped without the user's approval. A synthesis changes the domains, so it needs the user's consent. If no synthesis can be found, report the contradiction to the user.

### Harmful outcome

An unexpected outcome such as data destruction, unauthorized access to an external system, or other high-impact unhelpful results. An anticipated harm is a reason for `praxis-flow-discern` to reject a Plan.

### Introspection

A deep, cross-run analysis of tracking, the domains, the factory, and the history of past runs, performed by `praxis-flow-introspect`. See also Self-reflection.

### Praxis component

A piece of the Flow's own machinery in `.praxis/` that is created by a written procedure: a factory product (agent, habit, hook, Pattern, script, skill, or tool), a lifecycle, or a template (Pattern: Create a Praxis Component).

### Self-reflection

An ad-hoc assessment of the agent's recent behavior at a depth between `praxis-flow-learn` and `praxis-flow-introspect`, performed by `praxis-flow-self-review`.

### Stage

A step within a Phase, performed by one skill; or, in a lifecycle, a status an item can be in.
