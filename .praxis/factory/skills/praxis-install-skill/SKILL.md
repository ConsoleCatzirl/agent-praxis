---
name: praxis-install-skill
description: Install a skill by moving it from `.praxis/factory/skills/${skill}` to `.claude/skills/${skill}`, leaving a symlink at its factory path, and recording the install path in its confidence table row, or uninstall it by reversing that.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Install Skill

## Origin
Praxis Template

## Purpose
Make a skill available to the agent only when the thresholds in `praxis-promote-factory` say its confidence supports it, and keep one record of what is installed: the `install` column of its confidence table row, with the skill's factory path left as a symlink to its install path.

## When to Use
When a skill's confidence reaches the level `praxis-promote-factory` gives (High; Medium for a `praxis-flow-*` skill), or falls to None or the skill is Retired.

## How it Works
The skill checks the skill's confidence against the thresholds in `praxis-promote-factory`, moves the directory with `git mv`, leaves a symlink at its factory path, and sets or empties the `install` column of its row.

## Requirements
- The skill's directory exists in `.praxis/factory/skills/${skill}` (to install), or is in `.claude/skills/${skill}` with a symlink at its factory path (to uninstall).
- The install step of `praxis-promote-factory` has been read.

## Inputs
The skill's name, and whether to install or uninstall it.

## Procedure
1. Read the install step of [.praxis/factory/skills/praxis-promote-factory/SKILL.md](../praxis-promote-factory/SKILL.md) and the skill's row in [.praxis/tracking/confidence/skills.csv](../../../tracking/confidence/skills.csv).
2. Check the skill's confidence against the thresholds (to install: High, or Medium for a `praxis-flow-*` skill; to uninstall: None or Retired); if they do not give the move, stop and say why.
3. To install, run `git mv .praxis/factory/skills/${skill} .claude/skills/${skill}` from the repository root, make the symlink with `ln -s ../../../.claude/skills/${skill} .praxis/factory/skills/${skill}` and `git add` it, and set `install` to `.claude/skills/${skill}` in the skill's row of [.praxis/tracking/confidence/skills.csv](../../../tracking/confidence/skills.csv).
4. To uninstall, `git rm` the symlink at `.praxis/factory/skills/${skill}`, run `mkdir -p .praxis/factory/skills` (git removes the directory when the symlink was its last entry), run the move the other way, and empty `install` in the skill's row.
5. Check by hand that the skill's files are in exactly one place, `.praxis/factory/skills/${skill}` when uninstalled and `.claude/skills/${skill}` when installed, that an installed skill has a symlink at its factory path that resolves, that `install` is set exactly when the skill is installed, and that each document that names the skill's factory path still resolves.
6. Commit the move and the row as one logical change, naming the skill and the confidence that allowed it.

## Output
The skill's directory at its new location, its `install` column updated, and a commit.

## Success Criteria
- The skill's files are in exactly one of `.praxis/factory/skills/${skill}` and `.claude/skills/${skill}`, and when installed its factory path is a symlink to them.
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

### Issue: The skill is in both places, or its factory path is not a symlink

Identifying:
A copy was made instead of a move, or the symlink was not made; the factory path is a real directory while `install` is set.

Solution:
Remove the copy that the thresholds say should not hold it, make the symlink, and fix the `install` column.

## Notes

None yet.
