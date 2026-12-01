# Script: install

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Install a skill or an agent by moving it from [.praxis/factory/](../../) to where Claude Code finds it and leaving a symlink at its factory path, and check every install against the `source` and `install` columns of the confidence tables and the install thresholds.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/install/install.py [check | install NAME | uninstall NAME]`.
- **`install`** moves the skill NAME from [.praxis/factory/skills/](../../skills/) to the same name in `.claude/skills/` and makes the relative symlink `.praxis/factory/skills/<name>` to it, points the skill's entry in [.praxis/factory/skills.md](../../skills.md) at the installed files (`../../.claude/skills/<name>/SKILL.md`, since a viewer does not follow the symlink), replacing an installed copy only when it has the same content; for an agent NAME (a directory in [.praxis/factory/agents/](../../agents/) and no skill of that name) it moves `factory/agents/<name>/<name>.md` to `.claude/agents/<name>.md` and makes the symlink at the old path, and the agent's README stays. **`uninstall`** removes the symlink, moves the files back (making the directory again if removing the link emptied it) and points the entry at `skills/<name>/SKILL.md` again. Neither writes the tracking row: `promote.py` writes the `install` column, and `source` is the product's own path whether it is installed or not.
- **`load_installs(root)`** and **`installed_path(root, ws, kind, name)`** (functions, for other scripts): the `install` columns of the tables as {"skills": {name: path}, "agents": {name: path}}, and where a product's files are now; **`source_of`** and **`install_of`** give the two columns' values for a product.
- **`check`** (the default; `checks.py` runs it) prints each finding and `Findings: N`:
  - a `source` that is not the product's own path in [.praxis/factory/](../../); an `install` that is neither empty nor its install location;
  - an `install` whose factory path is not a symlink to its install location, whose installed files are missing, or that is also a real copy in [.praxis/factory/](../../); a symlink whose row has no `install`;
  - an installed directory or file in `.claude/skills/` or `.claude/agents/` whose row has no `install`;
  - a product the thresholds say to move: not installed at High (a `praxis-flow-*` skill at Medium, an agent at Low, since the Agent tool calls only installed agents: the owner, 2026-11-23) and not Retired, or installed at None or Retired;
  - each skill or agent that is installed and Unstable, a priority for improving its confidence.
- Exit 1 on a finding or a refusal. Never commits.

`skill_files(root)` and `layout_path(root, f)` (functions, for the scripts that read every skill) give every skill's `SKILL.md`, in [.praxis/factory/skills/](../../skills/) or installed in `.claude/skills/` (the installed file is the one that counts, found once through the symlink and once directly), and name an installed skill's file as `factory/skills/<name>/...`. Test: `test_skill_files_and_layout_path_cover_installed_skills`.

## Files

- `install.py`
- `test_install.py`

## Tests

`python3 -I .praxis/factory/scripts/install/test_install.py` (8 tests on a temporary project: install and uninstall move a skill and record it, with no symlink left; entries are sorted and `installed_path` follows them; an identical installed copy is replaced and a different one refused; a symlink from the old process is found, reported once, and adopted without changing the files; the thresholds, the Installed and Unstable priority, and a stray installed directory; a missing, doubled or malformed entry; an agent installs from Low, keeps its README, and uninstalls at None; an agent symlink from the old process is adopted).

## Conditions for Revision

The install rule changes, Claude Code reads skills from another place, or the tables and the files disagree often enough that a hook should reconcile them.

## Domain Alignment

Reinforcing:
- Value: Reliability

Ambiguous:
- none known

Contradictory:
- none known
