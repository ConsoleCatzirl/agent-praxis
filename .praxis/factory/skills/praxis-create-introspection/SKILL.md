---
name: praxis-create-introspection
description: Write an introspection's item in `.praxis/tracking/introspections/`, with its scope marker, runs read, blind spots, and findings. Its forecasts are written with `praxis-create-forecast`.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Create Introspection

## Origin
Praxis Template

## Purpose
Keep a record of each introspection: what it read and what it found, so that the next one starts from its marker.

## When to Use
At the record step of `praxis-flow-introspect`, after its findings are written and its forecasts are written with `praxis-create-forecast`.

## How it Works
The skill writes the item from the introspection template in the Recorded stage, lists it, and commits.

## Requirements
- The introspection's findings, its run count and its blind spots.
- `.praxis/templates/introspection-template.md` and `.praxis/lifecycles/introspection-lifecycle.md` have been read.

## Inputs
The Plan's name, the number of runs read and their `Clear state` commits, the blind spots by kind, the findings and the suggestions.

## Procedure
1. Read `.praxis/templates/introspection-template.md`, `.praxis/lifecycles/introspection-lifecycle.md` and `.praxis/tracking/introspections.md`.
2. Create the item `.praxis/tracking/introspections/${date}-${name}.md` from the template: Status `Recorded`, both timestamps from `date -Iseconds`, the marker (the repository's HEAD when the item is written), the runs read, the blind spots, the findings and the suggestions.
3. Add the item to `.praxis/tracking/introspections.md`, oldest first.
4. Commit the item and the list as one logical change.

## Output
A Recorded item in `.praxis/tracking/introspections/` and its entry in `.praxis/tracking/introspections.md`.

## Success Criteria
- The item has the template's sections, with the marker, the number of runs and the number of blind spots.
- The item is in the Recorded stage and listed.

## Domain Alignment

Aligned
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Unaligned
- none known

## Related Skills

- praxis-create-forecast
- praxis-refine-introspection
- praxis-flow-introspect

## Troubleshooting

### Issue: There is no earlier marker

Identifying:
No item is listed in `.praxis/tracking/introspections.md`.

Solution:
Write the scope as all history, and say so in the item.

## Notes

None yet.
