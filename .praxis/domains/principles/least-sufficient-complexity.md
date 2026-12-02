# Principle: Least Sufficient Complexity

Principle created: 2026-12-01T15:33:59-08:00
Principle modified: 2026-12-01T17:51:57-08:00

Status: Proposed

Confidence: Low

## Description

A task is given the least powerful tool that can do it correctly. The Complexity levels order the tools by power: a glob or `sed` filter for a flat pattern (Regex), a shell script or glue code for a sequence of commands (Mechanical), a program over data structures (Structural), and a model's judgement (Qualitative) only where no rule gives the answer. A part of a product that needs a lower level than its product gives it is moved into a product of its own. The principle was once named "Least Sufficient Power"; its name now follows the Complexity levels, which are what order the tools.

## Protection

A lower level is cheaper, faster and repeatable, its result is the same each time it is run, and its failure is easier to read. A higher level has more ways to be wrong, and a model call is the one tool whose answer can differ when it is asked again, so using it where a rule would do puts a guess where a check could be.

If the principle is not met, work that a script could do is done by hand or by a model, its result cannot be rerun or tested, and a skill stays Qualitative when its steps need no judgement.

It is safeguarded in practice by the Complexity level that every factory product declares, by the highest-level rule for a Plan, and by Pattern: Extract Lower-Complexity Components.

## Violation

A model call or a hand edit for a count, a check, or a rewrite by rule; a program written where one `sed` line or a shell pipeline does; a regular expression stretched over a nested structure that needs a parser; a skill that declares Qualitative with no step that needs judgement.

## Exceptions

A lower tool that cannot do the task correctly: a regular expression cannot read a nested structure, and a shell script is the wrong place for data structures. A task done once, and never again, may be done by hand.

## Conditions for Revision

Tasks sized down this way fail where a more powerful tool would not, more often than they save, or the levels stop telling the tools apart (every product stays Qualitative, or every one is Structural).

## Domain Alignment

Reinforcing:
- Value: Simplicity
- Practice: Right-Size a Task to the Least Powerful Machine That Does It

Ambiguous:
- none known

Contradictory:
- none known
