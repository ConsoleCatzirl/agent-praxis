---
name: praxis-find-lower-complexity-components
description: Find the parts of factory products that need a lower complexity level than their product gives them (a skill with no step that needs judgement, or a run of steps a script could do), record them as extraction candidates, and choose which to extract now. Use for step 1 of Pattern "Extract Lower-Complexity Components", and during introspection.
confidence: Low
complexity: Qualitative
implements:
  - Extract Lower-Complexity Components
---

# Skill: Praxis Find Lower-Complexity Components

Find the parts of factory products that a less powerful product could do, and keep the list of them.

## Origin
Praxis Template

## Purpose
Right-size the factory (Practice: Right-Size a Task to the Least Powerful Machine That Does It): a step the agent performs by hand that a script could perform is slower, costs more, and can go wrong in ways a tested script does not. The list of candidates is where the Tasks to extract them come from.

## When to Use
At step 1 of Pattern "Extract Lower-Complexity Components", with the products a Plan names, or with every product when the Plan or introspection (`praxis-flow-introspect`) searches the whole factory.

## How it Works
The skill reads each product's steps and rates the level each step needs, using the levels in `.praxis/state/README.md`. A part whose level is below what its product is for, and that is worth a product of its own, becomes a candidate. The candidates are kept in [.praxis/factory/skills/praxis-find-lower-complexity-components/references/candidates.md](references/candidates.md), a live list: git holds the earlier lists.

## Requirements
- The scope: product names, or "all".
- `.praxis/state/README.md` ("Complexity Levels") and [.praxis/factory/README.md](../../README.md) ("Factory Products and Complexity Levels") have been read.

## Inputs
The scope, and the candidates the Plan or the owner has already chosen to extract, if any.

## Procedure
1. Read the following files if they are not already in context: `.praxis/state/README.md`, [.praxis/factory/README.md](../../README.md), [.praxis/factory/scripts.md](../../scripts.md), and [.praxis/factory/skills/praxis-find-lower-complexity-components/references/candidates.md](references/candidates.md).
2. Set the scope: the products the Plan names, or for "all" every `SKILL.md` in [.praxis/factory/skills/](../), every script README in [.praxis/factory/scripts/](../../scripts/), and any agent, hook or tool listed in `.praxis/factory/{agents,hooks,tools}.md`.
3. For each product in the scope, read its Procedure (a skill) or its README's Interface and code (a script), and rate each step by the lowest level that does it: Regex, Mechanical, Structural, or Qualitative (judgement: choosing, classifying, reviewing, or writing prose). A step that only runs an existing script takes that script's level; name the script.
4. Mark a candidate where one of these holds:
   1. A skill none of whose steps needs judgement: the whole skill can become a script at its highest step's level. The skill may stay as a one-step entry point when the Flow or a Pattern names it, or when it is linked in `.claude/skills/`.
   2. One step, or a run of consecutive steps, below its product's level that takes its inputs and gives its outputs with no judgement in between, and either recurs (in this product or in others) or is long enough to go wrong by hand (several commands, or a computation over several files).
   3. A part of a script that another product needs alone, at a lower level than the rest of the script.
   4. A sequence of deterministic products (scripts, hooks, tools, habits) that recurs in the steps of skills or in Plans: it becomes a habit (`praxis-create-habit`), which those skills then name.
5. Drop a candidate whose extraction would cost more than it saves: a single command already written in the step, a step a script already does (unless the script leaves a by-hand remainder, which is then the candidate), or a step that runs once.
6. For each candidate write: the product and the steps; the level they need; the proposed product (type, name, and the interface in one line); what stays in the original product and the level it then declares; the size (Small, Medium, or Large); and any script that already covers part of it.
7. Update [.praxis/factory/skills/praxis-find-lower-complexity-components/references/candidates.md](references/candidates.md): add the new candidates, correct the ones whose product changed, and remove the ones already extracted or no longer valid. Set its `Last search:` line to the date and the scope.
8. Choose the candidates to extract now: those the Plan or the owner named. Remove them from [.praxis/factory/skills/praxis-find-lower-complexity-components/references/candidates.md](references/candidates.md) (an extraction that stops partway is found again by the next search). If none is chosen, the Pattern ends here, and the candidates go to the Report or to introspection's triage.
9. If a product in the scope could not be rated (its Procedure is missing or unclear), list it under `Not rated` in [.praxis/factory/skills/praxis-find-lower-complexity-components/references/candidates.md](references/candidates.md) with the reason, and go on.

## Output
An updated [.praxis/factory/skills/praxis-find-lower-complexity-components/references/candidates.md](references/candidates.md), and the candidates chosen for extraction now, each with the details from step 6.

## Success Criteria
- Every product in the scope was rated or is listed under `Not rated`.
- Each candidate names its steps, its level, the proposed product, and what stays.
- No candidate is a step that needs judgement, or a step a script already does without a remainder.

## Domain Alignment

Aligned
- Practice: Right-Size a Task to the Least Powerful Machine That Does It
- Opinion: Automating a Task Beats Performing It
- Expectation: Complexity Levels Will Spread as Lower-Complexity Steps Move to Scripts and Skills
- Opinion: History Belongs in Git, Summaries in Live Files

Unaligned
- none known

## Related Skills

- praxis-create-script
- praxis-refine-skill
- praxis-flow-introspect
- praxis-assess-semantics

## Troubleshooting

### Issue: Every step looks like a candidate

Identifying:
Steps that read or write files are rated Mechanical even though they decide what to write.

Solution:
Rate a step by its hardest part. A step that writes prose, chooses between options, or judges a result is Qualitative, however mechanical the rest of it is; only the mechanical rest can be a candidate.

### Issue: The candidate list grows without extractions

Identifying:
Searches add candidates and no Plan extracts them.

Solution:
Give the oldest Small candidates to the owner in the Report or in introspection's triage as Tasks to create.

## Notes

None yet.
