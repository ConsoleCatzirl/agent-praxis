---
description: template for items in `.praxis/tracking/forecasts/`.
---

# Forecast: [ Forecast Name ]

Forecast created: [ ISO-8601 with seconds and timezone ]
Forecast modified: [ ISO-8601 with seconds and timezone ]

Status: [ Lifecycle Stage ]

Signals:
- [ one or more Signals this forecast is about, each linking `.praxis/tracking/signals/${signal}.md` ]

Made by: [ the introspection that wrote it, or the Plan that did ]

## Expectation

[ `<mean|sum|min|max> <metric> <op> <number> over <N> runs`, where `<metric>` is a per-run value named in the Metric of one of the Signals above ]

## Finding

[ the finding or expectation this forecast tests, and what a Miss would mean ]

## Scores

| Date | Scored by | Window | Value | Result |
|------|-----------|--------|-------|--------|
| [ ISO-8601 date ] | [ the introspection or Plan that scored it, or `adjustment` for the aggregate row of an adjusted forecast ] | [ the first and last run scored, each by its `Clear state` commit ] | [ the value found ] | [ Hit \| Miss \| Null \| Unscorable ] |

## Notes

[ for each Miss, what the forecast assumed and what happened instead, and whether the finding behind it was wrong or its fix did not work; whether the Signals measured what the forecast needed; anything else ]
