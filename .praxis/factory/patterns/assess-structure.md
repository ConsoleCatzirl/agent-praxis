# Pattern: Assess Structure

Pattern created: 2026-11-24T19:09:56-08:00
Pattern modified: 2026-11-24T19:09:56-08:00

Status: Hypothesized

Confidence: Low

## Description

Check that links and paths resolve, files follow their templates, lifecycles are valid state machines, files are where their READMEs put them, and content is in the file that owns it, over `.praxis/` and the agent layer and documents of every project repository; fix the mechanical findings when the Plan allows it and hand the rest to Learn.

## Origin

Taken from the workspace's Pattern of the same name, without its run evidence; no recorded use on this branch.

## Context

When the user asks for this assessment, inside introspection, or after a restructure, rename, or carry-over. The three run in the order Structure, Semantics, Epistemics.

## Procedure

Run the mechanical checks of cohesion, links, references, templates, lifecycles and file locations, then read what they flag: decide which file owns each piece of content, confirm or drop each finding, and triage every finding.

1. Skill: `praxis-assess-structure` (a structural assessment of `.praxis/` and the projects)

## Conditions for Revision

Its skill or scripts change how they run, or an assessment misses a defect of its kind that a later run finds.

## Evidence Notes

None yet: taken from the workspace's Pattern, without its evidence.

## Confidence Alignment

Correlated confidence levels:
- none known

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
