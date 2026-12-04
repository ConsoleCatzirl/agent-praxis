---
name: praxis-create-forecast
description: Write a forecast's item in `.praxis/tracking/forecasts/`, tied to a finding and to one or more Signals, or adjust a forecast in place. Use at the forecast step of `praxis-flow-introspect`.
confidence: Low
complexity: Qualitative
implements:
  - Introspect
---

# Skill: Praxis Create Forecast

## Origin
Praxis Template

## Purpose
Hold an introspection to the outcomes that follow it: record what it expects of the Signals, falsifiably, so that later introspections can score the forecasts.

## When to Use
At the forecast step of `praxis-flow-introspect`, after its findings are written, and when a score shows that a forecast should be adjusted.

## How it Works
The skill chooses three to five forecasts tied to findings, each about at least one Signal, writes each item from the forecast template in the Identified stage, lists it, and commits.

## Requirements
- The introspection's findings.
- [.praxis/templates/forecast-template.md](../../../templates/forecast-template.md) and [.praxis/lifecycles/forecast-lifecycle.md](../../../lifecycles/forecast-lifecycle.md) have been read.
- The Signals the forecasts are about exist in [.praxis/tracking/signals/](../../../tracking/signals/).

## Inputs
The Plan's name, the findings, and the Signals they bear on, with the values those Signals have gained in recent runs.

## Procedure
1. Read [.praxis/templates/forecast-template.md](../../../templates/forecast-template.md), [.praxis/lifecycles/forecast-lifecycle.md](../../../lifecycles/forecast-lifecycle.md), [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md), and each related Signal's file with its Values.
2. Choose three to five forecasts about the runs after this one, each tied to a finding: what a fix should move, or what will go on if nothing changes. Write each expectation as `<mean|sum|min|max> <metric> <op> <number> over <N> runs`, where the metric is a per-run value written under a Values heading of a related Signal, with the threshold set from that Signal's recent values. Prefer a forecast that could miss over one that cannot.
3. Give every forecast one or more Signals. If no Signal records the metric a finding needs, create the Signal first (`praxis-create-signal`) or write no forecast for it; never write a forecast with no Signal.
4. To adjust a forecast, edit its item in place: the Expectation and the Finding, the modified timestamp from `date -Iseconds`, and, when it has rows, replace them by one aggregate row (the date of the adjustment, Scored by `adjustment`, the window from the first to the last run of the rows replaced, Value `-`, Result the counts of the results replaced, for example `Hit 2, Miss 1`). The rationale goes into the message of the commit that changes it, not into the file.
5. Create each item `.praxis/tracking/forecasts/${date}-${name}.md` from the template: Status `Identified`, both timestamps from `date -Iseconds`, the Signals, who made it, the expectation, the finding, and an empty Scores table.
6. Add each item to [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md), oldest first.
7. Commit the items and the list as one logical change.

## Output
Identified items in [.praxis/tracking/forecasts/](../../../tracking/forecasts/) and their entries in [.praxis/tracking/forecasts.md](../../../tracking/forecasts.md).

## Success Criteria
- Every forecast names a metric, an operator, a number and a number of runs, relates to at least one Signal, and could be scored Hit or Miss.
- Every item is in the Identified stage (or keeps its stage when adjusted) and listed.
- An adjusted forecast has one aggregate row in place of its earlier rows, and its rationale is in the commit message.

## Domain Alignment

Aligned
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Unaligned
- none known

## Related Skills

- praxis-refine-forecast
- praxis-create-signal
- praxis-flow-introspect

## Troubleshooting

### Issue: The forecasts cannot miss

Identifying:
Every threshold is already met by the Signals' recent values.

Solution:
Reset the thresholds, and record in Notes that the history guaranteed the first set.

### Issue: No Signal records the metric

Identifying:
The finding is about something no Signal's Values hold.

Solution:
Create the Signal with `praxis-create-signal`, or leave the finding without a forecast.

## Notes

None yet.
