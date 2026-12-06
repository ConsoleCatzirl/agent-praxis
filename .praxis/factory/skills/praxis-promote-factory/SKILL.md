---
name: praxis-promote-factory
description: Move a factory product (agent, hook, script, skill, tool) between lifecycle stages (Unstable, Stable, Retired, Cleared) and put it into or take it out of use. Use when a product reaches High confidence, needs a major revision, or is superseded.
confidence: Low
complexity: Qualitative
---

# Skill: Praxis Promote Factory

Promote a factory product from Unstable to Stable and into use, or return or retire it.

## Origin
Praxis Template

## Purpose
Put a product into use only when its confidence is High, and it has been reviewed; and take it out of use when it should no longer be trusted.

## When to Use
- A product's confidence has reached High through repeated use: promote it.
- A Stable product needs a major revision or causes a harmful outcome: return it to Unstable.
- A product is superseded or the user asks: retire it. A Retired product no longer useful as a reference is Cleared.

## How it Works
The skill checks the product's confidence and plan counts in `.praxis/tracking/confidence/${type}.csv`, reviews it for safe unsupervised use, records the review, and then performs the type's action: putting it into use (linking or registering it), or taking it out. Moves follow [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md).

| Move | Confidence | Evidence required |
|------|-----------|-------------------|
| New to Unstable | Low or Medium | Initial creation (`praxis-create-<type>`) |
| Unstable to Stable | High (from Medium) | Consistently accurate or helpful outcomes over repeated supervised use; the review below passes |
| Stable to Stable | Complete | Extensive use at High without unanticipated outcomes |
| Stable to Stable | Medium (from High) | A major revision, or occasional detrimental outcomes; the stage stays Stable (hysteresis at Medium) |
| Stable to Unstable | Low (from Medium) | Repeated detrimental outcomes, or a harmful outcome |
| Unstable or Stable to Retired | Any | A user request to abandon the product; the product is superseded or deprecated |
| Retired to Unstable | None, Low, or Medium | A user request; the need or use-case is relevant again |
| Retired to Cleared | None | Deemed no longer useful as a reference |

## Requirements
A listed product with a tracking row, and evidence for the move.

## Inputs
The product, its type, and the proposed move.

## Procedure
1. Read the product's README or SKILL.md, its tracking row, and [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md) if they are not already in context.
2. Match the evidence to a row of the table. If no row matches, stop.
3. For promotion to Stable, review the product: does it align with the domain items it touches, is it safe to run without supervision, is every effect reversible or confirmed first, and does it ask for consent where a domain or factory change needs it? Record the review as a summary in the README (or SKILL.md Notes), with the details in the commit message. A concern that is a known trade-off is documented; a blocking concern sends the product back for `praxis-refine-<type>`.
4. Make the move: no approval is asked for. Put the evidence for it in the commit message of the move, and revise the summary in the product's README or SKILL.md Notes (the count and the reason, no dated line), and name the move in the `praxis-flow-learn` review.
5. Perform the action for the type. A product's `source` is its own path inside [.praxis/factory/](../../), and does not change. A product is installed when its files live at its install path and its `source` path is a symlink to them (a relative link, so that it resolves in any copy of the project); it is uninstalled by removing the symlink and moving the files back. In its row, `install` is the install path while it is installed, and empty otherwise.
   - **Skill**: install it when its confidence reaches High (a `praxis-flow-*` skill: Medium), and uninstall it only at None or Retired, whatever its stage, so that a skill does not move in and out as its confidence moves; a skill that is installed and Unstable is a priority to improve and a finding to report. To install, move the directory with `git mv .praxis/factory/skills/<name> .claude/skills/<name>`, make the symlink `ln -s ../../../.claude/skills/<name> .praxis/factory/skills/<name>` and `git add` it, and set `install` to `.claude/skills/<name>` in its row of [.praxis/tracking/confidence/skills.csv](../../../tracking/confidence/skills.csv). To uninstall, `git rm` the symlink, run `mkdir -p .praxis/factory/skills` (git removes the directory when the symlink was its last entry), move the directory back with `git mv`, and empty `install`.
   - **Agent**: installed from Low confidence and uninstalled only at None or Retired, since the Agent tool calls only installed agents. To install, move the agent file with `git mv .praxis/factory/agents/${agent}/${agent}.md .claude/agents/${agent}.md` (its README stays in `.praxis/factory/agents/${agent}/`), make the symlink `ln -s ../../../../.claude/agents/${agent}.md .praxis/factory/agents/${agent}/${agent}.md` and `git add` it, and set `install` to `.claude/agents/${agent}.md` in its row of [.praxis/tracking/confidence/agents.csv](../../../tracking/confidence/agents.csv); uninstalling reverses it and empties `install`.
   - **Hook**: register or unregister it in the Claude Code settings (use the `update-config` skill), and set `install` to the settings file that holds the registration (empty when unregistered). Nothing moves, so there is no symlink.
   - **Tool**: register or unregister the MCP server entry (use the `update-config` skill), and set `install` the same way. Nothing moves.
   - **Script, habit, Pattern**: none; they are used by path, and their `install` stays empty.
6. Check that the move is an edge of the Stage Flow in [.praxis/lifecycles/factory-lifecycle.md](../../../lifecycles/factory-lifecycle.md) and a path in [.praxis/lifecycles/confidence-lifecycle.md](../../../lifecycles/confidence-lifecycle.md), then write the new stage and confidence into the tracking row, and into a skill's frontmatter `confidence:` or a README's Status and Confidence.
7. Commit the change. Retiring or clearing a product is committed; git history is the record.

## Output
A product at its new stage, in or out of use, with updated tracking, and a commit.

## Success Criteria
- The move matches a row of the table and its evidence is in the commit message.
- A promoted product is reachable (linked or registered) and nothing else was.
- Tracking, frontmatter, and README agree.

## Domain Alignment

None recorded yet; the domain lists are still being populated.

## Related Skills

- praxis-create-skill
- praxis-refine-skill
- praxis-flow-introspect
- praxis-promote-evidenced

## Troubleshooting

### Issue: The product has few runs

Identifying:
Its plan counts are low, or all its Plans were in one Flow run.

Solution:
Do not promote; record the evidence and wait for independent use.

### Issue: A link already exists

Identifying:
`.claude/skills/${skill}` or `.claude/agents/${agent}.md` exists and points elsewhere.

Solution:
Do not overwrite it; report it and ask the user.

## Notes

None yet.
