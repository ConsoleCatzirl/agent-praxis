# Script: refcheck

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Check that backticked paths and `praxis-*` skill names in `.praxis/` and the agent layer of the workspace and of each project repository (the `CLAUDE.md` of the workspace and of each project repository, `.claude/`, the auto-memory) name things that exist, that the skills installed in `.claude/skills/<name>/` are sound, and that every skill an installed skill names is itself installed.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/refcheck/refcheck.py [--root ROOT] [--memory DIR | --no-memory] [--records]`. Skips `state/`; leaves module-relative paths in the `CLAUDE.md` files outside `.praxis/` alone; counts matches in `## Origin` and `## Evidence Notes` apart as records (listed with `--records`). Prints `file:line: message` lines, the record count, and `Findings: N`; exit 1 if any. Read only. An installed skill (moved to `.claude/skills/<name>/`, listed in `factory/installs.yaml`) counts as a skill that exists, and the files of installed skills and agents (`.claude/skills/<name>/`, `.claude/agents/`) are read like the rest of `.praxis/`; a skill still a symlink from the old process is left to `install.py check`, and a skill in `.claude/skills/<name>/` that `installs.yaml` does not list is a finding.

Limits: a backticked token with a `/` that is not a path (an MCP method such as `tools/call`) is reported; paths created on demand (`.claude/agents/`, `.claude/settings.json`) are reported while they do not exist.

## Files

- `refcheck.py`: the script
- `test_refcheck.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/refcheck/test_refcheck.py` (an unlinked skill named by a linked one, a record, a missing path, a missing skill, a missing bare `.md` name, and a dangling link are each found).

Template and Claude branch names of the Praxis project (the empty, semantic and opinionated template branches, and the Claude branches) are skipped when they do not resolve; the branch names of the former project process (spec, tests, feature, release and the like) are no longer skipped.

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Practice: Cross-Check Paired Documents After Substantial or Accumulated Changes

Ambiguous:
- none known

Contradictory:
- none known
