# Signal: Inaccurate Outcomes

## Description

The share of Analyses whose Result is Inaccurate: detrimental unexpected outcomes occurred.

## Metric

Inaccurate Analyses divided by all non-Bypassed Analyses, per run and across recorded runs; the per-run count is the value named `inaccurate`.

## Purpose

Tracks how often a Prediction missed in a way that cost something. It is the counterpart of Helpful Outcomes: a rising share means Predictions are missing consequences that matter, and a forecast about it (`.praxis/tracking/forecasts/`) is scored against its values.

## Notes

No values yet; `praxis-flow-learn` writes the first value under a Values heading when a run is recorded.
