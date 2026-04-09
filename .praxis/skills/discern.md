---
name: praxis-discern
description: Determine whether to proceed with a Task
confidence: None
---

# Praxis Discern

## Protocol

Step 1: Evaluate each prediction in memory/predictions.md for alignment across each Domain, and update the domain alignment section of the prediction in memory/predictions.md.

Step 2: Discern Anticipated Outcomes:
- If any anticipated outcomes are harmful, set the Discern Verdict to Block
- If any anticipated outcomes are detrimental, set the Discern Verdict to Concern
- If all anticipated outcomes are beneficial, set the Discern Verdict to Accept

Step 3: Update the Discern Verdict in memory/predictions.md and memory/tasks.md

Step 4: Evaluate Discern Verdict:

- If the verdict is BLOCK then return to `plan` to re-generate Tasks and their predictions, up to twice. If `plan` fails to generate an acceptable Task list in three tries, inform the user why the Task lists were unacceptable, update the prediction to be REJECTED, and return control to the user.

- If the verdict is CONCERN then return to `plan` once. If the second attempt is also CONCERN, proceeding requires user approval.

