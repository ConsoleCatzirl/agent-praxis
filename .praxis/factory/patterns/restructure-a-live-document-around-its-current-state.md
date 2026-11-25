# Pattern: Restructure a Live Document Around Its Current State

Pattern created: 2026-11-24T19:09:56-08:00
Pattern modified: 2026-11-24T19:09:56-08:00

Status: Hypothesized

Confidence: Low

## Description

Rewrite a live document that has grown by appended, dated entries into one organized by subject and stating only what holds now: inventory it by script item by item before the Plan is reviewed, give every item a home, give each fact one home, replace superseded statements, carry the removed logs verbatim in the commit message, and fix every inbound link. Check by script that each item's phrase is in its home and each logged line is in the commit message (`--cleanup=verbatim`), then compare a random sample by hand, because the script cannot see a partial drop.

## Origin

Taken from the workspace's Pattern of the same name, without its run evidence; no recorded use on this branch.

## Context

When a live summary file reads as a history: dated sections, contradictions between an early and a later section, and the same fact stated in several places.

## Procedure

Inventory every item of a document that grew by dated entries; give each item one home (the rewritten document, a linked file, or the commit message); rewrite the document by subject, stating only what holds now; check that every item is in its home; fix the links into it; commit with the log.

1. Skill: `praxis-restructure-a-live-document` (a live document to reorganize by subject)

## Conditions for Revision

A decision or fact is lost in the rewrite (in neither the new file nor the commit message), an inbound link breaks, or the owner finds the subject order wrong.

## Evidence Notes

None yet: taken from the workspace's Pattern, without its evidence.

## Confidence Alignment

Correlated confidence levels:
- none known

## Domain Alignment

Reinforcing:
- Value: Transparency

Ambiguous:
- none known

Contradictory:
- none known
