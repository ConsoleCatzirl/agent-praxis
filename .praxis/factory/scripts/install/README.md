# Script: install

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Install a skill or an agent by moving it from `.praxis/factory/` to where Claude Code finds it, record it in `factory/installs.yaml`, and check every install against the install lifecycle.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/install/install.py [check | install NAME | uninstall NAME]`.
- **`install`** moves the skill NAME from `.praxis/factory/skills/` to the same name in `.claude/skills/<name>/` and leaves nothing behind, replacing an installed copy only when it has the same content; for an agent NAME (a directory in `factory/agents/` and no skill of that name) it moves `factory/agents/<name>/<name>.md` to `.claude/agents/<name>.md`, and the agent's README stays. It records the product in `factory/installs.yaml`. A product that is still a symlink from the old process is adopted: the symlink is removed, the files stay, and the product is recorded. **`uninstall`** moves it back and removes the entry. Neither writes the tracking row.
- **`factory/installs.yaml`**: a `skills:` map and an `agents:` map, each `name: path` (relative to the workspace), sorted. The script reads and writes it by hand, without PyYAML.
- **`installed_path(root, ws, kind, name)`** (a function, for other scripts): where a product's files are now.
- **`check`** (the default; `checks.py` runs it) prints each finding and `Findings: N`:
  - an `installs.yaml` entry whose path is missing, or whose product is also still in `factory/`; an installed directory or file in `.claude/` that `installs.yaml` does not list;
  - a symlink from the old process, to adopt with `install NAME`;
  - an `installed` value that disagrees with `installs.yaml`, or that is not Installed or Uninstalled;
  - a product the thresholds say to move: Uninstalled at High and not Retired, or Installed at None or Retired;
  - each skill or agent that is Installed and Unstable, a priority for improving its confidence.
- Exit 1 on a finding or a refusal. Never commits.

`skill_files(root)` and `layout_path(root, f)` (functions, for the scripts that read every skill) give every skill's `SKILL.md`, in `factory/skills/` or installed in `.claude/skills/<name>/`, and name an installed skill's file as `factory/skills/<name>/...`. Test: `test_skill_files_and_layout_path_cover_installed_skills`.

## Files

- `install.py`
- `test_install.py`

## Tests

`python3 -I .praxis/factory/scripts/install/test_install.py` (8 tests on a temporary workspace: install and uninstall move a skill and record it, with no symlink left; entries are sorted and `installed_path` follows them; an identical installed copy is replaced and a different one refused; a symlink from the old process is found, reported once, and adopted without changing the files; the thresholds, the Installed and Unstable priority, and a stray installed directory; a missing, doubled or malformed entry; an agent installs from Low, keeps its README, and uninstalls at None; an agent symlink from the old process is adopted).

## Conditions for Revision

The install rule changes, Claude Code reads skills from another place, or `installs.yaml` and the files disagree often enough that a hook should reconcile them.

## Domain Alignment

Reinforcing:
- Value: Reliability

Ambiguous:
- none known

Contradictory:
- none known
