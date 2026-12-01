# Skills

## Skill Lifecycle

Skills follow the factory lifecycle defined at [.praxis/lifecycles/factory-lifecycle.md](../../lifecycles/factory-lifecycle.md).

## List of Skills

A list of skills can be found at [.praxis/factory/skills.md](../skills.md), with more information available at `.praxis/factory/skills/${skill}/README.md`.

## Installing a Skill

A skill is installed and uninstalled by `promote.py` (through `install.py`), at the confidence `praxis-promote-factory` gives: the directory moves to `.claude/skills/${skill}`, `.praxis/factory/skills/${skill}` becomes a symlink to it, and the `install` column of the skill's row in [.praxis/tracking/confidence/skills.csv](../../tracking/confidence/skills.csv) holds `.claude/skills/${skill}`. Uninstalling removes the symlink, moves the directory back and empties `install`.
