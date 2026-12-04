---
name: praxis-refine-introspection
description: Correct an introspection's item, or clear it. Scoring forecasts is `praxis-refine-forecast`.
confidence: Low
complexity: Qualitative
implements:
  - Introspect
---

# Skill: Praxis Refine Introspection

## Origin
Praxis Template

## Purpose
Keep each introspection's item true to what that introspection read and found, and clear it only when the owner asks.

## When to Use
When an item in [.praxis/tracking/introspections/](../../../tracking/introspections/) must be corrected or cleared.

## How it Works
The skill edits only the field that is wrong, and says what and why in Notes; to clear an item it removes the item and its list line.

## Requirements
At least one item in [.praxis/tracking/introspections/](../../../tracking/introspections/).

## Inputs
The item to correct or clear, and the reason.

## Procedure
1. Read the item and [.praxis/tracking/introspections.md](../../../tracking/introspections.md).
2. To correct an item, edit only the field that is wrong, say what and why in Notes, and update the modified timestamp from `date -Iseconds`.
3. To clear an item, only when the owner asks, remove it with `git rm` and its line from the list; git keeps it. First check that no forecast in [.praxis/tracking/forecasts/](../../../tracking/forecasts/) names it in `Made by`; where one does, change that line to the Plan that made the forecast.
4. Commit the item and [.praxis/tracking/introspections.md](../../../tracking/introspections.md) as one logical change.

## Output
A corrected item, or an item cleared with its list line.

## Success Criteria
- Only the field that was wrong changed, and Notes says why.
- No forecast names an item that no longer exists.

## Domain Alignment

Aligned
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Unaligned
- none known

## Related Skills

- praxis-create-introspection
- praxis-refine-forecast
- praxis-flow-introspect

## Troubleshooting

### Issue: A forecast names the item to clear

Identifying:
A forecast's `Made by` line names the introspection.

Solution:
Change it to the Plan that made the forecast, then clear the item.

## Notes

None yet.
