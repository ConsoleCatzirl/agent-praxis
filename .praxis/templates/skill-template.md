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
1. [ The first step, as one numbered item: what to do, and the files it reads or writes by path. ]
2. [ The next step. The whole Procedure is one ordered list, numbered 1, 2, 3 ... without gaps or repeats. ]
   1. [ A sub-step is nested and numbered the same way; a note or a list of cases under a step is indented under it. ]
3. [ The last step, or what to do when a step fails. No text stands outside the list (`tmplcheck.py` checks it). ]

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
