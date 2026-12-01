---
name: praxis-create-forecast
description: Write a forecast's item in `.praxis/tracking/forecasts/`, tied to a finding and to one or more Signals that name its metric, or adjust a forecast in place. Use at the forecast step of `praxis-flow-introspect`.
confidence: Low
complexity: Qualitative
implements:
  - Introspect
---

# Skill: praxis-create-forecast

## Origin
Praxis Template

## Purpose
Hold an introspection to the outcomes that follow it: record what it expects of the Signals, falsifiably, so that later introspections can score the forecasts.

## When to Use
At step 12 of `praxis-flow-introspect`, once its findings are triaged; and when a score or a finding shows that a forecast should be adjusted.

## How it Works
The judgement is choosing the forecasts: each tied to a finding, each about a Signal whose Metric names the per-run value it cites, each one that could miss. The script `introspection-ledger` writes the item from [.praxis/templates/forecast-template.md](../../../templates/forecast-template.md), Identified ([.praxis/lifecycles/forecast-lifecycle.md](../../../lifecycles/forecast-lifecycle.md)), and its entry in [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md).

## Requirements
The introspection's findings (steps 1 to 11 of `praxis-flow-introspect`), and the Signals they bear on in [.praxis/tracking/signals/](../../../tracking/signals/).

## Inputs
The findings, the Signals they bear on, and the name of the introspection or Plan that makes the forecast.

## Procedure
1. Run `python3 -I .praxis/factory/scripts/introspection-ledger/introspection-ledger.py metrics` and read the metric names and their values in the runs since the last marker, and the Metric of each Signal that names them.
2. Choose three to five forecasts about the runs after this one, each tied to a finding: what a fix should move, or what will go on if nothing changes. Write each as `<mean|sum|min|max> <metric> <op> <number> over <N> runs -- <the finding>`, with the threshold set from the values of step 1. Prefer a forecast that could miss over one that cannot; a set of forecasts the history already guarantees is a finding against the introspection.
3. Give every forecast one or more Signals whose Metric names its metric. If no Signal names the metric a finding needs, add or revise the Signal first (`praxis-create-signal`) or write no forecast for it; never write a forecast with no Signal.
4. For each forecast run `introspection-ledger.py forecast --name "<name>" --signal <signal> (once per Signal) --made-by "<the introspection or Plan>" --expect "<expectation>" --finding "<the finding it tests>"` (and `--notes "<anything the scorer should know>"`). If it refuses, fix what it names and run it again; it writes nothing until the expectation parses and each Signal names the metric.
5. To adjust a forecast, edit its item in place: the Expectation and the Finding, `Forecast modified:` from `date -Iseconds`, and, when it has rows, replace them by one aggregate row (the date of the adjustment, Scored by `adjustment`, the window from the first to the last run of the rows replaced, Value `-`, Result the counts of the results replaced, for example `Hit 2, Miss 1`). The rationale goes into the message of the commit that changes it, not into the file.
6. Read each item against the template. Run `python3 -I .praxis/factory/scripts/pre-commit-checks/pre-commit-checks.py`; on a failure, fix it before committing. Commit the items and [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md) with `git -C .praxis`.

## Output
Identified items in [.praxis/tracking/forecasts/](../../../tracking/forecasts/) and their entries in [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md), or a forecast adjusted in place.

## Success Criteria
- Every forecast names a metric, an operator, a number and a number of runs, relates to a Signal whose Metric names the metric, and could be scored Hit or Miss.
- Each item follows the template and is Identified (or keeps its stage when adjusted) and listed.
- An adjusted forecast has one aggregate row in place of its earlier rows, and its rationale is in the commit message.
- `pre-commit-checks` passed before the commit.

## Domain Alignment

Aligned
- Practice: State Falsifiable Anticipated Outcomes
- Intention: Predicting Outcomes Accurately
- Belief: Self-Knowledge Is Reliable Only When Checked Against Outcomes

Unaligned
- none known

## Related Skills

- praxis-refine-forecast
- praxis-create-signal
- praxis-flow-introspect

## Troubleshooting

### Issue: No Signal names the metric

Identifying:
The finding is about something `introspection-ledger metrics` does not list, or no Signal's Metric names the metric.

Solution:
Choose a nearby metric, add the metric's name to the Metric of the Signal it belongs to (`praxis-create-signal`), or leave the finding without a forecast and propose the metric (a refinement of `flow-signals.py` and `introspection-ledger`) for the owner.

### Issue: The forecasts cannot miss

Identifying:
Every threshold is already met by the Signals' recent values.

Solution:
Reset the thresholds, and record in Notes that the history guaranteed the first set.

## Notes

None yet.
