# Script: links

Script created: 2026-11-24T20:00:48-08:00
Script modified: 2026-11-24T20:00:48-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Check that every relative Markdown link and `#anchor` in the named files resolves, so a rename or a restructure does not leave broken links.

## Origin
Taken from the workspace's script of the same name, without its run evidence; no recorded use on this branch.

## Interface

`python3 -I .praxis/factory/scripts/links/links.py <file.md>...`
- Skips links with a scheme (`https:` and the like) and text inside backticks; resolves a path from the linking file's directory; computes GitHub-style anchors (lowercase, punctuation dropped, spaces to hyphens, `-1` for repeats).
- A target that starts with `.praxis/` resolves from the directory that holds `.praxis/`: the convention of the list files (`domains/*.md`, `factory/*.md`) that `hygiene.py` and `add-item.py` read and write.
- Prints each missing file or bad anchor and `link problems N`. Read only.

## Files

- `links.py`: the script
- `test_links.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/links/test_links.py` (the `.praxis/` convention, a relative link, an anchor, a scheme, and a code span pass; a missing file, a missing `.praxis/` target, and a bad anchor are reported).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
