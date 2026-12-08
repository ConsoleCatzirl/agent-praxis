---
name: praxis-review-code
description: Review the code of the factory's scripts: count it, run the automated checks and the tests, read the key code by hand, verify each finding, and grade and triage it.
confidence: Low
complexity: Qualitative
implements:
  - Review Code
---

# Skill: Praxis Review Code

## Origin
Praxis Template

## Purpose

Review the code of the factory's scripts: count it, run the automated checks and the tests, read the key code by hand, verify each finding, and grade and triage it.

## When to Use

When the owner asks for a review of code, or for a self review that includes code; after a run that changed several scripts and the owner wants them read again.

## How it Works

The skill fixes the scope and the depth, counts the code by command, runs the automated checks and the tests, reads the code that matters by hand, verifies every finding, and grades and triages each one, so that the report says what is wrong, how sure it is, and what was not read.

## Requirements

The code under review is in the repository, `python3` runs, and the script [.praxis/factory/scripts/codecheck/codecheck.py](../../scripts/codecheck/codecheck.py) exists.

## Inputs

- The scope: the code to review, by default the scripts under [.praxis/factory/scripts/](../../scripts/README.md).
- The depth: what is checked by automated means for all of it and what is read by hand.
- The findings of an earlier review, if there is one, as a baseline for what is new or fixed.

## Procedure

1. Read the Task's scope and depth and write them down: which code, what is checked by automated means, what is read by hand, and what is not reviewed.
2. Count the code by command and keep the commands: the script directories, the Python files, the lines outside the tests and in them, and the test files.
3. Run the script [.praxis/factory/scripts/codecheck/codecheck.py](../../scripts/codecheck/codecheck.py) over the whole scope with `python3 -I`, save its output to a file, and record its `Files`, `Counts`, and `Findings` lines.
4. Run the tests of every script with [.praxis/factory/scripts/tests/tests.py](../../scripts/tests/tests.py) and read each failure; name a test that fails for a cause outside the code under review.
5. Read by hand the scripts the Flow runs every run (the ones the `praxis-flow-*` skills name) and the largest by lines, each against its README's Interface and the domain items it carries out, and look for:
   - a wrong result or a crash on an input the README allows, and an exit status that a pipe or a `|| true` hides;
   - a text encoding or locale assumption, a working directory assumed, and a side effect the README does not name;
   - code written out again in several files, and a README that says what the code does not do;
   - a cost that grows with the history, such as a `git log` per file or per commit.
6. Verify each finding before it is reported: a count by a second command, a line by reading it, an automated finding by opening the file at its line; mark a finding that could not be verified.
7. Grade each finding Weak, Moderate, or Strong, with its evidence (a path and a line, or the command) and the domain item or README it bears on; a single observation is Weak.
8. Triage each finding as Write now (a certain defect whose fix is a change to a script, a skill, or a record), For the owner (a design or domain decision), or Report only.
9. Report what is wrong or unsure first, the counts read, and what was not reviewed by hand and why.

## Output

A list of findings, each with its evidence, strength, and triage; the counts read by command; the output of the checks and the tests; and a statement of what was not reviewed by hand.

## Success Criteria

Every count was read by command, every finding was verified, graded, and triaged, what was not read by hand is stated, and the review changed no file of the code under review.

## Domain Alignment

Aligned
- Practice: Ground Each Premise in a Read or a Trial, Not Memory
- Practice: Verify Generated Output Before Committing
- Value: Reliability

Unaligned
- none known

## Related Skills

- praxis-assess-structure
- praxis-assess-semantics
- praxis-assess-epistemics
- praxis-flow-self-review

## Troubleshooting

None yet.

## Notes

None yet.
