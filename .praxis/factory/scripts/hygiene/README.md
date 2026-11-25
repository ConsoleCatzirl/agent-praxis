# Script: hygiene

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Check the cohesion of domains, factory, and tracking: lists match files, statuses and confidences are valid, alignment references resolve, tracking rows match items, skill names equal directories, a skill's `confidence` and `complexity` equal its tracking row, rule names have the form `X V Y` and rule exceptions the form `X MAY Y if/when Z` (Rule: Praxis Records MUST Conform to Their Templates and Lifecycles).

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/hygiene/hygiene.py [--root ROOT]`. Prints counts and `FINDING` lines, then `Findings: N`; exit 1 if any.

Reads every skill through `install.skill_files`, in `factory/skills/` or installed in `.claude/skills/<name>/`; `factory/skills.md` may link an installed skill by `.claude/skills/<name>/SKILL.md` or by its old `.praxis/factory/skills/<name>/SKILL.md`. Its test copies `.claude/skills/<name>/` beside the copy of `.praxis` and has a case for an installed skill listed by either path.

## Files

- `__pycache__`
- `hygiene.py`
- `test_hygiene.py`

## Tests

`python3 -I .praxis/factory/scripts/hygiene/test_hygiene.py` (a clean copy has no findings; four planted defects are each found).

On this branch: several of its tests copy the whole real tree and assert it is clean, or name a rule of the workspace (`every-prompt-must-follow-the-flow`) that the branch does not have, so they fail while the branch's tree has known findings; the checks' baseline records the count of failing tests, and the tests are not weakened.

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
