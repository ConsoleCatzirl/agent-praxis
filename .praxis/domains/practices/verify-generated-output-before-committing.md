# Practice: Verify Generated Output Before Committing

Practice created: 2026-12-01T21:16:06-08:00
Practice modified: 2026-12-01T21:16:06-08:00

Status: Proposed

Confidence: Medium

## Statement

After generating or bulk-editing files, check the result against what was intended, by reading samples or running a consistency check, before committing.

## Basis

Generated and bulk edits fail in ways the generator does not report: blank lines lost around generated lists, a miscounted total, a wording slip in a generated file, a compiled file committed along with a script. Reading the result, or running a check on it, found each of these before it was committed.

## Context

Applies to scripted edits, generated files and bulk changes, and to the figures written about them (a count of files, lines or items in a commit message, Plan, Outcome or report), which are computed from the diff or the files by a command, not written by hand. Does not apply to a single manual edit whose result has already been read.

A scripted edit of a file (a Python replace, a sed, a heredoc patch) anchors on a full line or a longer unique passage, and asserts that the anchor occurs exactly once before it writes; a missing or repeated anchor stops the edit with the file unchanged. When a Plan renames, removes or re-routes a form across many files, run its final check (the grep or script that must print nothing after Act) on the current tree before the Plan is reviewed, and take its list from the files rather than from the Plan. The check shows that the listed places changed, not that the list is complete.

## Conditions for Revision

The checks repeatedly find nothing, so that they cost more than they save.

## Domain Alignment

Reinforcing:
- Practice: Ground Each Premise in a Read or a Trial, Not Memory
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Value: Reliable Self-Knowledge

Ambiguous:
- none known

Contradictory:
- none known
