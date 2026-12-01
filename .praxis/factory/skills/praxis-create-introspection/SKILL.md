---
name: praxis-create-introspection
description: Write an introspection's item in `.praxis/tracking/introspections/`, with its scope, blind spots, findings and suggestions. Its forecasts are written with `praxis-create-forecast`. Use at the record step of `praxis-flow-introspect`.
confidence: Low
complexity: Qualitative
implements:
  - Introspect
---

# Skill: praxis-create-introspection

## Origin
Praxis Template

## Purpose
Record what an introspection read and found, so that the next one starts from where it ended.

## When to Use
At step 12 of `praxis-flow-introspect`, once its findings are triaged and its forecasts are written with `praxis-create-forecast`; once per introspection.

## How it Works
The script `introspection-ledger` writes the item from [.praxis/templates/introspection-template.md](../../../templates/introspection-template.md), Recorded ([.praxis/lifecycles/introspection-lifecycle.md](../../../lifecycles/introspection-lifecycle.md)), and its entry in [.praxis/tracking/introspections.md](../../../tracking/introspections.md): its Scope runs from the end of the last item's Scope (or the first commit) to the current HEAD of `.praxis`, and that end is the marker the next introspection starts from.

## Requirements
The introspection's findings, suggestions and blind spots (steps 1 to 11 of `praxis-flow-introspect`).

## Inputs
The name for the item, the blind spots by kind with the number of the owner's prompts compared, the findings and the suggestions.

## Procedure
1. Run `python3 -I .praxis/factory/scripts/introspection-ledger/introspection-ledger.py add --title "<a short name>" --blind-spots "<count, by kind; prompts compared>" --findings "<the findings>" --suggestions "<the suggestions>"` (and `--notes "<anything the next introspection should know>"`). It writes the item and its list entry, and refuses a name that exists.
2. Read the item it names in [.praxis/tracking/introspections/](../../../tracking/introspections/) against the template: the title is a timestamp, the Scope has two SHAs, and Blind Spots, Findings, Suggestions and Notes are filled in. Run `python3 -I .praxis/factory/scripts/pre-commit-checks/pre-commit-checks.py`; on a failure, fix it before committing.
3. Commit the item and [.praxis/tracking/introspections.md](../../../tracking/introspections.md) with `git -C .praxis`.

## Output
A Recorded item in [.praxis/tracking/introspections/](../../../tracking/introspections/) and its entry in [.praxis/tracking/introspections.md](../../../tracking/introspections.md).

## Success Criteria
- The item follows the template: a timestamp title, a Scope of two SHAs, the number of blind spots, and the findings and suggestions.
- It has no Status, Runs, Forecasts or Scores.
- `pre-commit-checks` passed before the commit.

## Domain Alignment

Aligned
- Belief: Self-Knowledge Is Reliable Only When Checked Against Outcomes
- Value: Accountability

Unaligned
- none known

## Related Skills

- praxis-flow-introspect
- praxis-create-forecast
- praxis-refine-introspection

## Troubleshooting

### Issue: There is no earlier marker

Identifying:
No item is listed in [.praxis/tracking/introspections.md](../../../tracking/introspections.md).

Solution:
The ledger starts the Scope at the first commit and says so; state in Notes that the scope is all history.

## Notes

None yet.
