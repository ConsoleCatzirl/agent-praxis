# Practice: Ground Each Premise in a Read or a Trial, Not Memory

Practice created: 2026-12-01T21:16:06-08:00
Practice modified: 2026-12-01T21:16:06-08:00

Status: Proposed

Confidence: Medium

## Statement

Before a step relies on a premise (the current state of a file, ref or record; what a lifecycle, template or rule says; how git, a tool or the harness behaves; what a script will output; whether a Task's criteria can all hold together), read it from the files or a command, or try it on a copy or in a scratch repository, when it is written, not from memory. A premise that cannot be tried now is split into a mechanical test now and an open test carried to the report. A change to a file or to state is made only if it is not already in the desired state, so that repeating the step is safe. At Plan, name in the Plan each premise taken from knowledge rather than from a read in this session (how a tool, hook or guard behaves; a citation, URL or date; what a rule or standard says; a count; the working directory a command runs from), with the read or trial that grounds it.

## Basis

A step grounded in a read or a trial is safe to repeat, so a retry or a resume after an interruption does not duplicate or corrupt state. Figures and claims about the agent's own work, written from memory, were wrong more often than ones read from the files or computed by a command.

## Context

Applies to edits of files, updates of state, and commits. Does not apply to logs that are append-only by design. It applies to refs too: before rebasing a chain of branches, check which worktrees hold them (`git worktree list`), since a branch checked out in another worktree stops the rebase. It applies to the rules a change must satisfy: before writing a Task criterion or an entry that fixes a status, level or field, read the governing lifecycle or template and not memory. It applies to what the work says about itself: a number in a Task criterion, a status in a Prediction, a claim in an Outcome about what was done.

Before a script or a rule relies on how git behaves in a case (a conflict, a rebase that stops, a setting that is off), try that case in a throwaway repository and read what git does. When a Plan relies on a script or a check (a build, a count, a pattern match, a link check), run it on a copy of the real input before the Plan goes to Predict, and put what the run showed into the Plan or its Prediction. Before a Plan step writes a script's command line, read the script's usage or source in this session.

## Conditions for Revision

Checking before changing repeatedly costs more than the failures it prevents, trials repeatedly agree with what reading already said, or a dry run on a copy hides a defect that only the real input shows.

## Domain Alignment

Reinforcing:
- Practice: Verify Generated Output Before Committing
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Value: Reliable Self-Knowledge

Ambiguous:
- none known

Contradictory:
- none known
