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

## Requirements
An existing skill and a reason to modify it.

## Inputs
Factory products and domain items.

## Procedure

1. Read the following files if they are not already in context:
  - `.praxis/{domains,factory}/*md`
  - [.praxis/templates/skill-template.md](../../../templates/skill-template.md)
2. If an existing factory product exists to address the purpose of the change, incorporate it into the skill.
3. Add any additional procedure steps that may be required to fulfill the purpose of the change.
4. If an existing factory product needs to be modified, create a Task and Plan for that modification.

## Output

A modified skill with adjusted confidence.

## Success Criteria

- The change matches the stated reason and nothing more.
- An existing factory product that does the job is used instead of new procedure, and a product that needs a change has its own Task and Plan.
- The skill's frontmatter, its tracking row, and its confidence agree after the change.
- The lifecycle and confidence are a legal move in [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md).

## Domain Alignment

## Related Skills

- praxis-flow-entry
- praxis-flow-decompose
- praxis-flow-plan
- praxis-flow-predict
- praxis-flow-discern
- praxis-flow-act
- praxis-flow-analyze
- praxis-flow-learn
- praxis-flow-record

## Troubleshooting

## Notes

None yet.
