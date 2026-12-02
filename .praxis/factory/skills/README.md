# Skills

## Skill Lifecycle

Skills follow the factory lifecycle defined at [.praxis/lifecycles/factory-lifecycle.md](../../lifecycles/factory-lifecycle.md).

## Naming

A skill's name is `praxis-<verb>-<object>` in kebab case (`praxis-create-rule`, `praxis-refine-skill`), and the Flow's steps are `praxis-flow-<step>`. The directory name, the `name` in the frontmatter, and the name used in other files are the same. A skill that carries out a Pattern may repeat the Pattern's name with its article, as three do (`praxis-propagate-a-rule`, `praxis-restructure-a-live-document`, `praxis-write-a-project-document`); they are the scheme's accepted outliers, and no other skill has an article.

## List of Skills

A list of skills can be found at [.praxis/factory/skills.md](../skills.md), with more information available at `.praxis/factory/skills/${skill}/SKILL.md`.

## Installing a Skill

A skill is installed and uninstalled by `promote.py` (through `install.py`), at the confidence `praxis-promote-factory` gives: the directory moves to `.claude/skills/${skill}`, `.praxis/factory/skills/${skill}` becomes a symlink to it, and the `install` column of the skill's row in [.praxis/tracking/confidence/skills.csv](../../tracking/confidence/skills.csv) holds `.claude/skills/${skill}`. Uninstalling removes the symlink, moves the directory back and empties `install`.
