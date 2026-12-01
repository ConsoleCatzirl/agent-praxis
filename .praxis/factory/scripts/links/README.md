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

`python3 -I .praxis/factory/scripts/links/links.py <file.md>...`
- Skips links with a scheme (`https:` and the like) and text inside backticks; resolves a path from the linking file's directory; computes GitHub-style anchors (lowercase, punctuation dropped, spaces to hyphens, `-1` for repeats).
- Every target resolves from the directory of the file that holds it, as a GitHub or Gitea viewer resolves it, so the list files link relative to themselves (a link from [.praxis/domains/rules.md](../../../domains/rules.md) to a file in the folder named rules; 2026-11-30, the owner; before this a target that started with `.praxis/` was read from the directory that holds `.praxis/`, which a viewer does not do). A path that goes through a symlink is reported: a viewer shows the symlink, not the directory behind it, so an installed skill is linked at its install path.
- Prints each missing file or bad anchor and `link problems N`. Read only.

## Files

- `links.py`: the script
- `test_links.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/links/test_links.py` (a relative link, an anchor, a scheme, and a code span pass; a missing file, the old `.praxis/`-rooted form in a list file, a bad anchor, and a path through a symlink are reported).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
