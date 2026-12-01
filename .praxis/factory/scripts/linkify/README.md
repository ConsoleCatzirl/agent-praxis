# Script: linkify

Script created: 2026-12-01T00:29:27-08:00
Script modified: 2026-12-01T00:29:27-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Turn each backticked reference to a file or directory of `.praxis/` into a Markdown link whose text is the full `.praxis/` path and whose target resolves from the file that holds it, so that a reference is a valid link wherever the file is read.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/linkify/linkify.py [--project PROJECT] [--write] PATH...`
- PATH is a Markdown file, or a directory searched for `*.md` files; a symlink to a directory is not followed, so an installed skill is read once, where its files are. Without `--write` it prints `file:line: <old> -> <link>` for each reference it would change; with it, it changes the files. It prints `Linked: N in M files` and exits 0.
- A backticked span is a reference when it has no space or placeholder (`<`, `>`, `${`, `*`, `[`, `:`), starts with `.praxis/` or has a slash, and names, from the `.praxis/` directory of the project or else from the directory of the file, an existing file or directory inside `.praxis/` (not `.praxis/` itself, and nothing under `.praxis/state/`). A name that resolves in both places to different files is ambiguous, is listed, and is left alone.
- The target is the relative path from the file's directory to the file named, through no symlink (an installed skill is linked at its install path, as a viewer does not follow a symlink); the text is `.praxis/` and the path from `.praxis/`, with the trailing slash the span had.
- Left alone: fenced code blocks, a file's YAML frontmatter, a span already inside a link, files in a [.praxis/templates/](../../../templates/) directory (their hints are examples for files made elsewhere) and in `.praxis/state/` (cleared every run), commands, line numbers, and paths outside `.praxis/`. A second run finds nothing.

## Files

- `linkify.py`: the script
- `test_linkify.py`: its test

## Tests

`python3 -I .praxis/factory/scripts/linkify/test_linkify.py` (a scratch project: references from the root or the file's directory, relative targets that resolve from a skill's directory and from an installed skill; the placeholder, command, state, outside, line-number, fence, frontmatter, already-linked, template and ambiguous cases left alone; nothing written without `--write`; a second run changes nothing).

## Conditions for Revision

The script is superseded, it links something that is not the file a reference means, or the layout it reads changes.

## Domain Alignment

Reinforcing:
- Rule: Praxis Records MUST Conform to Their Templates and Lifecycles

Ambiguous:
- none known

Contradictory:
- none known
