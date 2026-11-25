---
name: praxis-write-a-project-document
description: Write a prose document about a repository (an overview, a list of branches, a design, a to-do list) from sources read in the session, check every statement against its source, and commit it. Use when the owner asks for a document that describes or compares parts of a repository.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Write a Project Document

## Origin
Taken from the workspace's skill of the same name, without its run evidence; no recorded use on this branch.

## Purpose
Produce a document whose statements a reader can trust because each was read from a file, a git object, or a command's output during the run, not recalled.

## When to Use
When a Task asks for a new document that describes, explains, or compares parts of a repository. Not for changing a factory product (use `praxis-refine-*`), not for rewriting a document that grew by dated entries (use `praxis-restructure-a-live-document`), and not for a domain item (use `praxis-create-<domain>`).

## How it Works
The skill reads the sources first, writes down what each source says as a list of facts with where each came from, outlines the document from the facts and the Task's criteria, writes it, then checks each checkable statement (names, counts, paths, branch lists) by command and fixes what does not match before committing.

## Requirements
- A Task with criteria naming the document, its location, and what it must cover.
- Read access to every source, and for another git branch, `git show` and `git ls-tree` so that no checkout changes.
- The repository the document belongs to is known (the workspace repository or a template clone are different repositories).

## Inputs
The Task and its criteria; the sources to read (files, branches, directories).

## Procedure
1. Read the Task's criteria and name the repository and the path the document goes to. If the criteria leave the location or the audience open, take the stated default from the Task's Notes, else ask the owner one question (Practice: Ask Clarifying Questions Frequently).
2. Read the sources, filtering output to what is needed (Practice: Filter Command Output to What Is Needed). For a file, read it; for a branch, use `git ls-tree`, `git show`, and `git log` instead of a checkout. Write each fact down with its source (a path and a line, or the command).
3. Outline the document from the facts and the criteria: one section per criterion, in the order a reader needs. A fact that the sources do not give is marked unknown in the outline, never filled from memory (Practice: Ground Each Premise in a Read or a Trial, Not Memory).
4. Write the document at its path in plain language, defining each term the first time and pointing to `.praxis/glossary.md` for Praxis terms instead of restating them (Practice: Use Plain Language and Defined Terms). Give a file over about 150 lines a table of contents (Practice: Give a Long File a Table of Contents). Do not copy a long passage from a source; point to it.
5. Check the document against its sources: for each name, count, path, and branch in it, run the command that gives it again and compare; a script (`grep`, `git ls-tree`, `test -e`) is better than reading by eye (Practice: Verify Generated Output Before Committing). Fix every mismatch in the document, not in the source, and run the checks again until none fails.
6. Check every link and path in the document resolves from where the document lives, and run the repository's own checks if it has them (for the workspace, the `checks` script of the workspace (not on this branch: do the step by hand) only when `.praxis/` changed).
7. Leave the commit to `praxis-flow-record`, which commits what Act changed in the outer repository by path; name the document's path in the Outcome so Record can find it. If this skill is run outside the Flow, commit the document alone by path with `git add <path>`.
8. If a step fails and cannot be fixed (a source is missing, a command is unavailable), stop, record what was done and what remains in the Outcome, and do not publish an unchecked document as finished.

## Output
One document at the path the Task names, with every checkable statement verified, and a list of anything marked unknown.

## Success Criteria
- Every Task criterion is met by a section of the document.
- Each name, count, path, and branch the document gives matches a rerun of the command that produced it.
- Nothing is stated that no source gave, and what could not be established is marked unknown.
- No file other than the document changed, unless the Task said so.

## Domain Alignment

Aligned
- Practice: Ground Each Premise in a Read or a Trial, Not Memory
- Practice: Verify Generated Output Before Committing
- Practice: Use Plain Language and Defined Terms
- Principle: Evidence-Gated Change

Unaligned
- none known

## Related Skills

- praxis-restructure-a-live-document
- praxis-assess-structure
- praxis-flow-record

## Troubleshooting

### Issue: A source cannot be read from another branch

Identifying:
`git show` or `git ls-tree` fails for the branch name.

Solution:
Name the remote ref (`origin/<branch>`) with `git branch -a` first; do not check the branch out.

### Issue: The document grows past what a reader would read

Identifying:
More than about 300 lines for an overview.

Solution:
Point to the source for detail and keep the document to what it adds: the relations and the reasons.
