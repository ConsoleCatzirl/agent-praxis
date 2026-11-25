---
name: praxis-interview-owner
description: Put the open questions of a document to the owner in batches of choice prompts, record each answer in the document, and keep its open-question list in step. Use when a document has more open questions than one prompt holds and the answers are the owner's to give.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Interview Owner

Put a document's open questions to the owner as choice prompts, a few at a time, and write each answer into the document before asking the next batch.

## Origin
Taken from the workspace's skill of the same name, without its run evidence; no recorded use on this branch.

## Purpose
Get the owner's answers to many open questions without losing any between prompts and without leading the owner, so that the document holds what the owner said and what is still open.

## When to Use
When a document built from the owner's own account (a design document, a TODO list with a "Decisions needed" section, a list of open spec questions) has more open questions than one prompt holds. Not for one question: ask it with a choice prompt (Practice: Ask Clarifying Questions Frequently).

## How it Works
The skill reads the document's open-question list, groups the questions into batches of at most four, puts each batch to the owner with the choice prompt tool (`AskUserQuestion`), writes the answers into the document, saves, and repeats until the list is empty or the owner stops.

## Requirements
- A document with a list of open questions that the owner can answer.
- The choice prompt tool (`AskUserQuestion`) is available.
- The owner's consent to the interview (the owner asked for it, or accepted it).

## Inputs
The document, and the section or list that holds its open questions.

## Procedure
1. Read the document and list its open questions. Group related questions into batches of at most four, in the order that lets an earlier answer settle a later question.
2. For each question in a batch write a choice prompt: two to four options that are distinct answers, a recommendation first when the agent has one, and "Leave for later" as an option in every question. Do not offer mirrored options ("Same as the previous answer", "Mirror of 4a") unless the owner has already answered a related question in their own words; mark mirrored wording as the agent's candidate.
3. Put the batch to the owner with `AskUserQuestion`. If the owner types an answer of their own, it replaces the options.
4. Write each answer into the document next to its question: the chosen option marked, and the owner's own words quoted exactly where they typed any. A "Leave for later" question stays on the open list.
5. Move each answered question from the open list to the answered list, and save the document before the next prompt, so that no answer is lost between prompts.
6. Repeat steps 2-5 for the next batch until no question is open or the owner stops. If an answer settles or changes a later question, revise that question before it is asked.
7. Tell the owner which questions were answered, which were left for later, and which are still open. Leave the commit to `praxis-flow-record` (the document may be in a project repository).

## Output
The document with each answer recorded and its open-question list in step with them.

## Success Criteria
- Every question put to the owner is either answered in the document or still on the open list, and none is in neither.
- No batch had more than four questions, and every question offered "Leave for later".
- No mirrored option was offered before the owner's own answer to a related question.
- The document was saved after each batch.

## Domain Alignment

Aligned
- Practice: Ask Clarifying Questions Frequently
- Value: Accessibility

Unaligned
- none known

## Related Skills

- praxis-flow-decompose
- praxis-flow-plan

## Troubleshooting

### Issue: The owner finds the batches too long or the options leading

Identifying:
The owner says so, or answers with their own words instead of the options.

Solution:
Shorten the batches, drop the options that lead, and ask the next question as prose.

### Issue: An answer is lost between prompts

Identifying:
The document holds a question as open that the owner answered.

Solution:
Re-read the conversation, write the answer into the document, and save after every batch from then on.
