# Opinion: Sed Files and Shell Suit Regex and Mechanical Scripts

Opinion created: 2026-12-01T15:33:59-08:00
Opinion modified: 2026-12-01T15:33:59-08:00

Status: Proposed

Confidence: Low

## Statement

For a script at the Regex level that is more than a simple substitution, a `sed` script in a `.sed` file, combined with `grep -E`, `find`, `head`, `tail`, `cut`, `sort` and `tr`, is better than a program; Python can consume a `.sed` file with `pythonsed`. At the Mechanical level, a shell script with compound conditional statements, process substitution and process redirection is better; a Python script or library is the alternative where the result is to be consumed by a Structural Python script. Perl or Raku is to be used with extreme caution, for complex cases only, since the grammar of both has ambiguous statements.

## Basis

Principle: Least Sufficient Complexity: the tool that does the job with the least power is easier to read and to rerun. The preference is the guidance that the factory README gives for these two levels.

## Bounds

A pattern that needs a stack to read (a nested structure, a Markdown table of contents, a conflict block) is Structural, not Regex. A shell script that grows data structures, or whose tests need them, moves to a Structural Python script. An environment without `sed` or a POSIX shell.

## Conditions for Revision

Scripts at these levels prove harder to maintain or to test than their Python equivalents, or the shell and `sed` tools differ between the systems the project runs on so that the scripts fail on one of them.

## Domain Alignment

Reinforcing:
- Principle: Least Sufficient Complexity
- Value: Simplicity

Ambiguous:
- Value: Maintainability

Contradictory:
- none known
