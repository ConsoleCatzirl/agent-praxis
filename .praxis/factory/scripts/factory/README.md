# Script: factory

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Create, touch, rename, remove and write evidence for a factory product, the same way every time, so that the skills for creating and refining products do their by-hand steps (files from the template, timestamps, the list entry, the tracking row, references) with a command.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/factory/factory.py [--root ROOT] [--dry-run] COMMAND ...`
- `create TYPE NAME --purpose TEXT --complexity LEVEL [--origin TEXT] [--description TEXT]`: scaffold a skill, script, agent, habit, hook or tool from its template (timestamps from the clock, Unstable, Low, sections with the purpose and origin and "To be written." elsewhere; a skill's references README; an agent's definition stub), list it and track it through `add-item`. Refuses an existing, listed or tracked name and a complexity that is not a level.
- `touch TYPE NAME`: set the modified timestamp of the README (or Pattern). `rename TYPE OLD NEW`: move the files, the list entry and the row, set the skill's `name` and the README's title, and rewrite the name in the live text files outside `state/` and the tracking history; refuses an installed product and an existing NEW.
- `remove TYPE NAME [--force]`: delete the files, the list entry and the row; refuses while another live file names the product (listed) unless forced, and an installed product. `evidence TYPE NAME TEXT`: add a dated evidence line to the README (before Conditions for Revision), a skill's Notes or a Pattern's Evidence Notes. `promote.py --evidence` calls it.
- `install TYPE NAME` and `uninstall TYPE NAME` (a skill or an agent): move the files with `install.py`, point a skill's list entry at the installed files and write the row's `install` column. `register TYPE NAME` and `unregister TYPE NAME` (a hook or a tool): merge the README's `## Registration` json block into `.claude/settings.json` (a hook under `hooks.<event>`, a tool under `mcpServers`) or take it out, leaving the rest of the file, and write the row's `install` column; a registered product is not removed or renamed until it is unregistered. `--dry-run` writes nothing. It never commits and never runs git; the commit is the stage's.

## Files

- `factory.py`: the script
- `test_factory.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/factory/test_factory.py` (on a scratch copy of `.praxis` and the installed skills: each of the six types created passes `hygiene` and `tmplcheck` with 0 findings, is listed and tracked, and a second create refuses; refusals and `--dry-run` write nothing; touch and evidence; install and uninstall of an agent and a skill (the symlink, the row, the list entry); register and unregister of a hook and a tool in a settings file that holds other entries (only its own go); rename of a script and a skill moves the files, the entry, the row and the references and an installed skill is refused; remove refuses while named, then deletes the files, entry and row, and `--force` goes past a reference).

## Conditions for Revision

A product type is added or its files, list or table change shape; the scaffold needs a section the templates do not give; a reference rewrite changes a file that it should not.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles
- Practice: Right-Size a Task to the Least Powerful Machine That Does It

Ambiguous:
- none known

Contradictory:
- none known
