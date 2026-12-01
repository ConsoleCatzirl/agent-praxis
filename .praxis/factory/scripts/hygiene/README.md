# Script: hygiene

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Check the cohesion of domains, factory, and tracking: lists match files, statuses and confidences are valid, alignment references resolve, tracking rows match items, skill names equal directories, a skill's `confidence` and `complexity` equal its tracking row, rule names have the form `X V Y` and rule exceptions the form `X MAY Y if/when Z` (Rule: Praxis Records MUST Conform to Their Templates and Lifecycles).

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/hygiene/hygiene.py [--root ROOT]`. Prints counts and `FINDING` lines, then `Findings: N`; exit 1 if any.

Reads every skill through `install.skill_files`, in [.praxis/factory/skills/](../../skills/) or installed in `.claude/skills/`; [.praxis/factory/skills.md](../../skills.md) links every skill relative to itself: `skills/<name>/SKILL.md`, or `../../.claude/skills/<name>/SKILL.md` for an installed one, which `install.py` writes when it moves the files, since a viewer does not follow the symlink; the lists of domains, Patterns and products are read in the same relative form. Its test copies `.claude/skills` beside the copy of `.praxis` and has a case for an installed skill listed by either path.

## Files

- `__pycache__`
- `hygiene.py`
- `test_hygiene.py`

## Tests

`python3 -I .praxis/factory/scripts/hygiene/test_hygiene.py` (a clean copy has no findings; four planted defects are each found).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
