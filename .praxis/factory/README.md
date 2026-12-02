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

Tasks, Plans, and factory products are categorized into one of these Complexity levels, a quality of the implementation and not of the end state. Factory products should be right-sized to their level: each gets the least powerful tool that does the work ([Principle: Least Sufficient Complexity](../domains/principles/least-sufficient-complexity.md), carried out by [Practice: Right-Size a Task to the Least Powerful Machine That Does It](../domains/practices/right-size-a-task-to-the-least-powerful-machine-that-does-it.md)). A Plan's level is the highest of the skills its steps name.

1. **Trivial**: Descriptions, explanations, Q&A, request for conversation.
   No factory product is needed.
2. **Regex**: Can be completed using globs, pcre, sed, or awk.
   Prefer `sed` scripts in `.sed` files, combined with `grep -E`, `find`, `head`, `tail`, `cut`, `sort`, and `tr`, for anything larger than a simple substitution ([Opinion: Sed Files and Shell Suit Regex and Mechanical Scripts](../domains/opinions/sed-files-and-shell-suit-regex-and-mechanical-scripts.md)).
3. **Mechanical**: Compound statements; lists of commands; glue code.
   Prefer shell scripts with compound conditional statements, process substitution, and process redirection; a Python script or library is the alternative when a Structural script is to consume it ([Opinion: Sed Files and Shell Suit Regex and Mechanical Scripts](../domains/opinions/sed-files-and-shell-suit-regex-and-mechanical-scripts.md)).
4. **Structural**: Requires the use of data structures.
   Prioritize Python for scripts that require data structures, with `numpy` or `pandas` for advanced cases ([Opinion: Python Suits Structural Scripts](../domains/opinions/python-suits-structural-scripts.md)).
5. **Qualitative**: Requires qualitative assessment or judgement.
   Create a skill when qualitative assessment is required.
