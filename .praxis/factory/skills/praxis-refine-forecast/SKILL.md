---
name: praxis-refine-forecast
description: Score forecasts against the values of their Signals, move a forecast to Tracked at its first score, review the quality of the Signals through the forecasts, and clear forecasts. Use at the scoring step of `praxis-flow-introspect`.
confidence: Low
complexity: Qualitative
implements:
  - Introspect
---

# Skill: praxis-refine-forecast

## Origin
Praxis Template

## Purpose
Close the loop on forecasting: say which forecasts held, and whether the Signals measured what the forecasts needed, so that introspection is judged by what followed it.

## When to Use
At step 2 of `praxis-flow-introspect`, before the new introspection reads the history; or when the owner asks to clear a forecast.

## How it Works
The script `introspection-ledger` reads each forecast that needs scoring against the runs after the one that made its expectation, and writes a row (Hit, Miss, Null or Unscorable) into its Scores table, moving an Identified forecast to Tracked at its first row. The judgement is what a Miss says about the forecast, and what any score says about the Signal.

## Requirements
At least one forecast in [.praxis/tracking/forecasts/](../../../tracking/forecasts/).

## Inputs
The name of the scoring introspection (its Plan), or the forecast to clear and the reason.

## Procedure
1. Run `python3 -I .praxis/factory/scripts/introspection-ledger/introspection-ledger.py score` and read each forecast's result.
2. Run it again with `--write --by "<the scoring Plan's name>"`: it adds a row to each forecast that needs scoring, replaces a Null row by the next score, moves an Identified forecast to Tracked, and refreshes `Forecast modified:`. A forecast whose last row is a final score of its expectation is not scored again.
3. Review the Signals through the forecasts. For each Miss or Unscorable, say in the forecast's Notes what it assumed and what happened instead, whether the finding behind it was wrong or its fix did not work, and whether the Signal measured what the forecast needed (a metric missing, or measuring something else); propose the Signal change (`praxis-create-signal`). Say so when a Hit was on a target the Signal's history already guaranteed.
4. Review the forecasts themselves. A forecast that should change is adjusted in place with `praxis-create-forecast` (step 5 there), the rationale in the commit message.
5. To clear a forecast, only when its Signals are cleared or the owner asks, remove it with `git rm` and rebuild the list with `introspection-ledger.py list`; git keeps it.
6. Run `python3 -I .praxis/factory/scripts/pre-commit-checks/pre-commit-checks.py`; on a failure, fix it before committing. Commit the forecasts and [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md) with `git -C .praxis`.
7. Give the scores and what they say about the Signals to the introspection's Outcome (`praxis-flow-introspect` step 13).

## Output
Scores written into the forecasts, forecasts moved to Tracked, and the scores and the review of the Signals for the introspection's Outcome.

## Success Criteria
- Every forecast that needed scoring was scored, and each row has its date, its scoring Plan, its window, its value and its result.
- A forecast is Tracked exactly when its Scores table has a row.
- Each Miss and each Unscorable has a note saying what it shows about the forecast and the Signal.

## Domain Alignment

Aligned
- Value: Reliable Self-Knowledge
- Belief: Self-Knowledge Is Reliable Only When Checked Against Outcomes

Unaligned
- none known

## Related Skills

- praxis-create-forecast
- praxis-create-signal
- praxis-flow-introspect

## Troubleshooting

### Issue: A forecast cannot be scored

Identifying:
No run line holds the metric it names.

Solution:
The ledger scores it Unscorable; say which metric is missing, and propose the Signal change.

## Notes

None yet.
