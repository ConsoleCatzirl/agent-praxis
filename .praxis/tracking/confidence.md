# Confidence Tracking

## Confidence Tables

### Evidence-Based Domain Items

[Beliefs](./confidence/beliefs.csv)
Columns: `confidence`, `lifecycle`, `details`, `name`
`confidence`: confidence level for this belief.
`lifecycle`: lifecycle state for this belief.
`details`: file name with details for this belief.
`name`: the name of this belief.

[Expectations](./confidence/expectations.csv)
Columns: `confidence`, `lifecycle`, `details`, `name`
`confidence`: confidence level for this expectation.
`lifecycle`: lifecycle state for this expectation.
`details`: file name with details for this expectation.
`name`: the name of this expectation.

[Patterns](./confidence/patterns.csv)
Columns: `confidence`, `lifecycle`, `complexity`, `details`, `name`, `source`, `install`
`confidence`: confidence level for this pattern.
`lifecycle`: lifecycle state for this pattern.
`complexity`: highest complexity level of any factory product used by this pattern
`details`: file name with details for this pattern.
`name`: the name of this belief.
`source`: where this pattern lives (see Source and Install below)
`install`: where this pattern is installed (see Source and Install below); always empty, since a pattern is not installed

### Factory Products

[Scripts](./confidence/scripts.csv)
Columns: `script`, `complexity`, `confidence`, `lifecycle`, `run-count`, `source`, `install`
`script`: the factory script being tracked
`complexity`: highest complexity level of this script
`confidence`: the confidence level for this script
`lifecycle`: the lifecycle state for this script
`run-count`: run count since last modification
`source`: where this script lives (see Source and Install below)
`install`: where this script is installed (see Source and Install below)

[Skills](./confidence/skills.csv)
Columns: `skill`, `model`, `effort`, `complexity`, `confidence`, `lifecycle`, `run-count`, `source`, `install`
`skill`: the factory skill being tracked
`model`: the model for this confidence level and run count
`effort`: the effort level for this confidence level and run count
`complexity`: highest complexity level of this skill
`confidence`: the confidence level for this skill
`lifecycle`: lifecycle state for this skill.
`run-count`: run count for this skill at this confidence level
`source`: where this skill lives (see Source and Install below)
`install`: where this skill is installed (see Source and Install below)

[Agents](./confidence/agents.csv)
Columns: `agent`, `model`, `effort`, `complexity`, `confidence`, `lifecycle`, `run-count`, `source`, `install`
`agent`: the factory agent being tracked
`model`: the model for this confidence level and run count
`effort`: the effort level for this confidence level and run count
`complexity`: highest complexity level of this agent
`confidence`: the confidence level for this agent
`lifecycle`: lifecycle state for this agent.
`run-count`: run count for this agent at this confidence level
`source`: where this agent lives (see Source and Install below)
`install`: where this agent is installed (see Source and Install below)

[Habits](./confidence/habits.csv)
Columns: `habit`, `confidence`, `lifecycle`, `run-count`, `source`, `install`
`habit`: the factory habit being tracked
`confidence`: the confidence level for this habit
`lifecycle`: lifecycle state for this habit.
`run-count`: run count for this habit at this confidence level
`source`: where this habit lives (see Source and Install below)
`install`: where this habit is installed (see Source and Install below); always empty, since a habit is not installed

[Hooks](./confidence/hooks.csv)
Columns: `hook`, `confidence`, `lifecycle`, `run-count`, `source`, `install`
`hook`: the factory hook being tracked
`confidence`: the confidence level for this hook
`lifecycle`: lifecycle state for this hook.
`run-count`: run count for this hook at this confidence level
`source`: where this hook lives (see Source and Install below)
`install`: where this hook is installed (see Source and Install below)

[Tools](./confidence/tools.csv)
Columns: `tool`, `confidence`, `lifecycle`, `run-count`, `source`, `install`
`tool`: the factory skill being tracked
`confidence`: the confidence level for this tool
`lifecycle`: lifecycle state for this tool.
`run-count`: run count for this tool at this confidence level
`source`: where this tool lives (see Source and Install below)
`install`: where this tool is installed (see Source and Install below)

### Source and Install

Every factory product table has a `source` column and an `install` column, which say where each product lives and where it is installed. `source` is the path of the product inside `.praxis/factory/`: its directory (`.praxis/factory/skills/<name>`, `.praxis/factory/agents/<name>`, `.praxis/factory/scripts/<name>`, `.praxis/factory/hooks/<name>`, `.praxis/factory/habits/<name>` or `.praxis/factory/tools/<name>`) or, for a Pattern, its file (`.praxis/factory/patterns/<name>.md`). It names the product's own path, never a directory that holds many products, and it is the same whether the product is installed or not; a tool the agent tool provides itself has a README under `.praxis/factory/tools/<name>` that describes it. `install` is empty while the product is uninstalled, and otherwise the path of the product at its install location (`.claude/skills/<name>` for a skill, `.claude/agents/<name>.md` for an agent, the settings file that registers a hook or a tool). When a product is installed its files live at the install path, and its `source` path is a symlink to them. When a product is installed and uninstalled is given by `praxis-promote-factory`: High confidence installs a skill (Medium for a `praxis-flow-*` skill), an agent is installed from Low, and a product is uninstalled only at None or when Retired. A Pattern, a habit and a script are not installed, so their `install` stays empty.

### Praxis Stage Delegation

[praxis-stage-models](./confidence/praxis-stage-models.csv)
Purpose: Track confidence of each model+effort for each stage+complexity for agent delegation.
Columns: `model`, `effort`, `stage`, `complexity`, `confidence`, `run-count`
`model`: the module used for delegation
`effort`: the effort level used for delegation
`stage`: the stage being delegated
`complexity`: the complexity of the plan processed by delegation
`confidence`: confidence level that this combo will be correct on the first pass
`run-count`: run count for this combo at this confidence level
