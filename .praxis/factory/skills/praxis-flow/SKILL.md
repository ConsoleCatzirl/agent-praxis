---
name: praxis-flow
description: Run an ad-hoc command through the Praxis Flow by sending it to praxis-flow-entry. Use when a project runs the Flow only when asked, and not on every prompt.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Flow

## Origin
Written for the ad-hoc kind of install, in which the project's agent instructions do not send every prompt through the Flow; the owner asked for one entry point that does.

## Purpose
Start, or resume, a run of the Praxis Flow for one command, so that the Flow applies only where the user asked for it.

## When to Use
When the user types `praxis-flow` with or without a command, in a project whose agent instructions do not begin every prompt with `praxis-flow-entry`.

## How it Works
The skill hands the command to `praxis-flow-entry`, which reads the state and names the stage; the Flow then proceeds stage by stage until `praxis-flow-report` ends the run and clears the state.

## Requirements
`.praxis/` is in the project, and the Flow skills are installed where the agent reads skills.

## Inputs
The user's command, which is the prompt of this run; none means resume the run in the state.

## Procedure
1. Take the words that follow `praxis-flow` as the prompt of this run. When there are none and `.praxis/state/` holds items, resume that run; when there are none and the state is empty, ask the user for the command.
2. Invoke `praxis-flow-entry` with that prompt, and continue with the skill it names.
3. Continue stage by stage, as [.praxis/lifecycles/flow-lifecycle.md](../../../lifecycles/flow-lifecycle.md) gives them, until `praxis-flow-report` has cleared the state.
4. Treat the next prompt as an ordinary one, outside the Flow, unless the user types `praxis-flow` again or the project's instructions send every prompt through the Flow.

## Output
A run of the Flow for the command, ending in the Report and cleared state.

## Success Criteria
The command went through `praxis-flow-entry` and every stage it named, and a prompt without the command did not.

## Domain Alignment

## Related Skills

- praxis-flow-entry
- praxis-flow-report

## Troubleshooting

### Issue: The command arrives while a run is open

Identifying:
`.praxis/state/` holds items from an earlier run, and the user gave a new command.

Solution:
`praxis-flow-entry` decides: a new request with open Tasks goes to `praxis-flow-decompose`, which adds its Tasks to the open run.

## Notes

None yet.
