---
name: praxis-flow-record
description: Record what we learned from our analysis
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Record

Write changes to relevant praxis domains and tracking.

## Origin
Praxis Template

## Purpose
Maintain a record of changes to any and all aspects of this Praxis Flow

## When to Use
After Learning, before returning control to the user

## How it Works

## Requirements

## Inputs

Current state, tracking, and domains; the uncommitted changes of the outer repositories (the project repository and each project repository) and this run's Outcomes

## Procedure

1. Run `python3 -I .praxis/factory/scripts/state/state.py check reflect`. If it reports any finding, stop: a Task is in no Plan and not Rejected, or a Plan has no Outcome and is not Rejected. Return to `praxis-flow-entry` and finish Plan and Act for them first.
2. Write a Learning for each thing the run learned, from its Analyses and the changes `praxis-flow-learn` made: `python3 -I .praxis/factory/scripts/state/state.py new learning "<name>"` (from [.praxis/templates/learning-template.md](../../../templates/learning-template.md), in `.praxis/state/learnings/`, Recorded), then write its Plans, What Was Learned and Changes Made into the file. A run that learned nothing writes none.
3. If there are any uncommitted changes to `.praxis/`, create one commit per logical change.
4. Commit the changes made during Act in the outer repositories: the project repository and each project repository, which is a directory of the project that holds its own `.git` other than `.praxis/`. Run `python3 -I .praxis/factory/scripts/outerstatus/outerstatus.py`: for each repository it prints the branch and lists the uncommitted paths, marking each `named` when this run's Outcomes name it.
   - If a path the Act changed reads `not named`, add the path to its Outcome first (commit that under `.praxis/`), then run the script again.
   - Commit the `named` paths of each repository by path, from that repository (`git -C <repo> ...`, with paths relative to it), one commit per logical change (an Outcome's change, or a part of it), and never mix repositories in one commit: `git add` an untracked path first, then `git commit -m "<subject>" -m "<attribution line the harness gives>" -- <paths>`. Write the subject in the repository's own style (`git -C <repo> log --oneline -5`): an imperative line that says what changed.
   - Never push; never `git add` `.praxis/` from an outer repository.
   - Leave every `not named` path uncommitted and list it for `praxis-flow-report`: it may be the owner's own work (a repository can hold uncommitted work that the owner started before the run).
   - Show `git -C <repo> status --short` of each repository that was committed to afterward.

## Output

Git commits in `.praxis/` and, for the changes made during Act, in each outer repository they were made in; a list of outer paths left uncommitted, by repository.

## Success Criteria

All changes to files under `.praxis/` are committed to git, every outer path this run's Outcomes name is committed by path in its own repository, and every other uncommitted outer path is listed for the Report.

## Domain Alignment

## Related Skills

- praxis-\*

## Troubleshooting

### Issue: An outer change is not named by any Outcome

Identifying:
`outerstatus.py` marks a path `not named`.

Solution:
If the run's Plan changed it, name it in that Outcome and run the script again; otherwise leave it uncommitted and report it to the owner.

## Notes

None yet.
