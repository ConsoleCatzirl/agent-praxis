# Rule: Procedures MUST Be Primarily Lists, Tables, and Diagrams

Rule created: 2026-12-02T12:42:43-08:00
Rule modified: 2026-12-02T22:28:49-08:00

Status: Proposed

Confidence: Low

## Description

A Procedure of a skill, a habit, or a Pattern MUST be primarily ordered lists, unordered lists, tables, and diagrams. Prose here is running text outside a list, a table, or a diagram; a Pattern's Procedure being general (it names no path and no product, and no factory product automates it) is not prose, and this Rule applies to it as to every Procedure.

## Protection

A procedure is read one step at a time, by an agent that follows it and by a person who checks it. A list, a table, or a diagram shows the order, the choices, and the flow where prose hides them, and each step can be checked and cited. The owner stated the form on 2026-12-02, widening the earlier convention that a skill's Procedure is one ordered list, which no domain item had stated.

`tmplcheck.py` checks the form, and its README says which kinds of procedure it reads and how it counts sentences; a reviewer reads the part that no script can, that the prose describes flow control that cannot otherwise be expressed.

## Violation

A Procedure with no list, table, or diagram; one whose prose is 25% or more of its sentence count; prose that a list, a table, or a diagram could express; a habit step written as prose (Rule: Every Habit Step MUST Name a Factory Product Other Than a Skill or Agent).

The procedure is slower to follow and to check, its order and choices are easy to misread, and `tmplcheck.py` reports it.

## Exceptions

- A Procedure MAY include prose when it describes flow control that cannot otherwise be expressed in a list, a table, or a diagram, and the prose MUST be less than 25% of the Procedure's sentence count.

## Conditions for Revision

Prose beyond the bound is needed in procedures again and again (the bound is too low), or the lists, tables, and diagrams of a Procedure are read less accurately than the prose they replaced.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Rule: Every Pattern MUST Be Implemented by at Least One Skill (a Pattern's Procedure is general, and this Rule applies to it in the same form as to a skill's; "prose" here means running text outside a list, a table, or a diagram, and "general" there means that it names no path and no product and that no factory product automates it; the synthesis of the pair is the owner's, 2026-12-02)

Ambiguous:
- Rule: Every Habit Step MUST Name a Factory Product Other Than a Skill or Agent

Contradictory:
- none known
