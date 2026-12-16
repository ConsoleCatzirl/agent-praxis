# Habit: Read the Run History

Habit created: 2026-12-16T13:10:00-08:00
Habit modified: 2026-12-16T13:10:00-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Read what happened since a commit: the last introspection's scope and the scores of the forecasts, the recorded runs and their Signals, the owner's prompts and the replies, and the side questions.

## Origin

The sequence that `praxis-flow-introspect` and `praxis-flow-self-review` run, one script after another, to check their reading of the history.

## Procedure

1. Script: [.praxis/factory/scripts/introspection-ledger/introspection-ledger.py](../../scripts/introspection-ledger/introspection-ledger.py) `last`, then `score` (the last introspection's marker, the runs since it, and the scores of the forecasts that need scoring)
2. Script: [.praxis/factory/scripts/flow-signals/flow-signals.py](../../scripts/flow-signals/flow-signals.py) (the recorded runs and their Signals)
3. Script: [.praxis/factory/scripts/conversation/conversation.py](../../scripts/conversation/conversation.py) (the owner's prompts and the replies since `--since`)
4. Script: [.praxis/factory/scripts/btw/btw.py](../../scripts/btw/btw.py) (the side questions since `--since`)

## Interface

Takes `--since <.praxis revision | ISO time>` for the last two steps (the first two read the ledger and every recorded run). Gives each script's output in order; read only, exit 0.

## Tests

Run once as written from this tree (2026-12-16, `python3 -B -I`), each step exit 0: `introspection-ledger last` printed `Last introspection: none; the scope is all history`, and `score` `Scores: no forecast`; `flow-signals` printed `Runs: 0`; `conversation` printed its starting-prompt note, the prompt it found and the count line; `btw` printed `btw: none`.

## Conditions for Revision

A script it names changes its interface or is retired, or the skills that name it stop running the scripts together.

## Domain Alignment

Reinforcing:
- Practice: Ground Each Premise in a Read or a Trial, Not Memory
- Value: Reliable Self-Knowledge

Ambiguous:
- none known

Contradictory:
- none known
