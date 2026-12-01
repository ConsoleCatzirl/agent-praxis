---
name: praxis-propagate-a-rule
description: Change a rule that is stated outside the domains (in a lifecycle, a factory README, a skill, a template or a `CLAUDE.md`) and make every live document say it the same way, once defined and elsewhere pointed to. Use when the owner changes such a rule, or a Plan step names Pattern "Propagate a Rule Through Documents" for one.
confidence: Low
complexity: Qualitative
implements:
  - Propagate a Rule Through Documents
---

# Skill: praxis-propagate-a-rule

## Origin
Praxis Template

## Purpose
Keep a rule that lives in the Flow's own documents consistent everywhere it is stated, so no document goes on saying the old rule.

## When to Use
When a rule stated in [.praxis/lifecycles/](../../../lifecycles/), [.praxis/templates/](../../../templates/), a factory README, a skill, `CLAUDE.md`, [.praxis/README.md](../../../README.md), [.praxis/glossary.md](../../../glossary.md) or the project `CLAUDE.md` changes. For a rule that is a domain item, use that domain's `praxis-refine-*` skill.

## How it Works
It names the one document that defines the rule, changes it there, finds every other statement of the rule by search, and makes each a one-line statement or a pointer to the definition.

## Requirements
- The change and who decided it (the owner's words, or the Plan that decided it).

## Inputs
The rule's old wording, its new wording, and the document that will define it.

## Procedure
1. Write the change in one sentence with who decided it and the date; this sentence goes into the defining document.
2. Choose the defining document: the lifecycle for a stage or threshold rule ([.praxis/lifecycles/](../../../lifecycles/)), the template for a format rule ([.praxis/templates/](../../../templates/)), the product type's README for a factory rule (`.praxis/factory/<type>s/README.md`). Edit it with exact text.
3. Search every live document for the old wording and its neighbours (`grep -rn` over `.praxis/` without `state/`, `.claude/`, and the project `CLAUDE.md`), with at least two phrasings of the rule; list each hit.
4. For each hit, replace the statement by exact text: one line that states the new rule and points to the defining document, or the pointer alone. Leave records of the past (tracking evidence, Outcomes, git history) as they are.
5. Search again with the same phrasings; every remaining hit agrees with the new rule or is a record of the past.
6. Walk one real case through the changed text (an item the rule now treats differently) and check each document gives the same answer.
7. Run `python3 -I .praxis/factory/scripts/checks/checks.py`; fix any finding the change caused.
8. Commit `.praxis` by path as one logical change, naming the rule and who decided it; commit a changed project `CLAUDE.md` in the project repository, by path, as one logical change.
9. If a step fails (a document that cannot be made consistent, a check that stays red), stop, leave the edits uncommitted, and record what remains in the Outcome.

## Output
The rule defined once and stated consistently in every live document; one `.praxis` commit and, when the project `CLAUDE.md` changed, one project commit.

## Success Criteria
- The second search finds no live document stating the old rule.
- The walked case gets the same answer from every document.
- `checks.py` reports no new finding.

## Domain Alignment

Aligned
- Practice: Cross-Check Paired Documents After Substantial or Accumulated Changes
- Practice: Walk a Case Through a Changed Rule Before Calling It Done

Unaligned
- none known

## Related Skills

- praxis-refine-rule
- praxis-refine-skill

## Troubleshooting

### Issue: The rule has no single home

Identifying:
Two documents define it at the same level of detail.

Solution:
Make the one that governs the items it applies to the definition (a lifecycle over a README), and reduce the other to a pointer.

## Notes

None yet.
