# Confidence Tracking

## Confidence Levels

How far a tracked subject can be trusted, from least to most:

- **None**: Do not trust, do not use. The subject is considered harmful.
- **Low**: Little evidence of benefit or usefulness. A subject newly created by the agent starts here.
- **Medium**: Used repeatedly without harmful outcomes; accurate or helpful outcomes, with occasional detrimental ones.
- **High**: Suitable for use without extra verification; strongly correlated with accurate outcomes.
- **Complete**: Exhaustively verified with no known failure modes. Reserved for items with extensive, consistent track records.

## Confidence Lifecycle

The moves between the levels, and what triggers each, are in [.praxis/lifecycles/confidence-lifecycle.md](../../lifecycles/confidence-lifecycle.md).

## Confidence Tables

An overview of confidence tables can be found in [.praxis/tracking/confidence.md](../confidence.md),
with individual tables in `.praxis/tracking/confidence/${table}.csv`.
