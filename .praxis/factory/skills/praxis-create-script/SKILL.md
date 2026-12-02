---
name: praxis-create-script
description: Create new scripts in `.praxis/factory/scripts/`
confidence: Low
complexity: Qualitative
implements:
  - Create a Praxis Component
  - Track Confidence
---

# Skill: Create Script

Create a new script in the factory

## Origin
Praxis Template

## Purpose
Create new scripts in the factory

## When to Use
When creating a new script in the factory: the catch-all for any programmatic implementation that is not an agent hook (a Claude Code hook, `praxis-create-hook`) or an MCP tool (`praxis-create-tool`): a check, a git hook, a library, a one-liner, a command-line program.

## How it Works
Implement scripts, right-sized to complexity.

## Requirements
A need for a new script.

## Inputs
None

## Procedure
1. Read [.praxis/factory/README.md](../../README.md) and [.praxis/factory/scripts/README.md](../../scripts/README.md) if they are not already in context, and check [.praxis/factory/scripts.md](../../scripts.md) for an existing script that does the job (if one nearly does, use `praxis-refine-script`).
2. Identify the complexity level of the script.
3. Identify an ideal implementation for the script:
  - **Regex**: prioritize `.sed` scripts, combined with `grep`, `find`, `head`, `tail`, `cut`, `tr`, `sort`, etc.; Python solutions can use `pythonsed` to re-use `.sed` scripts.
  - **Mechanical**: Prioritize shell scripts with compound statements, process redirection, and process substitution for glue code, and Python for shared libraries.
  - **Structural**: Prioritize Python for the use of data structures, using `numpy` and `pandas` for advanced cases.

4. Scaffold it with `python3 -I .praxis/factory/scripts/factory/factory.py create script ${script} --purpose "<one sentence>" --complexity <level> --origin "<the Task or Plan>"` (`--dry-run` first when unsure): it writes the README from the template with both timestamps, Status `Unstable` and Confidence `Low`, lists the script and adds its tracking row at `Unstable`, `Low`, `0`. A script whose files already exist is listed and tracked with `python3 -I .praxis/factory/scripts/add-item/add-item.py --register script ${script}` instead. Then implement the script in its directory with a test that runs it on representative and empty input, and fill in the README's Interface, Files, Tests, Conditions for Revision and Domain Alignment.
5. Commit the script, README, list entry, and tracking row as one logical change with `git -C .praxis`.

## Output
A new script under `.praxis/factory/scripts/${script}/` with a README, a list entry, a tracking row at Unstable and Low, and a commit.

## Success Criteria
The script passes its test, is the smallest complexity level that works, and is listed and tracked.

## Domain Alignment

## Related Skills

- praxis-refine-script
- praxis-create-skill
- praxis-promote-factory

## Troubleshooting

## Notes

None yet.
