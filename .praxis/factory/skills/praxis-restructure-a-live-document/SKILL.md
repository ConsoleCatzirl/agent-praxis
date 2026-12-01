---
name: praxis-restructure-a-live-document
description: Rewrite a live document that grew by dated entries into one organized by subject and stating what holds now, without losing a decision - the by-hand steps around the `restructure/` scripts (the homes file, the rewrite, the sample comparison, the verbatim commit). Use for each step of Pattern "Restructure a Live Document Around Its Current State".
confidence: Low
complexity: Qualitative
implements:
  - Restructure a Live Document Around Its Current State
---

# Skill: praxis-restructure-a-live-document

## Origin
Praxis Template

## Purpose
Hold the judgement steps of a live-document restructure in a tracked skill, so the Pattern is a list of factory products.

## When to Use
When a Plan runs Pattern "Restructure a Live Document Around Its Current State".

## How it Works
The scripts inventory the document, build the commit-message log and check the placements; this skill gives each item its home, rewrites the document, compares a sample by hand, and commits with the log kept verbatim.

## Requirements
- The document is committed, so the rewrite can be compared with it.
- The Plan's Prediction names the document and its inbound links.

## Inputs
The document's path, and a scratch directory for the inventory, the homes file and the commit message.

## Procedure
1. Run `python3 -I .praxis/factory/scripts/restructure/inventory.py <doc.md> <inventory.tsv>` (one item per line); at Plan, this is the dry run.
2. Write the homes file by hand: a Python file defining `h = {id: (codes, n_phrase, l_path, l_phrase)}` ([.praxis/factory/scripts/restructure/README.md](../../scripts/restructure/README.md), "Interface"). Give every item a home: `N` for the rewritten document, `L` for a linked file, `G` for the commit-message log. Give each fact one home, and send a superseded statement to `G`, with its replacement in `N`.
3. Rewrite the document by subject, stating only what holds now, with the phrases the homes file names.
4. Run `python3 -I .praxis/factory/scripts/restructure/buildlog.py <inventory.tsv> <homes.py> <summary.txt> <commit-msg.txt> <doc.md> [attribution line]`.
5. Run `python3 -I .praxis/factory/scripts/restructure/check.py <inventory.tsv> <homes.py> <commit-msg.txt> <doc.md>`; fix each problem it prints, and repeat until it prints `problems 0`.
6. Compare a random sample of the `N` items with the rewritten document by hand (`shuf -n 15 --random-source=<(yes) <inventory.tsv>`), because the check cannot see a partial drop inside a long item. A drop sends you back to step 3.
7. Fix every inbound link to the document's old sections, and run `python3 -I .praxis/factory/scripts/links/links.py`.
8. Commit with `git commit --cleanup=verbatim -F <commit-msg.txt> -- <paths>`, so the log lines are kept as written.
9. Save `git log -1 --format=%B` to a file and run step 5 over it; if it reports a problem, amend the commit message before anything is pushed.

## Output
The rewritten document, committed with the removed items verbatim in its message.

## Success Criteria
- `check.py` prints `problems 0` against the committed message.
- The hand sample found no partial drop.
- `links.py` reports no broken link into the document.

## Domain Alignment

Aligned
- Opinion: History Belongs in Git, Summaries in Live Files
- Practice: Verify Generated Output Before Committing

Unaligned
- none known

## Related Skills

- praxis-assess-structure

## Troubleshooting

### Issue: An item has no natural home

Identifying:
`check.py` reports an item with no home, and none of `N`, `L` or `G` fits.

Solution:
Send it to `G`: the log keeps it verbatim, and git keeps the history.

## Notes

None yet.
