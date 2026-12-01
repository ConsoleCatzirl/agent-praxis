# Script: tmplcheck

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Report, per file, the headings and leading fields that its template requires and the file lacks, and the headings the template lacks (Rule: Praxis Records MUST Conform to Their Templates and Lifecycles).

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/tmplcheck/tmplcheck.py [--root ROOT] [PATH ...]`. Reads the files under ROOT and the files of each skill installed in the project's `.claude/skills/` (it does not follow a symlink from the old process, so nothing is counted twice), and names an installed skill's file as `factory/skills/<name>/...`. Covers domain items, patterns, skills (the heading `Notes` is optional; the `## Procedure` must be one ordered list, numbered 1, 2, 3 ... at each level, with no text outside it, since 2026-11-22), factory product READMEs, state items, and (since 2026-11-21) domain lists and domain READMEs, whose `# ` title is also compared. A template's `[ placeholder ]` in a heading matches any text, and headings out of the template's order are reported. Prints `file: message` lines and `Findings: N`; exit 1 if any.

## Files

- `tmplcheck.py`: the script
- `test_tmplcheck.py`: a test of the 2026-11-21 extension

## Tests

`python3 -I .praxis/factory/scripts/tmplcheck/test_tmplcheck.py` (domain list and README, a placeholder heading, heading order, six malformed skill Procedures: a gap, a repeat, prose, a nested gap, no step, a code block outside a step, and an installed skill checked by its path and without one, with an old symlink counted once); run it on the live tree; `hygiene` and `add-item` tests exercise the same templates.

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
