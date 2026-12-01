# Script: introspection-ledger

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Keep the introspection items ([.praxis/tracking/introspections/](../../../tracking/introspections/)) and the forecast items ([.praxis/tracking/forecasts/](../../../tracking/forecasts/)), and score the forecasts against what the runs recorded: the scope and marker of each introspection, and for each forecast its Signals, its expectation about the runs that follow, and a table of its scores.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/introspection-ledger/introspection-ledger.py [--root ROOT] [--signals FILE] {last,metrics,add,forecast,score,list}`.
- `last`: the last introspection's marker (the end of its Scope) and the recorded runs after it (the next introspection's scope); with no item, "none; the scope is all history".
- `metrics`: the metric names a forecast may use, and each run's values since the last marker.
- `add --title T --blind-spots K [--findings TEXT] [--suggestions TEXT] [--notes TEXT]`: writes `tracking/introspections/<date>-<slug>.md` (the template's shape: a timestamp title, Scope from the last marker, or the first commit, to the current HEAD, Blind Spots, Findings, Suggestions, Notes) and rebuilds the lists; exits 2 if the item exists.
- `forecast --name N --signal S (once or more) --made-by TEXT --expect "<expectation>" --finding TEXT [--notes TEXT]`: writes `tracking/forecasts/<date>-<slug>.md`, Identified, with an empty Scores table, and rebuilds the lists; writes nothing and exits 2 if the expectation does not parse, no Signal is given, a Signal does not exist, or the Metric of no Signal given names the metric.
- `score [--all] [--write --by NAME]`: scores each forecast that needs it (no row yet, a Null row, or an aggregate row left by an adjustment; `--all`: every forecast) over the runs after the one that made its expectation (the last commit that added its text; the first run after it is that commit's own run and is skipped): Hit, Miss, Null (fewer runs than the forecast names, with the value so far), or Unscorable. `--write` adds the row to the Scores table, naming the scoring introspection, replaces a Null row by the next score, and moves an Identified forecast to Tracked ([.praxis/lifecycles/forecast-lifecycle.md](../../../lifecycles/forecast-lifecycle.md)).
- `list`: rebuilds [.praxis/tracking/introspections.md](../../../tracking/introspections.md) and [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md) from the item files.
- An expectation is `<mean|sum|min|max> <metric> <op> <number> over <N> runs`, optionally followed by ` -- <reason>`. Metrics come from the per-run lines of `flow-signals.py` (or `--signals`, a saved copy), and each is named in the Metric of the Signal it belongs to.
- Read only except `add`, `forecast`, `score --write`, and `list`. Exit 0; 2 on an expectation that does not parse, or `--write` without `--by`. An adjusted forecast is edited by hand (`praxis-create-forecast`).

## Files

- `introspection-ledger.py`
- `test_introspection_ledger.py`

## Tests

`python3 -I .praxis/factory/scripts/introspection-ledger/test_introspection_ledger.py` (a scratch repository with four recorded runs and a saved flow-signals output: empty ledger, refused adds, `last`, `score` with Hit and Null, the parse of a per-run line). On the real tree: `last` gives "none" before the first entry; `metrics` reads all 8 recorded runs.

## Conditions for Revision

`flow-signals.py` changes its per-run line, a forecast is wanted that no metric expresses, or introspection stops scoring its forecasts.

## Domain Alignment

Reinforcing:
- Practice: State Falsifiable Anticipated Outcomes
- Intention: Predicting Outcomes Accurately
- Belief: Self-Knowledge Is Reliable Only When Checked Against Outcomes
- Value: Accountability

Ambiguous:
- none known

Contradictory:
- none known
