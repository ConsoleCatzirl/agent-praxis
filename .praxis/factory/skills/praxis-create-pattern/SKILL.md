---
name: praxis-create-pattern
description: Create a new pattern in `.praxis/factory/patterns/` from its template, set its starting stage and confidence, align it with existing items, list it, and commit it. Use when a pattern is to be added to the Factory (`.praxis/factory/patterns/`).
confidence: Low
complexity: Qualitative
implements:
  - Create a Praxis Component
  - Track Confidence
---

# Skill: Praxis Create Pattern

Create a new pattern (a general procedure for a kind of Task, written in lists, tables, and diagrams) in the Factory ([.praxis/factory/patterns/](../../patterns/)).

## Origin
Praxis Template

## Purpose
Add a pattern so that its file, its list entry, its alignment, and its confidence row agree, and so that it starts at the confidence and stage its origin supports.

## When to Use
When the user asks for a pattern, or a Flow stage (usually `praxis-flow-learn`, `praxis-flow-introspect` or `praxis-flow-self-review`) proposes one. Not for changing or removing an existing pattern; use `praxis-refine-pattern`.

## How it Works
The skill checks that the name is new, picks the starting stage and confidence from the evidenced lifecycle's entry paths, writes the item from [.praxis/templates/pattern-template.md](../../../templates/pattern-template.md), aligns it with the domain items and factory products that already exist, and records it in the list and the confidence table. It then commits the result as one logical change.

## Requirements
- No consent is needed: a Pattern is a factory product, not a domain item. `praxis-flow-plan` may create one for a Plan.
- A name and content for the pattern.
- [.praxis/templates/pattern-template.md](../../../templates/pattern-template.md), [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md), and [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md) exist.

## Inputs
A short name (the file name is `${item-name}.md`, lowercase and hyphenated), the content of the pattern, and its origin: a direct user statement, an indirect user statement, or the agent's own inference.

## Procedure
1. Read the following files if they are not already in context: [.praxis/factory/README.md](../../README.md), [.praxis/factory/patterns/README.md](../../patterns/README.md), [.praxis/factory/patterns.md](../../patterns.md), [.praxis/templates/pattern-template.md](../../../templates/pattern-template.md), [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md), and [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md).
2. Check that the name is not already in [.praxis/factory/patterns.md](../../patterns.md). If it is, stop and use `praxis-refine-pattern` instead of adding a second item.
3. Check the evidence: a Pattern needs a first occurrence or a Plan that uses it; several uses in one run count as one piece of evidence.
4. Choose the starting lifecycle stage and confidence (stages: Hypothesized, Evidenced, Established, Challenged, Debunked):
   - **Hypothesized at Low** when the agent originates the item from a first observation or inference.
   - **Hypothesized at Medium** when the user states it directly.
   - Never start above Hypothesized: Evidenced and Established need independent supporting observations.
5. Create `.praxis/factory/patterns/${item-name}.md` from the template (or run `python3 -I .praxis/factory/scripts/add-item/add-item.py ITEM.json`, which does this step and steps 7 and 8 after checking sections, stage, confidence, and alignment; see its docstring for the JSON). Set both timestamps with `date -Iseconds` (ISO-8601 with seconds and timezone), the Status to the stage and the Confidence to the level from step 4. Fill every section, in the template's order and with the template's headings:
   - **Description**: a detailed description of what the pattern does.
   - **Origin**: what led to creating the pattern (the Task, Plan, or runs where the sequence occurred).
   - **Context**: where the pattern occurs and should be used.
   - **Procedure**: a general procedure, primarily ordered lists, unordered lists, tables, and diagrams, with minimal prose only where flow control cannot otherwise be expressed (under 25% of the sentences; `tmplcheck.py` checks it with `--procedure-kinds skill,habit,pattern`): what is done, in general, in this kind of situation, and in what order. No paths and no product names; a Pattern has no complexity level.
   - **Implementing Skills**: at least one skill that implements the Pattern, with the situation each is for (Rule: Every Pattern MUST Be Implemented by at Least One Skill). Each skill must exist and must name this Pattern in the `implements:` of its frontmatter: add it there (`praxis-refine-skill`), or write a new skill first (`praxis-create-skill`). A deterministic sequence the skill runs is a habit (`praxis-create-habit`).
   - **Conditions for Revision**: what would put it into Challenged.
   - **Evidence Notes**: the independent runs that support it (several uses in one run count once), or a note that there are none yet.
   - **Confidence Alignment**: the patterns whose confidence correlates with this one.
   - **Domain Alignment**: Reinforcing / Ambiguous / Contradictory, each naming existing domain items.
6. Check every item named under Domain Alignment: it must exist in [.praxis/domains/](../../../domains/) or [.praxis/factory/](../../). Read the neighbors in the other domains for tension, and list any tension as Ambiguous or Contradictory (or Unaligned) instead of leaving it out. Do not resolve a contradiction between items by choosing one: record it and propose a dialectical synthesis to the user.
7. Add the pattern to [.praxis/factory/patterns.md](../../patterns.md), keeping the list in alphabetical order, linking to `.praxis/factory/patterns/${item-name}.md`, and replacing the template placeholder line if it is still there.
8. Add a row to [.praxis/tracking/confidence/patterns.csv](../../../tracking/confidence/patterns.csv) with the columns `confidence,lifecycle,details,name`, using the starting confidence and lifecycle stage from step 4 and the file name of the item.
9. Run `python3 -I .praxis/factory/scripts/checks/checks.py`: it must exit 0, with no check above its baseline for the new pattern (complexitycheck reports a Pattern whose Implementing Skills list and the skills' `implements:` lines disagree).
10. Look for other documents that already state or contradict this pattern: `grep -rn -i` for its key words and their neighbors (inflections, synonyms, field names) across `.praxis/` ([.praxis/lifecycles/flow-lifecycle.md](../../../lifecycles/flow-lifecycle.md), `CLAUDE.md`, `README.md`, `glossary.md`, [.praxis/lifecycles/](../../../lifecycles/), [.praxis/templates/](../../../templates/), [.praxis/domains/](../../../domains/), [.praxis/factory/](../../), [.praxis/tracking/](../../../tracking/); leave [.praxis/state/](../../../state/) and git history alone, since they record what was true then). Where another document restates the same idea, say it once in the new pattern and have the other point to it; where one contradicts it, list the contradiction under Domain Alignment instead of editing the other document silently.
11. Commit the item, the list, the confidence table, and any pointer edits as one logical change with `git -C .praxis`, naming the pattern in the commit message.

## Output
A new pattern file in [.praxis/factory/patterns/](../../patterns/), its entry in [.praxis/factory/patterns.md](../../patterns.md), its row in [.praxis/tracking/confidence/patterns.csv](../../../tracking/confidence/patterns.csv), and a commit.

## Success Criteria
- The name appears exactly once in the list and as one file.
- No template section is empty or still holds its bracketed prompt.
- Every Domain Alignment reference resolves to an existing item.
- A search for the pattern's key words finds no document that states it differently without being listed as a contradiction.
- The starting stage and confidence are a legal entry path of [.praxis/lifecycles/evidenced-lifecycle.md](../../../lifecycles/evidenced-lifecycle.md).
- Every step of the Procedure is general and names no path and no product (the implementing skills say how), and `complexitycheck.py` reports no Pattern whose Implementing Skills list and the skills' `implements:` lines disagree.
- Running the skill again for the same name changes nothing.

## Domain Alignment

None recorded yet; the lists are still being populated.

## Related Skills

- praxis-refine-pattern
- praxis-create-skill
- praxis-refine-skill
- praxis-flow-learn
- praxis-flow-introspect
- praxis-promote-evidenced

## Troubleshooting

### Issue: The name is already listed

Identifying:
[.praxis/factory/patterns.md](../../patterns.md) already links to an item with this name.

Solution:
Stop. Use `praxis-refine-pattern` to change the existing item, and tell the user.

### Issue: The new pattern contradicts an existing item

Identifying:
The existing item says the opposite, or would make this pattern impossible to follow.

Solution:
Create the pattern only if the user still wants it, list the contradiction under Domain Alignment, and propose a synthesis to the user. Do not abandon either item on the agent's authority.

### Issue: A template section does not fit

Identifying:
The content has nothing to put under a heading.

Solution:
Do not delete the heading. Write that nothing applies and why, or reconsider whether this is a pattern or belongs in another domain (see [.praxis/domains/README.md](../../../domains/README.md)).

### Issue: A step names a path or a product

Identifying:
A step of the Procedure would name a file path or a factory product, which the Pattern template does not allow ("No paths and no product names: the implementing skills say how").

Solution:
Move the detail into an implementing skill, not into the Pattern. A mechanical step becomes a script (`praxis-create-script`) that the skill's step names; a step that needs judgement or instructions becomes a skill, new (`praxis-create-skill`) or an addition to an existing one (`praxis-refine-skill`). Then write the Pattern's step in general terms, naming none of them.

## Notes

None yet.
