---
description: template for skills in `.praxis/factory/skills/`.
---
name: skill-name
description: One sentence description of what this skill does (required for discloseContext discovery).
confidence: None | Low | Medium | High | Complete
complexity: Trivial | Regex | Mechanical | Structural | Qualitative (the highest level its steps need: `.praxis/factory/README.md`)
implements:
  - [ Name of a Pattern this skill implements; leave out the `implements:` block if none ]
---

# Skill: [name]

## Origin
[ The command or pattern this skill was derived from. ]

## Purpose
[ What this skill is for. ]

## When to Use
[ When this skill should be invoked. ]

## How it Works
[ Step-by-step explanation of how the skill operates. ]

## Requirements
[ What must be true before this skill can run. ]

## Inputs
[ Any inputs this skill accepts. ]

## Procedure
1. [ The first step, as one list item: what to do, and the files it reads or writes by path. ]
2. [ The next step. A Procedure is primarily ordered lists, unordered lists, tables, and diagrams; the items of an ordered list are numbered 1, 2, 3 ... without gaps or repeats (`tmplcheck.py` checks the form and the numbers). ]
   1. [ A sub-step is nested and numbered the same way; a note or a list of cases under a step is indented under it. ]
   - [ A list of cases under a step may be unordered. ]
3. [ Many cases or options go in a table: ]

   | [ Case ] | [ What to do ] |
   |---|---|
   | [ a case ] | [ the action ] |

4. [ A flow with branches goes in a diagram, a fenced block marked `mermaid`, `dot`, `plantuml`, or `ascii`: ]

   ```mermaid
   flowchart TD
     A[ the check ] --> B[ the next step ]
   ```

5. [ The last step, or what to do when a step fails. ]

[ A line of prose may stand beside the lists only where it describes flow control that a list, a table, or a diagram cannot express (when to loop back, a condition on a whole group of steps), and the prose stays under 25% of the Procedure's sentences. ]

## Output
[ What this skill produces ]

## Success Criteria
[ How to know the skill was applied correctly. ]

## Domain Alignment

Aligned
- [ List of aligned domain items ]

Unaligned
- [ List of unaligned domain items ]

## Related Skills

- [ Names of any related skills ]

## Troubleshooting

### Issue: [Common Problem]

Identifying:
[ How to identify this issue ]

Solution:
[ Solution ]

## Notes

[ Any other notes ]
