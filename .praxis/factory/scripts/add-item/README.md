# Script: add-item

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Add one domain item or pattern from a JSON file: validate, write it from its template's shape, list it alphabetically, add its confidence row.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/add-item/add-item.py [--root ROOT] [--dry-run] ITEM.json`. The JSON has kind, name, status, confidence, sections, alignment (see the module docstring). Refuses, leaving every file as it was, on a duplicate name, wrong sections, an illegal start stage or confidence, or an unresolved alignment reference. `add-item.py [--root ROOT] [--dry-run] --register TYPE NAME` registers an existing skill, script, agent, hook or tool: the list entry in `factory/<type>s.md` in alphabetical order, linked relative to the list file (`skills/<name>/SKILL.md`; 2026-11-30, so a viewer resolves it) (a skill's with its frontmatter `description`) and the tracking row at Unstable, Low, plan counts 0 and revision count 1 (a skill's with its frontmatter `complexity`, a script's with the `Complexity:` line of its README); it refuses a missing product, a skill whose frontmatter `name` is not its directory, a script whose README has no `Complexity:` line, or a name already listed or tracked. Never commits.

## Files

- `__pycache__`
- `add-item.py`
- `test_add_item.py`

## Tests

`python3 -I .praxis/factory/scripts/add-item/test_add_item.py` (8 tests on a scratch copy, 3 of them for `--register`, one of them for a script whose README has no Complexity line).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
