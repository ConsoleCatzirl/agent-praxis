# Habit: run-the-structural-checks

Habit created: 2026-12-16T13:10:00-08:00
Habit modified: 2026-12-16T13:10:00-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Run the mechanical checks of cohesion, links, references, templates and file locations.

## Origin

Steps 2 to 7 of `praxis-assess-structure`, less the scripts of the steps that `run-the-semantic-checks` runs.

## Procedure

1. Script: [.praxis/factory/scripts/hygiene/hygiene.py](../../scripts/hygiene/hygiene.py) (the lists, tables and references: lists match their directories, statuses and confidences are valid, alignment references resolve, tracking rows match items)
2. Script: [.praxis/factory/scripts/links/links.py](../../scripts/links/links.py) (the links and anchors of every Markdown file: each target resolves from the file that holds it)
3. Script: [.praxis/factory/scripts/refcheck/refcheck.py](../../scripts/refcheck/refcheck.py) (backticked paths and `praxis-*` skill names name files and skills that exist, and installed skills resolve)
4. Script: [.praxis/factory/scripts/tmplcheck/tmplcheck.py](../../scripts/tmplcheck/tmplcheck.py) (each file against the template of its kind)
5. Script: [.praxis/factory/scripts/layoutcheck/layoutcheck.py](../../scripts/layoutcheck/layoutcheck.py) (each file sits where a README says files of its kind go)

## Interface

Takes nothing; run from the project root. Gives each script's lines: `Findings: N` from `hygiene`, `refcheck`, `tmplcheck` and `layoutcheck`, and `link problems N` from `links`; read only. `refcheck` exits 1 while it reads its baseline of findings (`checks.py` counts it against `.praxis/factory/scripts/checks/baseline.csv`), so the habit's own status is that of its worst step and is read with the counts, not alone.

## Tests

Run once as written from this tree (2026-12-16, `python3 -B -I`): `hygiene` `Findings: 0`; `links` `link problems 1` (a link of `praxis-flow-discern` to a template the tree lacks), exit 0; `refcheck` `Findings: 31` and exit 1; `tmplcheck` `Findings: 0`; `layoutcheck` `Findings: 2` and exit 1. They are the counts `checks.py` gives for those checks on this tree, which it compares with the tree's own baseline.

## Conditions for Revision

A script it names changes its interface or is retired, a structural check is added or removed from `checks.py`, or the skill that names it (`praxis-assess-structure`) stops running the scripts together.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Practice: Right-Size a Task to the Least Powerful Machine That Does It

Ambiguous:
- none known

Contradictory:
- none known
