# Praxis Factory

Create agents, habits, hooks, patterns, scripts, skills, and tools to connect them; track their confidence; create trusted automation.

## List of Factory Product Types

- **Agents**: Custom agent definitions.
- **Habits**: Repeatable sequences of scripts, hooks, tools or other habits.
- **Hooks**: Custom hook definitions.
- **Patterns**: Pattern definitions, connecting other products together.
- **Scripts**: Custom script definitions.
- **Skills**: Custom skill definitions.
- **Tools**: Custom tool definitions.

## List of Factory Products

A list of each product can be found in `.praxis/factory/${type}.md`, and where each product lives and is installed in the `source` and `install` columns of its confidence table ([.praxis/tracking/confidence.md](../tracking/confidence.md)). An installed product's files live at its install path, and its path in [.praxis/factory/](./) is a symlink to them (`praxis-promote-factory`).

## Factory Product Lifecycles

All factory product types use the factory lifecycle at [.praxis/lifecycles/factory-lifecycle.md](../lifecycles/factory-lifecycle.md).

## Factory Products and Complexity Levels

Tasks, Plans, and factory products are categorized into one of these Complexity levels, a quality of the implementation and not of the end state. Factory products should be right-sized to their level. A Plan's level is the highest of the skills its steps name.

1. **Trivial**: Descriptions, explanations, Q&A, request for conversation.
   No factory product is needed.
2. **Regex**: Can be completed using globs, pcre, sed, or awk.
   For anything larger than simple substitutions, prioritize `sed` scripts calling `.sed` files, combined with `grep -E`, `find`, `head`, `tail`, `cut`, `sort`, and `tr` (not an exhaustive list). Python can use `pythonsed` for consuming `.sed` files. Perl or Raku can be used with extreme caution for complex cases (beware the potential of ambiguous statements in the grammar).
3. **Mechanical**: Compound statements; lists of commands; glue code.
   Shell scripts with compound conditional statements, process substitution, and process redirection can be powerful. Alternatively, Python scripts and/or libraries can easily be consumed by structural Python scripts.
4. **Structural**: Requires the use of data structures.
   Prioritize Python for scripts that require data structures. Use `numpy` and/or `pandas` for advanced cases.
5. **Qualitative**: Requires qualitative assessment or judgement.
   Create a skill when qualitative assessment is required.
