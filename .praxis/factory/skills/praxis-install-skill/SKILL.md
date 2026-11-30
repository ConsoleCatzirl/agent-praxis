---
name: praxis-install-skill
description: Install a skill by moving it from `.praxis/factory/skills/` to `.claude/skills/${skill}` and recording it in the `install` column of its confidence table row, or uninstall it by moving it back.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Install Skill

## Origin
Praxis Template

## Purpose
Make a skill available to the agent only when the thresholds in `praxis-promote-factory` say its confidence supports it, and keep one record of what is installed: the `install` column of its confidence table row.

## When to Use
When a skill's confidence reaches the level `praxis-promote-factory` gives (High; Medium for a `praxis-flow-*` skill), or falls to None or the skill is Retired.

## How it Works
The skill checks the skill's confidence against the thresholds in `praxis-promote-factory`, moves the directory with `git mv` so nothing is left behind, and sets or empties the `install` column of its row.

## Requirements
- The skill's directory exists in `.praxis/factory/skills/` (to install) or in `.claude/skills/${skill}` (to uninstall).
- The install step of `praxis-promote-factory` has been read.

## Inputs
The skill's name, and whether to install or uninstall it.

## Procedure
1. Read the install step of `.praxis/factory/skills/praxis-promote-factory/SKILL.md` and the skill's row in `.praxis/tracking/confidence/skills.csv`.
2. Check the skill's confidence against the thresholds (to install: High, or Medium for a `praxis-flow-*` skill; to uninstall: None or Retired); if they do not give the move, stop and say why.
3. To install, run `git mv .praxis/factory/skills/${skill} .claude/skills/${skill}` from the repository root, so that nothing is left in `.praxis/factory/skills/`, and set `install` to `.claude/skills/` in the skill's row of `.praxis/tracking/confidence/skills.csv`.
4. To uninstall, run the move the other way and empty `install` in the skill's row.
5. Check by hand that the directory exists in exactly one of the two places, that `install` is set exactly when the skill is in `.claude/skills/${skill}`, and that each document that names the skill's path still resolves.
6. Commit the move and the row as one logical change, naming the skill and the confidence that allowed it.

## Output
The skill's directory at its new location, its `install` column updated, and a commit.

## Success Criteria
- The skill is in exactly one of `.praxis/factory/skills/` and `.claude/skills/${skill}`.
- Its `install` column is set if and only if it is installed.

## Domain Alignment

Aligned
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Rule: An Installed Skill MUST Be Recorded in Its Install Column

Unaligned
- none known

## Related Skills

- praxis-promote-factory
- praxis-refine-skill

## Troubleshooting

### Issue: The skill is in both places

Identifying:
A copy was made instead of a move.

Solution:
Remove the copy that the thresholds say should not hold it, and fix the `install` column.

## Notes

None yet.
