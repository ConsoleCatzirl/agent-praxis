# Pattern: Review Code

Pattern created: 2026-12-02T12:40:21-08:00
Pattern modified: 2026-12-02T12:40:21-08:00

Status: Hypothesized

Confidence: Low

## Description

Review the code a project owns: count it, run every automated check and the tests, read the code that matters by hand, verify each finding, and grade and triage it, saying what was not read.

## Origin

Praxis Template.

## Context

A review of the project's own code on the owner's request, or after a run that changed several scripts. It is not a review of a change before it is merged, and it does not change the code it reviews.

## Procedure

1. Fix the scope and the depth, and say what will not be reviewed.
2. Count the code: its files, its lines, and its tests.
3. Run every automated check that exists and record its counts.
4. Run the tests and compare each description of a program with its code.
5. Read by hand the code that runs most often and the largest code, against its stated purpose.
6. Verify each finding by a read or a command before reporting it.
7. Grade each finding by its strength and triage it by what should be done.
8. Report what is wrong or unsure first, and what was not reviewed.

## Implementing Skills

- praxis-review-code: a review of the factory's scripts

## Conditions for Revision

A review finds a kind of defect that no step could find, or most uses run the steps in another order.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Assess Structure
- Pattern: Self-Reflect

## Domain Alignment

Reinforcing:
- Practice: Ground Each Premise in a Read or a Trial, Not Memory
- Practice: Verify Generated Output Before Committing
- Value: Reliability
- Rule: Every Pattern MUST Be Implemented by at Least One Skill

Ambiguous:
- none known

Contradictory:
- none known
