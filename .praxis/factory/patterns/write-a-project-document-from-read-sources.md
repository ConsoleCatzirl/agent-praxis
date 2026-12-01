# Pattern: Write a Project Document From Read Sources

Pattern created: 2026-11-24T12:45:19-08:00
Pattern modified: 2026-11-24T12:45:19-08:00

Status: Hypothesized

Confidence: Low

## Description

Write a document that describes, explains, or compares parts of a repository (an overview of its design, a list of its branches, a comparison of its variants, a list of gaps and proposed changes) from sources read during the run, and check each statement it makes against its source before it is committed.

## Origin

Praxis Template.

## Context

When a Task asks for a new prose document about the repository, its branches, or its parts, and the facts it must state can be read from files, git, or commands.

## Procedure

Read the sources and write down each fact with where it came from; outline the document from those facts and the Task's criteria; write it in plain language, pointing to a source for detail instead of copying it, and marking as unknown what no source gave; then check every name, count, path, and list in it by running the command that produces it again, fix mismatches in the document, and commit it as one logical change.

## Implementing Skills

- praxis-write-a-project-document: a document about a repository written from files and git

## Conditions for Revision

A document written this way is later found to state something no source gave, a checked count or name proves wrong, or the owner finds the sections do not meet the Task's criteria.

## Evidence Notes

None yet.

## Confidence Alignment

Correlated confidence levels:
- Pattern: Restructure a Live Document Around Its Current State

## Domain Alignment

Reinforcing:
- none known

Ambiguous:
- none known

Contradictory:
- none known
