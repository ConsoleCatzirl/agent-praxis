# Script: history

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Let a script read the git history of `.praxis` and find a file at any commit, whether the files were at the root of the repository, under `.praxis/`, or both over time.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

A library, loaded with `importlib` (`python3 -I` cannot import by name): `History(root)`, with `root` the `.praxis` directory.
- `at(commit)`: the prefix of `.praxis` paths in that commit's tree: `.praxis/` when the commit has `flow.md`, `factory/`, `domains/`, `state/` or `lifecycles/` there (another file of the workspace under `.praxis/`, such as templates, does not count), else none; none when `.praxis` is itself the repository, and `.praxis/` for a commit that does not exist.
- `show(commit, path)`: the text of a path relative to `.praxis` at a commit, or an empty string.
- `ls(commit, *paths)`: the files under those paths at a commit, as paths relative to `.praxis`.
- `pathspecs(*paths)`: pathspecs naming those paths in both layouts, for `git log --` and `git show <commit> --`.
- `git(*args)`: stdout of `git` run at the top of the repository.
Never writes; no output of its own; no exit code.

## Files

- `history.py`
- `test_history.py`

## Tests

`python3 -I .praxis/factory/scripts/history/test_history.py` (5 tests on scratch repositories: `.praxis` as the repository; `.praxis` a directory of a workspace repository; the files moved under `.praxis/` in one commit, with one `log` over both layouts; templates alone under `.praxis/` are not the layout; a missing commit and a repository with no commits).

## Conditions for Revision

A script needs a lookup it does not give (for example the history of a path across a rename), the layout changes again, or git gives a way to ask for a path in a commit that is relative to a directory.

## Domain Alignment

Reinforcing:
- Value: Reliability
- Value: Simplicity

Ambiguous:
- none known

Contradictory:
- none known
