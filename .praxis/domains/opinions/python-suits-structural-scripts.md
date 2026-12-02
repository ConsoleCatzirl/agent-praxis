# Opinion: Python Suits Structural Scripts

Opinion created: 2026-12-01T15:33:59-08:00
Opinion modified: 2026-12-01T15:33:59-08:00

Status: Proposed

Confidence: Low

## Statement

A script that needs data structures is better written in Python, with the standard library first; `numpy` or `pandas` is for the advanced cases, where arrays or tables are the data, and not for ordinary lists, dictionaries and files.

## Basis

Principle: Least Sufficient Complexity: Python is the least powerful tool that gives a script data structures without the cost of a larger program, and the scripts of this factory are Python programs that use the standard library alone (a search of the scripts for `numpy` and `pandas` finds none). The preference is the guidance that the factory README gives for the Structural level.

## Bounds

A task that a lower level can do (a `sed` file, a shell pipeline) does not need Python. A task that needs judgement is Qualitative and belongs in a skill. A project whose scripts must run where Python is not installed.

## Conditions for Revision

A project finds a language other than Python gives its scripts better data structures, tests or libraries, or `numpy` and `pandas` prove needed for most scripts and not only for the advanced ones.

## Domain Alignment

Reinforcing:
- Principle: Least Sufficient Complexity
- Value: Maintainability

Ambiguous:
- none known

Contradictory:
- none known
