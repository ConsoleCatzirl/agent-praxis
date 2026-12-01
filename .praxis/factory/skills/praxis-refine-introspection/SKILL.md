---
name: praxis-refine-introspection
description: Correct an introspection's item, or clear it on the owner's word. Scoring forecasts is `praxis-refine-forecast`. Use to correct an item.
confidence: Low
complexity: Qualitative
implements:
  - Introspect
---

# Skill: praxis-refine-introspection

## Origin
Praxis Template

## Purpose
Keep each introspection's item true to what that introspection read and found, and clear it only when the owner asks.

## When to Use
When an item in [.praxis/tracking/introspections/](../../../tracking/introspections/) needs a correction (a SHA or a count wrong), or the owner asks to clear one.

## How it Works
The skill edits only the field that is wrong and says what and why in the item's Notes; to clear an item it removes the item and rebuilds the lists with `introspection-ledger`.

## Requirements
At least one item in [.praxis/tracking/introspections/](../../../tracking/introspections/).

## Inputs
The item to correct or clear, and the reason.

## Procedure
1. Read the item and [.praxis/tracking/introspections.md](../../../tracking/introspections.md).
2. To correct an item, edit only the field that is wrong, and say what and why in its Notes.
3. To clear an item, only on the owner's word, first check that no forecast in [.praxis/tracking/forecasts/](../../../tracking/forecasts/) names it in `Made by`; where one does, change that line to the Plan that made the forecast. Remove the item with `git rm` and rebuild the lists with `python3 -I .praxis/factory/scripts/introspection-ledger/introspection-ledger.py list`; git keeps it.
4. Run `python3 -I .praxis/factory/scripts/pre-commit-checks/pre-commit-checks.py`; on a failure, fix it before committing. Commit the item and [.praxis/tracking/introspections.md](../../../tracking/introspections.md) with `git -C .praxis`.

## Output
A corrected item, or an item cleared with its list line.

## Success Criteria
- Only the field that was wrong changed, and Notes says why.
- No forecast names an item that no longer exists.
- `pre-commit-checks` passed before the commit.

## Domain Alignment

Aligned
- Belief: Self-Knowledge Is Reliable Only When Checked Against Outcomes
- Value: Accountability
- Principle: Honest Reflection

Unaligned
- none known

## Related Skills

- praxis-flow-introspect
- praxis-create-introspection
- praxis-refine-forecast

## Troubleshooting

### Issue: A forecast names the item to clear

Identifying:
A forecast's `Made by` line names the introspection.

Solution:
Change it to the Plan that made the forecast, then clear the item.

## Notes

None yet.
