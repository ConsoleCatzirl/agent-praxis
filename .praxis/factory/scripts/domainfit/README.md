# Script: domainfit

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Regex

## Purpose

List domain items whose name or main text lacks their domain's markers (a rule without MUST or SHOULD, a belief that prescribes, a principle named as an imperative, a restated paragraph), as candidates for the epistemic assessment.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/domainfit/domainfit.py [--root ROOT]`. Line-level regular expressions only. Prints `file: marker` lines and `Candidates: N`; always exits 0, since a candidate is not a defect until `praxis-assess-epistemics` step 2 judges it. Read only.

## Files

- `domainfit.py`: the script
- `test_domainfit.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/domainfit/test_domainfit.py` (well-marked items give no candidates; a rule without MUST, a prescribing belief, a practice named by a noun, a principle named by a verb, an undated environment item, and a restated paragraph are each listed).

## Conditions for Revision

The script is superseded, its output is wrong or misleading, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Practice: Use Plain Language and Defined Terms
- Principle: Synthesis of Contradictions

Ambiguous:
- none known

Contradictory:
- none known
