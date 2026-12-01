# Script: term-rename

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Mechanical

## Purpose

Rename a term across documents without touching quotations of the owner or of sources.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/term-rename/term-rename.py OLD NEW [--apply] FILE...`
- Matches OLD and OLD+"s" as whole words, case-insensitively, and keeps the case of the first letter and the plural.
- An occurrence inside a double-quoted span on its line ("..." or “...”), or on a blockquote line (starting with `>`), is kept and reported as QUOTED.
- Without `--apply` it prints each occurrence as CHANGE or QUOTED with its file, line and context, and the counts; with `--apply` it writes the changes and prints the counts. Exit status 0.
- Run it at Plan as the dry run; check the QUOTED list by hand.

Limits:
- A quotation that spans lines, or one in single quotes, is not seen as a quotation: read the CHANGE list.
- It does not change anchors (`#...-old-term`) or file names: fix the anchors of renamed headings separately.

## Files

- `term-rename.py`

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
