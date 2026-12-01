# Script: layoutcheck

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Check that each tracked file of `.praxis/` is in a location the layout gives, that no tracked file is empty or generated, that skill and product directories hold their required files, and that the project `.gitignore` ignores `.praxis/` and `.claude/settings.local.json` and does not ignore the skill links in `.claude/skills/`.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/layoutcheck/layoutcheck.py [--root ROOT]`. Uses `git ls-files` and `git check-ignore`. Prints `message` lines and `Findings: N`; exit 1 if any. Read only. A tracked symlink at `factory/skills/<name>` is an installed skill's link and is in the layout; an old "installs.yaml" is not. An installed skill's files are in `.claude/skills/`, so only a skill that is a real directory in [.praxis/factory/skills/](../../skills/) needs its `SKILL.md` and a references README; the symlink at the factory path of an installed skill is checked by `install.py check` against its table row.

## Files

- `layoutcheck.py`: the script
- `test_layoutcheck.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/layoutcheck/test_layoutcheck.py` (a clean scratch repository has no findings; a stray file, an empty file, a tracked `.pyc`, a skill with no `factory/skills/<name>/references/README.md`, and an installed skill's symlink in the layout, an old `"installs.yaml"` out of it, a stray file where a skill directory goes, a script with no README are each found).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
