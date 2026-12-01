---
name: praxis-refine-skill
description: Process for iteratively improving skills
confidence: Low
complexity: Qualitative
implements:
  - Refine a Praxis Component
---

# Skill: Praxis Refine Skill

The process for modifying skills. 

## Origin
Praxis Template

## Purpose
Iterative improvement.

## When to Use
When modifying the behavior of a skill.

## How it Works
The skill reads the skill and its tracking row, moves mechanical steps into scripts, makes the smallest change to the procedure that serves the reason, re-reads the result as a first-time reader would, and adjusts the skill's lifecycle and confidence in [.praxis/tracking/confidence/skills.csv](../../../tracking/confidence/skills.csv).

## Requirements
An existing skill and a reason to modify it.

## Inputs
Factory products and domain items.

## Procedure

1. Read the following files if they are not already in context:
  - `.praxis/factory/skills/${skill}/SKILL.md` and its row in [.praxis/tracking/confidence/skills.csv](../../../tracking/confidence/skills.csv)
  - `.praxis/{domains,factory}/*.md`
  - [.praxis/templates/skill-template.md](../../../templates/skill-template.md)
  - [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md)
2. If an existing factory product exists to address the purpose of the change, incorporate it into the skill.
3. Add any additional procedure steps that may be required to fulfill the purpose of the change.
4. If the skill comes to implement a Pattern, or stops, change its frontmatter `implements:` and the Pattern's Implementing Skills together (`praxis-refine-pattern`; Rule: Every Pattern MUST Be Implemented by at Least One Skill). A deterministic sequence of products the skill runs in a step belongs in a habit (`praxis-create-habit`), which the step names.
5. If an existing factory product needs to be modified, create a Task and Plan for that modification.
6. If a step has become mechanical, move it into a script (`praxis-create-script`) and have the skill call the script.
7. Re-read the skill as a first-time reader: every step must be followable from the skill and the files it names, and Output and Success Criteria must describe this skill.
8. Reassess the skill's level from its Procedure as it now stands (`.praxis/factory/README.md`, "Factory Products and Complexity Levels"). If it changed, write it to the frontmatter `complexity:`, and recompute each Pattern that names the skill until `python3 -I .praxis/factory/scripts/complexitycheck/complexitycheck.py` reports no finding.
9. Update the skill's row in [.praxis/tracking/confidence/skills.csv](../../../tracking/confidence/skills.csv): its `complexity` as in the frontmatter; a major revision ([.praxis/glossary.md](../../../glossary.md), "Major revision") of a skill at High lowers it to Medium (a minor or patch revision changes no confidence) and keeps it Stable (factory lifecycle, the hysteresis at Medium; an installed skill stays installed); the plan and revision counts are left to `plan-counts.py` (Learn). When the confidence or stage changes, `python3 -I .praxis/factory/scripts/promote/promote.py` writes the file and the row together and refuses a move the lifecycles do not give.
10. Stage the change and run `python3 -I .praxis/factory/scripts/pre-commit-checks/pre-commit-checks.py` (the checks and the staged scripts' tests that Pattern: Refine a Praxis Component requires before a commit); on a failure, fix the cause and run it again, and do not commit until it passes. Then commit the skill, any changed products, and the tracking row as one logical change with `git -C .praxis`. The commit carries the trailer of its kind: `Revision: breaking` for a major revision, `Revision: feature` for a minor one, and `Revision: fix` or none for a patch ([.praxis/glossary.md](../../../glossary.md), "Major revision").

## Output

A modified skill with adjusted lifecycle and confidence, and a commit.

## Success Criteria

The skill's behavior changed as the reason required and nothing more; its tracking row agrees; every product it names exists; a prose step a Pattern needs lives in a skill, and the Pattern's step names it.

## Domain Alignment

## Related Skills

- praxis-create-skill
- praxis-create-pattern
- praxis-refine-pattern
- praxis-create-script
- praxis-promote-factory
- praxis-flow-self-review
- praxis-flow-learn

## Troubleshooting

## Notes

None yet.
