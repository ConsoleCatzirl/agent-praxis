# Script: analyses-history

Script created: 2026-12-16T12:25:00-08:00
Script modified: 2026-12-16T12:25:00-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Print the Analyses of the recorded runs after a revision, with their Results and their Surprises, Unfulfilled, and Domain Misalignment sections, read from git at the parent of each run's Clear state commit.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/analyses-history/analyses-history.py [--root .praxis] [--since REV] [--until REV] [--result TYPE] [--sections NAMES] [--count]`.
- A run is a commit whose subject starts `Clear state` (the rule of [flow-signals](../flow-signals/README.md) and of [introspection-ledger](../introspection-ledger/README.md)); its Analyses are read at that commit's parent through [history](../history/README.md), so the layout of `.praxis` does not matter. The subject is tested apart from `git log --grep`, which also matches a body line that begins with the words.
- `--since REV`: the runs whose `Clear state` commit is a descendant of REV (`git rev-list REV..HEAD`); REV is any commit, a `Clear state` commit or an introspection's marker, which is usually a commit in the middle of a run. `flow-signals --since` stops only at a `Clear state` commit and ignores any other revision. `--until REV`: the runs up to REV, inclusive.
- `--result TYPE`: only the Analyses whose Result lists TYPE. `--sections NAMES`: comma-separated sections to print for each Analysis, from Surprises, Unfulfilled, Domain Misalignment, and Other Notes (default Surprises,Unfulfilled). `--count`: totals only.
- Output: `== <commit> <date> (<n> Analyses)` for each run, oldest first, then `-- <Plan> | Result: <types>` and the sections. A section ends at the next label of the Analysis template, so a text line that begins `Rule: ...` does not end it. `--count` prints Runs, Analyses, Surprises, Unfulfilled, and the Results by type.
- The counts follow `flow-signals`: a Surprise or Unfulfilled item is a bullet that does not begin "None" or "n/a", and an Analysis counts once under each Result type it lists. Over the same window its totals equal those of `flow-signals`.
- Read only; it writes nothing. Exit 0, and 2 when REV is not a commit or a section name is unknown.

A shallow clone is refused (`History`, which it builds first): exit 1 with a message, nothing printed.

## Files

- `analyses-history.py`
- `test_analyses_history.py`

## Tests

`python3 -B -I .praxis/factory/scripts/analyses-history/test_analyses_history.py` (9 tests on a scratch repository with two runs: the totals, a body line that is not a run, `--since` with a commit in the middle of a run and with a `Clear state` commit, `--until`, the Result filter, the listing and its sections, a line that begins with a word and a colon, the exit status 2, and that it writes nothing). Checked by mutation on a copy: without the subject test the body-line and total tests fail, and with `--since` ignored the two `--since` tests fail.


## Conditions for Revision

The totals stop equalling those of `flow-signals` over the same window, the template of the Analysis changes a label, or a run is recorded some way other than a `Clear state` commit.

## Domain Alignment

Reinforcing:
- Opinion: Python Suits Structural Scripts
- Value: Reliability

Ambiguous:
- none known

Contradictory:
- none known
