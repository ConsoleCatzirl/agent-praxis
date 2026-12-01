# Script: promote

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Set the stage and confidence of a domain item, Pattern, or factory product in every place they are recorded, and only along the paths the lifecycles give.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/promote/promote.py [--root ROOT] [--link-root PROJECT] [--dry-run] KIND NAME [--status S] [--confidence C]`.
- KIND is one of the 9 domains (`rule`, `belief`, ...), `pattern`, or a product type (`skill`, `script`, `agent`, `hook`, `tool`). NAME is the heading name or file name, or the product's directory name.
- It refuses, writing nothing:
  - a stage move not in the lifecycle's Stage Flow;
  - a confidence move not in the Level Flow of [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md);
  - a confidence the target stage's `**Confidence:**` list does not allow;
  - for a factory product, a stage move its source stage's Exit Paths do not label with the new confidence (the hysteresis at Medium: Unstable becomes Stable only at High, Stable becomes Unstable only at Low).
- For a factory product given only `--confidence`, it moves the stage with it when the old stage does not allow the new confidence: Unstable at High becomes Stable, Stable at Low becomes Unstable; High to Medium stays Stable, Low to Medium stays Unstable.
  - any move to Cleared.
- It writes the item's `Status:`, `Confidence:` and `modified` lines (for a skill, the frontmatter `confidence:`) and the tracking row (beliefs, expectations, patterns, products).
- For an agent, it installs and uninstalls like a skill, from Low confidence (the Agent tool calls only installed agents: [.praxis/factory/skills/praxis-promote-factory/SKILL.md](../../skills/praxis-promote-factory/SKILL.md)).
- For a hook or a tool, it registers the product with the harness through `factory.py register` when its confidence reaches High and unregisters it at None or Retired (a registered product stays registered between), and writes the `install` column; it refuses, writing nothing, when the README has no `## Registration` section.
- `--evidence TEXT` writes a dated evidence line through `factory.py evidence` (a product or a Pattern); a domain item refuses it.
- For a skill, it follows the install thresholds of [.praxis/factory/skills/praxis-promote-factory/SKILL.md](../../skills/praxis-promote-factory/SKILL.md) through `install.py`: it installs the skill when its confidence reaches High (a `praxis-flow-*` skill: Medium), uninstalls it at None or Retired, keeps it as it is otherwise, and writes the `install` column (the install path, or empty).
- Prints each change. Never commits.

Edits a skill where it is: in `factory/skills/<name>/` or, once installed, in the project's `.claude/skills/<name>/`. Its test asserts that an installed skill is moved, linked from the factory and recorded in its row, and that its confidence is written where it is installed.

## Files

- `promote.py`
- `test_promote.py`

## Tests

`python3 -I .praxis/factory/scripts/promote/test_promote.py` (7 tests on a temporary project: installed at High, kept installed when Unstable and at Low, uninstalled when Retired at None; a Flow skill installed at Medium; retiring uninstalls; with the real lifecycles: an evidenced move with its row and timestamp, six refusals that leave the file alone, a rule with no table, a skill linked on entering Stable and unlinked on leaving it, a dry run and Cleared).

## Conditions for Revision

A lifecycle changes its grammar or its stages' Confidence lines, a tracking table changes its columns, or the installing rule changes.

## Domain Alignment

Reinforcing:
- Rule: Confidence Levels MUST Move Only on Evidence
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Practice: Right-Size a Task to the Least Powerful Machine That Does It

Ambiguous:
- none known

Contradictory:
- none known
