# Script: layoutcheck

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Check that each tracked file of `.praxis/` is in a location the layout gives, that no tracked file is empty or generated, that skill and product directories hold their required files, and that the workspace `.gitignore` ignores `.praxis/` and `.claude/settings.local.json` and does not ignore the skill links in `.claude/skills/<name>/`.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/layoutcheck/layoutcheck.py [--root ROOT]`. Uses `git ls-files` and `git check-ignore`. Prints `message` lines and `Findings: N`; exit 1 if any. Read only. `factory/installs.yaml` is a location the layout gives. An installed skill has left `factory/`, so only a skill still in `factory/skills/` needs its `SKILL.md` and a references README; a tracked symlink at `factory/skills/<name>` (the old process) is left to `install.py check`, which reports it.

## Files

- `layoutcheck.py`: the script
- `test_layoutcheck.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/layoutcheck/test_layoutcheck.py` (a clean scratch repository has no findings; a stray file, an empty file, a tracked `.pyc`, a skill with no `factory/skills/<name>/references/README.md`, and `installs.yaml` in the layout, an old skill symlink left to `install.py`, an empty `installs.yaml`, a stray file where a skill directory goes, a script with no README are each found).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
