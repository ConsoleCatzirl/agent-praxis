# Praxis Flow

A process for planning our actions, reflecting on them, and improving behavior.

## Directory Structure

`.praxis/`: Base directory for everything related to Praxis Flow

`.praxis/flow.md`: The Praxis Flow overview

[.praxis/glossary.md](.praxis/glossary.md): Definitions for key Praxis Flow terms

[.praxis/domains/](.praxis/domains/): Domains of items (beliefs, environment, expectations, intentions, opinions, practices, principles, rules, values); Asserted items are enforced

[.praxis/factory/](.praxis/factory/): The Factory: agents, habits, hooks, patterns, scripts, skills, and tools, with their READMEs and lists

[.praxis/factory/skills/](.praxis/factory/skills/): All skills, including the Flow skills (`praxis-flow-*`); an installed skill is moved to `.claude/skills/<name>/` and recorded in `.praxis/factory/installs.yaml`

[.praxis/lifecycles/](.praxis/lifecycles/): State-machine grammars for each component

`.praxis/state/`: State tracking for each run through the Praxis Flow

[.praxis/templates/](.praxis/templates/): Templates for all aspects of the Praxis Flow

[.praxis/tracking/](.praxis/tracking/): Confidence tables, Signals, and introspections (`introspections.md` and `introspections/`) for the quality of the domains, the factory, and the Praxis Flow itself
