# Confidence Tracking

## Confidence Tables

### Evidence-Based Domain Items

[Beliefs](./confidence/beliefs.csv)
Columns: `confidence`, `lifecycle`, `details`, `name`
`confidence`: confidence level for this belief.
`lifecycle`: lifecycle state for this belief.
`details`: file name with details for this belief.
`name`: the name of this pattern.

[Expectations](./confidence/expectations.csv)
Columns: `confidence`, `lifecycle`, `details`, `name`
`confidence`: confidence level for this expectation.
`lifecycle`: lifecycle state for this expectation.
`details`: file name with details for this expectation.
`name`: the name of this expectation.

[Patterns](./confidence/patterns.csv)
Columns: `confidence`, `lifecycle`, `complexity`, `details`, `name`
`confidence`: confidence level for this pattern.
`lifecycle`: lifecycle state for this pattern.
`complexity`: highest complexity level of any factory product used by this pattern
`details`: file name with details for this pattern.
`name`: the name of this pattern.

### Factory Products

[Scripts](./confidence/scripts.csv)
Columns: `script`, `complexity`, `confidence`, `lifecycle`, `source`, `install`, `current-plan-count`, `total-plan-count`, `version`
`script`: the factory script being tracked
`complexity`: highest complexity level of this script
`confidence`: the confidence level for this script
`lifecycle`: the lifecycle state for this script
`current-plan-count`: the Plans that used the product since its last major (breaking) revision or its creation; `total-plan-count`: the Plans that used it over all its revisions; `version`: its semver MAJOR.MINOR.PATCH, 1.0.0 at creation (a major revision changes how the product is used, a minor one what it does, a patch fixes it)
`source`: where this script lives (see Source and Install below)
`install`: where this script is installed (see Source and Install below)

[Skills](./confidence/skills.csv)
Columns: `skill`, `model`, `effort`, `complexity`, `confidence`, `lifecycle`, `source`, `install`, `current-plan-count`, `total-plan-count`, `version`
`skill`: the factory skill being tracked
`model`: the model for this confidence level
`effort`: the effort level for this confidence level
`complexity`: highest complexity level of this skill
`confidence`: the confidence level for this skill
`lifecycle`: lifecycle state for this skill.
`current-plan-count`: the Plans that used the product since its last major (breaking) revision or its creation; `total-plan-count`: the Plans that used it over all its revisions; `version`: its semver MAJOR.MINOR.PATCH, 1.0.0 at creation (a major revision changes how the product is used, a minor one what it does, a patch fixes it)
`source`: where this skill lives (see Source and Install below)
`install`: where this skill is installed (see Source and Install below)

[Agents](./confidence/agents.csv)
Columns: `agent`, `model`, `effort`, `complexity`, `confidence`, `lifecycle`, `source`, `install`, `current-plan-count`, `total-plan-count`, `version`
`agent`: the factory agent being tracked
`model`: the model for this confidence level
`effort`: the effort level for this confidence level
`complexity`: highest complexity level of this agent
`confidence`: the confidence level for this agent
`lifecycle`: lifecycle state for this agent.
`current-plan-count`: the Plans that used the product since its last major (breaking) revision or its creation; `total-plan-count`: the Plans that used it over all its revisions; `version`: its semver MAJOR.MINOR.PATCH, 1.0.0 at creation (a major revision changes how the product is used, a minor one what it does, a patch fixes it)
`source`: where this agent lives (see Source and Install below)
`install`: where this agent is installed (see Source and Install below)

[Habits](./confidence/habits.csv)
Columns: `habit`, `confidence`, `lifecycle`, `source`, `install`, `current-plan-count`, `total-plan-count`, `version`
`habit`: the factory habit being tracked
`confidence`: the confidence level for this habit
`lifecycle`: lifecycle state for this habit.
`current-plan-count`: the Plans that used the product since its last major (breaking) revision or its creation; `total-plan-count`: the Plans that used it over all its revisions; `version`: its semver MAJOR.MINOR.PATCH, 1.0.0 at creation (a major revision changes how the product is used, a minor one what it does, a patch fixes it)
`source`: where this habit lives (see Source and Install below)
`install`: where this habit is installed (see Source and Install below); always empty, since a habit is not installed

[Hooks](./confidence/hooks.csv)
Columns: `hook`, `confidence`, `lifecycle`, `source`, `install`, `current-plan-count`, `total-plan-count`, `version`
`hook`: the factory hook being tracked
`confidence`: the confidence level for this hook
`lifecycle`: lifecycle state for this hook.
`current-plan-count`: the Plans that used the product since its last major (breaking) revision or its creation; `total-plan-count`: the Plans that used it over all its revisions; `version`: its semver MAJOR.MINOR.PATCH, 1.0.0 at creation (a major revision changes how the product is used, a minor one what it does, a patch fixes it)
`source`: where this hook lives (see Source and Install below)
`install`: where this hook is installed (see Source and Install below)

[Tools](./confidence/tools.csv)
Columns: `tool`, `confidence`, `lifecycle`, `source`, `install`, `current-plan-count`, `total-plan-count`, `version`
`tool`: the factory tool being tracked
`confidence`: the confidence level for this tool
`lifecycle`: lifecycle state for this tool.
`current-plan-count`: the Plans that used the product since its last major (breaking) revision or its creation; `total-plan-count`: the Plans that used it over all its revisions; `version`: its semver MAJOR.MINOR.PATCH, 1.0.0 at creation (a major revision changes how the product is used, a minor one what it does, a patch fixes it)
`source`: where this tool lives (see Source and Install below)
`install`: where this tool is installed (see Source and Install below)

### Source and Install

Every factory product table has a `source` column and an `install` column, which say where each product lives and where it is installed. `source` is the path of the product inside [.praxis/factory/](../factory/): its directory (`.praxis/factory/skills/<name>`, `.praxis/factory/agents/<name>`, `.praxis/factory/scripts/<name>`, `.praxis/factory/hooks/<name>`, `.praxis/factory/habits/<name>` or `.praxis/factory/tools/<name>`). It names the product's own path, never a directory that holds many products, and it is the same whether the product is installed or not; a tool the agent tool provides itself has a README under `.praxis/factory/tools/<name>` that describes it. `install` is empty while the product is uninstalled, and otherwise the path of the product at its install location (`.claude/skills/<name>` for a skill, `.claude/agents/<name>.md` for an agent, the settings file that registers a hook or a tool). When a product is installed its files live at the install path, and its `source` path is a symlink to them. When a product is installed and uninstalled is given by `praxis-promote-factory`: High confidence installs a skill (Medium for a `praxis-flow-*` skill), an agent is installed from Low, and a product is uninstalled only at None or when Retired. A habit and a script are not installed, so their `install` stays empty; a Pattern's table has neither column, since a Pattern is read by path and is never installed.

### Praxis Stage Delegation

[praxis-stage-models](./confidence/praxis-stage-models.csv)
Purpose: Track confidence of each model+effort for each stage+complexity for agent delegation.
Columns: `model`, `effort`, `stage`, `complexity`, `confidence`, `run-count`
`model`: the model used for delegation
`effort`: the effort level used for delegation
`stage`: the stage being delegated
`complexity`: the complexity of the plan processed by delegation
`confidence`: confidence level that this combo will be correct on the first pass
`run-count`: run count for this combo at this confidence level
