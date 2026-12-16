# Script: conversation

Script created: 2026-12-16T12:15:00-08:00
Script modified: 2026-12-16T12:15:00-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Give `praxis-flow-learn` (and `praxis-flow-introspect`) the conversation of a run to review: what the user said, in full, and what the agent replied, from the prompt that led to the run's first Tasks.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/conversation/conversation.py [--since <.praxis revision | ISO time>] [--project PATH] [--max-reply N] [--no-replies]`.
- `--since` is normally the run's Decompose commit (its first commit after the previous `Clear state` commit; since 2026-11-19 the state is cleared at the end of a run, so the `Clear state` commit before a run is the previous run's end and comes before its prompt; before that date `--since` was the run's own `Clear state` commit). The script starts at the last prompt in the project's prompt history at or before that time, because the commit is made after the prompt arrives. With no `--since` it prints everything recorded.
- Prints `PROMPT <time> <session>` and `REPLY <time> <session>` blocks in time order. Prompts are in full (`/btw` questions and queued mid-run messages are in the prompt history and appear as prompts). Replies are the agent's text blocks, truncated to `--max-reply` characters (default 300); thinking, tool calls and tool results are skipped.
- Read only. Fails soft: a missing history file or transcript directory is said, the rest is still printed, and the exit status is 0.

Limits:
Both files belong to Claude Code, not the project, and their formats may change (this reads `history.jsonl`: `display`, `timestamp`, `project`, `sessionId`; and `projects/<path with / as ->/*.jsonl`: entries of type `assistant` with `message.content` text blocks). Replies are truncated and are not a full record. Quote only what the review needs into `.praxis/state/`, nothing else of the files.

## Files

- `conversation.py`

## Tests

No test file. Smoke run from this tree (2026-12-16): `python3 -B -I .praxis/factory/scripts/conversation/conversation.py --since 2026-12-16T00:00:00 --no-replies` printed the starting-prompt note, the prompt it found, and the count line, and exited 0; with no session transcripts for the project it said so and omitted replies.

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
