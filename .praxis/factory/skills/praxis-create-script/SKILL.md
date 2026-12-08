---
name: praxis-create-script
description: Create new scripts in `.praxis/factory/scripts/`
confidence: Low
complexity: Qualitative
implements:
  - Track Confidence
---

# Skill: Create Script

Create a new script in the factory

## Origin
Praxis Template

## Purpose
Implement scripts, right-sized to complexity.

Create new scripts in the factory

## When to Use
When creating a new script in the factory.

## How it Works
The skill names the script's complexity level and chooses the least powerful implementation that does the work at that level, following [.praxis/factory/README.md](../../README.md), "Factory Products and Complexity Levels".

## Requirements
A need for a new script.

## Inputs
None

## Procedure
1. Identify the complexity level of the script.
2. Identify an ideal implementation for the script:
  - **Regex**: prioritize `.sed` scripts, combined with `grep`, `find`, `head`, `tail`, `cut`, `tr`, `sort`, etc.; Python solutions can use `pythonsed` to re-use `.sed` scripts.
  - **Mechanical**: Prioritize shell scripts with compound statements, process redirection, and process substitution for glue code, and Python for shared libraries.
  - **Structural**: Prioritize Python for the use of data structures, using `numpy` and `pandas` for advanced cases.
3. Register the script: add it to [.praxis/factory/scripts.md](../../scripts.md) in alphabetical order, linking to its README, and a row to [.praxis/tracking/confidence/scripts.csv](../../../tracking/confidence/scripts.csv) (`script,complexity,confidence,lifecycle,source,install,current-plan-count,total-plan-count,version`) at `Unstable`, `Low`, plan counts `0`, and version `1.0.0`, with `source` set to `.praxis/factory/scripts/${script}` and `install` empty.

## Output
A new script under `.praxis/factory/scripts/${script}/` with a README (from [.praxis/templates/factory-product-template.md](../../../templates/factory-product-template.md)), its list entry in [.praxis/factory/scripts.md](../../scripts.md), and a tracking row at Unstable and Low.

## Success Criteria
- The script does what its README says, shown by a recorded test or run.
- The list entry, README, and tracking row all exist and agree on the name.
- The complexity level is stated and is the smallest that works.
- The tracking row is at `Unstable`, `Low`, plan counts `0`, and version `1.0.0`, with `source` set to the script's path and `install` empty.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

## Notes

None yet.
