# Script: termcheck

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Regex

## Purpose

List uses of retired terms (from `retired.txt`: the names the restructure of 2026-11-20 and the Flow-skill renames replaced) with their replacements, apart from quotations and records, and list the files besides the glossary that define a glossary term.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/termcheck/termcheck.py [--root ROOT] [--memory DIR | --no-memory] [--all] [--definitions]`. `retired.txt` holds one regular expression, a tab, and its replacement per line; add a line for each new rename. Prints `file:line: KIND 'match' -> replacement` lines, the counts of QUOTED and RECORD matches, and `Findings: N` (uses only); exit 1 if any. Read only.

Also reads the files of each skill installed in the project's `.claude/skills/`, and no longer follows symlinks, so an old symlink is not read twice. Test: a retired name in an installed skill is found.

## Files

- `retired.txt`: the retired terms, one regular expression and replacement per line
- `termcheck.py`: the script
- `test_termcheck.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/termcheck/test_termcheck.py` (a clean tree has no findings; a use is counted, a quotation and a record are not, and a current name beside a retired one is told apart).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Practice: Use Plain Language and Defined Terms
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
