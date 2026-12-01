# Script: restructure

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Rewrite a live document in place without losing a decision: inventory it item by item, give each item a home, carry the removed items verbatim in the commit message, and check both by script.

## Origin

Part of the template's script set.

## Interface

Run from the repository root that holds the document; paths are arguments, nothing is written except the named outputs.
1. `python3 -I .praxis/factory/scripts/restructure/inventory.py <doc.md> <inventory.tsv>`: one item per non-blank, non-heading, non-table-separator line, as `id, line, section, text` (tab-separated). Run it at Plan as the dry run.
2. Write a homes file by hand: a Python file defining `h = {id: (codes, n_phrase, l_path, l_phrase)}`, where `codes` holds `N` (the rewritten document; `n_phrase` must occur in it), `L` (a linked file `l_path`; `l_phrase` must occur in it) and `G` (the commit-message log; the item's whole line must occur in it), in any combination.
3. `python3 -I .../buildlog.py <inventory.tsv> <homes.py> <summary.txt> <commit-msg.txt> <doc.md> [attribution line]`: the summary, then every `G` item verbatim under its original heading, then the attribution line when one is given (the one the harness gives for commits). A line over 400 characters is logged whole even when not marked `G`.
4. `python3 -I .../check.py <inventory.tsv> <homes.py> <commit-msg.txt> <doc.md>`: every item has a home, every phrase is in its home, every `G` line is in the log; prints `items N problems M`. `<doc.md>` is the rewritten document.
5. Commit with `git commit --cleanup=verbatim -F <commit-msg.txt> -- <paths>`, then run step 4 again over `git log -1 --format=%B` saved to a file.

Limits:
The check verifies the placements, not that they are complete: a partial drop inside a long item, or an item whose home was assigned wrongly, passes. Compare a random sample of the `N` items by hand (`shuf -n 15 --random-source=<(yes)`).

## Files

- `buildlog.py`
- `check.py`
- `inventory.py`

## Tests

See the test files in this directory, if any.

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
