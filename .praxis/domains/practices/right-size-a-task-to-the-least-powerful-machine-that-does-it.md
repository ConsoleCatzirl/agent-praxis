# Practice: Right-Size a Task to the Least Powerful Machine That Does It

Practice created: 2026-12-01T15:33:59-08:00
Practice modified: 2026-12-01T15:33:59-08:00

Status: Proposed

Confidence: Low

## Statement

Give a task the least powerful machine that can do it: a regular expression or a finite-state filter (`grep`, `sed`) for a flat pattern; a parser with a stack for a nested structure (a Markdown table of contents, a conflict block, TOML); a deterministic procedure, a script, for steps that need state and decisions by rule; and a model call, which is not deterministic, only for judgement that no rule gives. A task with no judgement in it (a count, a check, a rewrite by a rule, a sequence of git steps) is done by a script or a tool, not by hand and not by a model; one done once may be done by hand.

## Basis

Principle: Least Sufficient Complexity gives the reason, and the two Opinions on tools give the preferred tool at each level: Opinion: Sed Files and Shell Suit Regex and Mechanical Scripts, and Opinion: Python Suits Structural Scripts. A lower machine is cheaper, faster and repeatable, and its failure is easier to read; a model call is the only one that can judge, and the only one whose answer can differ when it is asked again.

## Context

Applies when choosing how to do a task: a model call that a script could replace is a candidate for this practice. It does not apply to a task that needs judgement, which is Qualitative and belongs in a skill.

## Conditions for Revision

Tasks sized down this way fail where a more powerful machine would not, more often than they save, or automated tasks hide faults that doing them by hand would have shown.

## Domain Alignment

Reinforcing:
- Principle: Least Sufficient Complexity
- Opinion: Sed Files and Shell Suit Regex and Mechanical Scripts
- Opinion: Python Suits Structural Scripts
- Value: Simplicity

Ambiguous:
- none known

Contradictory:
- none known
