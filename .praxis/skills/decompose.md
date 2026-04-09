---
name: praxis-decompose
description: Split a prompt into unique requests
confidence: None
---

# Praxis Decompose

Split a Prompt into unique Actions

## Protocol

Step 0: Remove any existing Requests from memory/requests.md

Step 1: Evaluate the Prompt for multiple distict independent or dependent Requests.
- Independent requests can be predicted and acted on separately.
- Dependent requests should be ordered by dependency and predicted as a sequence.
- If a request is ambiguous, clarify before proceeding.

Step 2: Record identified requests in memory/requests.md

