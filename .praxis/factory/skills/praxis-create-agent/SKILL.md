---
name: praxis-create-agent
description: Create a new agent in `.praxis/factory/agents/`, right-sized to its complexity, with its README, list entry, and starting confidence, and commit it. Use when a Plan or Task needs an agent that does not exist.
confidence: Low
complexity: Qualitative
implements:
  - Create a Praxis Component
---

# Skill: Praxis Create Agent

Create a new agent in the factory: a custom agent definition (a delegate with its own prompt, tools, model and effort).

## Origin
Praxis Template

## Purpose
Add an agent that is right-sized to its purpose, recorded in the factory list and the confidence table, and starts Unstable until use earns it confidence.

## When to Use
When `praxis-flow-plan` finds that no existing factory product, Pattern, or skill can address a Task and a new agent is the right size of solution. Check [.praxis/factory/agents.md](../../agents.md) first; if an agent exists that nearly fits, use `praxis-refine-agent` instead.

## How it Works
The skill states the agent's purpose and complexity, builds it, tests it, documents it in its README, lists it in [.praxis/factory/agents.md](../../agents.md), and adds its row to [.praxis/tracking/confidence/agents.csv](../../../tracking/confidence/agents.csv) at Unstable and Low (the factory lifecycle's New to Unstable). Creating, listing and tracking it needs no approval; promoting it needs none either and waits for the evidence the factory lifecycle gives.

## Requirements
- A Task or Plan that needs the agent.
- Complexity: Qualitative (an agent exists because the work needs judgement; if the work is mechanical, create a script instead).
- [.praxis/factory/README.md](../../README.md), [.praxis/factory/agents/README.md](../../agents/README.md), and [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md) have been read.

## Inputs
The purpose of the agent, a short name (lowercase, hyphenated, prefixed `praxis-` for skills only), and its intended callers.

## Procedure
1. Read the following files if they are not already in context: [.praxis/factory/README.md](../../README.md), [.praxis/factory/agents/README.md](../../agents/README.md), [.praxis/factory/agents.md](../../agents.md), and [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md).
2. Check that no agent of that name or purpose is listed in [.praxis/factory/agents.md](../../agents.md). If one is, stop and refine it instead.
3. State the purpose in one sentence and choose the complexity level.
4. Check [.praxis/factory/](../../) for existing products to reuse before writing anything new.
5. Scaffold it with `python3 -I .praxis/factory/scripts/factory/factory.py create agent ${agent} --purpose "<one sentence>" --complexity <level> --origin "<the Task or Plan>"` (`--dry-run` first when unsure): it writes the README from the template with both timestamps, Status `Unstable` and Confidence `Low`, lists the agent and adds its tracking row at `Unstable`, `Low`, `0`. An agent whose files already exist is listed and tracked with `python3 -I .praxis/factory/scripts/add-item/add-item.py --register agent ${agent}` instead.
6. Write the agent's single responsibility in one sentence. If it has two, make two agents.
7. Choose the model and effort from [.praxis/tracking/confidence/praxis-stage-models.csv](../../../tracking/confidence/praxis-stage-models.csv) when the agent serves a Flow stage; otherwise start with the cheapest model that plausibly fits and record why.
8. Grant the fewest tools the responsibility needs. Prefer read-only tools; an agent that writes needs a stated reason.
9. Write the agent definition as `.praxis/factory/agents/${agent}/${agent}.md` with Claude Code agent frontmatter (`name`, `description`, `tools`, `model`) and a prompt that states the inputs it receives, the output format it returns, and what it must not do.
10. Fill in `.praxis/factory/agents/${agent}/README.md`: purpose, origin, model and effort, tools granted and why, tests, conditions for revision.
11. Install it with `python3 -I .praxis/factory/scripts/factory/factory.py install agent ${agent}`, which moves the definition to `.claude/agents/${agent}.md`, leaves a symlink to it at `.praxis/factory/agents/${agent}/${agent}.md` and sets `install` in its row: agents are installed from Low, because the Agent tool calls only installed agents ([.praxis/factory/skills/praxis-promote-factory/SKILL.md](../praxis-promote-factory/SKILL.md)).
12. Commit the agent's README, the list, the symlink, and the table row as one logical change with `git -C .praxis`, and the installed file in `.claude/agents/` in the project repository.

## Output
A new agent installed at `.claude/agents/${agent}.md`, with a symlink to it at its factory path and `install` set in its row, with its README (from [.praxis/templates/factory-product-template.md](../../../templates/factory-product-template.md)) in `.praxis/factory/agents/${agent}/`, a list entry, a tracking row at Unstable and Low, and commits in both repositories.

## Success Criteria
- The agent does what its README says, shown by the recorded test or trial.
- The list entry, README, and tracking row all exist and agree on the name.
- The complexity level is stated and is the smallest that works.
- It is installed (agents install from Low), and its evidence is recorded.

## Domain Alignment

None recorded yet; the domain lists are still being populated.

## Related Skills

- praxis-refine-agent
- praxis-create-script
- praxis-create-skill
- praxis-promote-factory
- praxis-flow-plan

## Troubleshooting

### Issue: A smaller solution would do

Identifying:
The agent would only wrap one command or one pattern that already exists.

Solution:
Use the existing product in the Plan or Pattern, and do not add the agent.

### Issue: The test cannot be run safely

Identifying:
Testing the agent would change files, settings, or services outside [.praxis/factory/](../../).

Solution:
Test against a copy or a temporary directory in the scratchpad, and record what was and was not exercised in the README.

## Notes

None yet.
