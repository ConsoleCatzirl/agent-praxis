---
name: praxis-create-tool
description: Create a new tool in `.praxis/factory/tools/`, right-sized to its complexity, with its README, list entry, and starting confidence, and commit it. Use when a Plan or Task needs a tool that does not exist.
confidence: Low
complexity: Qualitative
implements:
  - Create a Praxis Component
---

# Skill: Praxis Create Tool

Create a new tool in the factory: a custom MCP tool (a tool exposed to the agent through the Model Context Protocol, with a defined input schema and output, wrapping one or more scripts).

## Origin
Praxis Template

## Purpose
Add a tool that is right-sized to its purpose, recorded in the factory list and the confidence table, and starts Unstable until use earns it confidence.

## When to Use
When `praxis-flow-plan` finds that no existing factory product, Pattern, or skill can address a Task and a new tool is the right size of solution. Check [.praxis/factory/tools.md](../../tools.md) first; if a tool exists that nearly fits, use `praxis-refine-tool` instead. A tool here is an MCP tool: one the agent calls through a Model Context Protocol server. A command-line program or a library is a script: use `praxis-create-script`.

## How it Works
The skill states the tool's purpose and complexity, builds it, tests it, documents it in its README, lists it in [.praxis/factory/tools.md](../../tools.md), and adds its row to [.praxis/tracking/confidence/tools.csv](../../../tracking/confidence/tools.csv) at Unstable and Low (the factory lifecycle's New to Unstable). Creating, listing and tracking it needs no approval; promoting it, and registering it with the harness, need none either and wait for the evidence the factory lifecycle gives.

## Requirements
- A Task or Plan that needs the tool.
- Complexity: Mechanical or Structural (an MCP tool wraps scripts behind a stable, schema-defined interface).
- [.praxis/factory/README.md](../../README.md), [.praxis/factory/tools/README.md](../../tools/README.md), and [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md) have been read.

## Inputs
The purpose of the tool, a short name (lowercase, hyphenated, prefixed `praxis-` for skills only), and its intended callers.

## Procedure
1. Read the following files if they are not already in context: [.praxis/factory/README.md](../../README.md), [.praxis/factory/tools/README.md](../../tools/README.md), [.praxis/factory/tools.md](../../tools.md), and [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md).
2. Check that no tool of that name or purpose is listed in [.praxis/factory/tools.md](../../tools.md). If one is, stop and refine it instead.
3. State the purpose in one sentence and choose the complexity level.
4. Check [.praxis/factory/](../../) for existing products to reuse before writing anything new.
5. Scaffold it with `python3 -I .praxis/factory/scripts/factory/factory.py create tool ${tool} --purpose "<one sentence>" --complexity <level> --origin "<the Task or Plan>"` (`--dry-run` first when unsure): it writes the README from the template with both timestamps, Status `Unstable` and Confidence `Low`, lists the tool and adds its tracking row at `Unstable`, `Low`, `0`. A tool whose files already exist is listed and tracked with `python3 -I .praxis/factory/scripts/add-item/add-item.py --register tool ${tool}` instead.
6. Define the interface first: the tool name, a description the agent can choose it by, the JSON input schema (types, required fields, defaults), the output content, and the error shape.
7. Reuse existing factory scripts for the work and wrap them; write a new script with `praxis-create-script` only for what no script does.
8. Implement the MCP server code at `.praxis/factory/tools/${tool}/` (one server per directory; stdio transport unless the user asks otherwise). The tool validates its arguments against its schema, does one thing, and is idempotent when it writes.
9. Test it with valid, invalid, and empty input, through a client or `tools/call` request, and record the commands and results.
10. Fill in `.praxis/factory/tools/${tool}/README.md`: the interface (schema and output), the scripts it wraps, tests, conditions for revision, and a `## Registration` section with one fenced `json` block `{"server": {...}}` that `factory.py register` merges under `mcpServers` in `.claude/settings.json`.
11. Commit the tool, its README, the list, and the table row as one logical change with `git -C .praxis`.

## Output
A new tool under `.praxis/factory/tools/${tool}/` with a README (from [.praxis/templates/factory-product-template.md](../../../templates/factory-product-template.md)), a list entry, a tracking row at Unstable and Low, and a commit. The tool stays under [.praxis/factory/tools/](../../tools/). Registering the server with the harness (an MCP server entry in `.mcp.json` or settings, and a permission entry) is a separate step, taken when the tool's evidence meets the factory lifecycle; use the `update-config` skill.

## Success Criteria
- The tool does what its README says, shown by the recorded test or trial.
- The list entry, README, and tracking row all exist and agree on the name.
- The complexity level is stated and is the smallest that works.
- A promotion or a registration is made when the evidence meets the factory lifecycle, and the evidence is recorded.

## Domain Alignment

None recorded yet; the domain lists are still being populated.

## Related Skills

- praxis-refine-tool
- praxis-create-script
- praxis-create-skill
- praxis-promote-factory
- praxis-flow-plan

## Troubleshooting

### Issue: A smaller solution would do

Identifying:
The tool would only wrap one command or one pattern that already exists.

Solution:
Use the existing product in the Plan or Pattern, and do not add the tool.

### Issue: The test cannot be run safely

Identifying:
Testing the tool would change files, settings, or services outside [.praxis/factory/](../../).

Solution:
Test against a copy or a temporary directory in the scratchpad, and record what was and was not exercised in the README.

## Notes

None yet.
