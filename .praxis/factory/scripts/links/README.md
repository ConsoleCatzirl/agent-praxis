# Script: links

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Check that every relative Markdown link and `#anchor` in the named files resolves, so a rename or a restructure does not leave broken links.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/links/links.py [--root ROOT] [<file.md>...]`
- Skips links with a scheme (`https:` and the like) and text inside backticks; resolves a path from the linking file's directory; computes GitHub-style anchors (lowercase, punctuation dropped, spaces to hyphens, `-1` for repeats).
- Every target resolves from the directory of the file that holds it, as a GitHub or Gitea viewer resolves it, so the list files link relative to themselves (a link from [.praxis/domains/rules.md](../../../domains/rules.md) to a file in the folder named rules; 2026-11-30, the owner; before this a target that started with `.praxis/` was read from the directory that holds `.praxis/`, which a viewer does not do). A path that goes through a symlink is reported: a viewer shows the symlink, not the directory behind it, so an installed skill is linked at its install path.
- With no file names it reads every Markdown file of the root `ROOT` (default: the one the script is in): `.praxis/` (not `.git`, and not the items of the run in `.praxis/state/{tasks,plans,predictions,outcomes,analyses}/`, which are cleared every run and quote links), the installed skills under `.claude/skills/<name>/`, and the `*.md` files of the root; a symlinked directory is not followed. This is how `checks.py` runs it. Before, it read nothing without file names and printed `link problems 0`, so the `links` count of `checks.py` was empty.
- Prints each missing file or bad anchor and `link problems N`. Read only.

## Files

- `links.py`: the script
- `test_links.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/links/test_links.py` (a relative link, an anchor, a scheme, and a code span pass; a missing file, the old `.praxis/`-rooted form in a list file, a bad anchor, and a path through a symlink are reported).

The no-file-name mode: its test was written first and failed on the earlier script (it did not know `--root`, and with no names it checked nothing): a scratch root with a broken link in `.praxis/`, a deeper directory, the installed skills and the root files is read (4 problems), and a broken link in a state item, a state item directory and `.git` is not; with a file name only that file is read.
## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
