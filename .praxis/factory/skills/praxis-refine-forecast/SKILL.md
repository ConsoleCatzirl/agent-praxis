---
name: praxis-refine-forecast
description: Score forecasts against the values of their Signals, move a forecast to Tracked at its first score, review the quality of the Signals and the forecasts, and clear forecasts. Use at the scoring step of `praxis-flow-introspect`.
confidence: Low
complexity: Qualitative
implements:
  - Introspect
---

# Skill: Praxis Refine Forecast

## Origin
Praxis Template

## Purpose
Close the loop on forecasting: say which forecasts held, and whether the Signals measured what the forecasts needed, so that introspection is judged by what followed it.

## When to Use
When an introspection runs and forecasts are not Cleared, or a forecast must be cleared.

## How it Works
The skill reads each forecast against the values its Signals have gained since the forecast was made, adds a row to its Scores table, moves a forecast to Tracked at its first row, and says in Notes what the score shows about the forecast and about its Signals.

## Requirements
At least one forecast in [.praxis/tracking/forecasts/](../../../tracking/forecasts/), and its Signals' Values.

## Inputs
The name of the scoring introspection (its Plan), or the forecast to clear and the reason.

## Procedure
1. Read every forecast in [.praxis/tracking/forecasts/](../../../tracking/forecasts/) that is not Cleared, and the Values of each of its Signals since the forecast's creation date.
2. Score each forecast: add a row to its Scores table with the date, the scoring Plan, the window of runs (the first and last by their `Clear state` commits), the value found, and the result: Hit or Miss when the window holds the number of runs the forecast names, Null when it holds fewer (the next score replaces a Null row), Unscorable when no related Signal holds the metric. Set the Status to `Tracked` at the first row, and update the modified timestamp from `date -Iseconds`.
3. Review the Signals through the forecasts. For each Miss or Unscorable, say in Notes what the forecast assumed and what happened instead, whether the finding behind it was wrong or its fix did not work, and whether the Signal measured what the forecast needed (a metric missing, or measuring something else); propose the Signal change. Say so when a Hit was on a target the Signal's history already guaranteed.
4. Review the forecasts themselves. A forecast that should change is adjusted in place with `praxis-create-forecast` (step 4 there), the rationale in the commit message.
5. To clear a forecast, only when its Signals are cleared or the owner asks, remove it with `git rm` and its line from [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md); git keeps it.
6. Commit the forecasts and the list as one logical change, and give the scores and the review of the Signals to the introspection's Outcome.

## Output
Scores written into the forecasts, forecasts moved to Tracked, and the scores and the review of the Signals for the introspection's Outcome.

## Success Criteria
- Every score has its date, its scoring Plan, its window, its value and its result.
- A forecast is Tracked exactly when its Scores table has a row.
- A forecast adjusted in place has its rows compressed to one aggregate row.

## Domain Alignment

Aligned
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Unaligned
- none known

## Related Skills

- praxis-create-forecast
- praxis-create-signal
- praxis-flow-introspect

## Troubleshooting

### Issue: A forecast cannot be scored

Identifying:
No related Signal holds the metric it names.

Solution:
Score it Unscorable and say which metric is missing; propose the Signal change.

## Notes

None yet.
