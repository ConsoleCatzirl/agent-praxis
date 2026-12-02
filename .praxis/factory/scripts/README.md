# Scripts

Code snippets, one-liners, small libraries, etc.

## Writing a Script

A script is written at the least powerful level that does the work ([Principle: Least Sufficient Complexity](../../domains/principles/least-sufficient-complexity.md), [Practice: Right-Size a Task to the Least Powerful Machine That Does It](../../domains/practices/right-size-a-task-to-the-least-powerful-machine-that-does-it.md)), with the levels defined in [.praxis/factory/README.md](../README.md). The preferred tool at each level: for Regex and Mechanical scripts, [Opinion: Sed Files and Shell Suit Regex and Mechanical Scripts](../../domains/opinions/sed-files-and-shell-suit-regex-and-mechanical-scripts.md); for Structural scripts, [Opinion: Python Suits Structural Scripts](../../domains/opinions/python-suits-structural-scripts.md).

## Script Lifecycle

Scripts follow the factory lifecycle defined at [.praxis/lifecycles/factory-lifecycle.md](../../lifecycles/factory-lifecycle.md).

## Naming

A script's name is a kebab-case word or phrase, the name of its directory and of its main file (`state/state.py`, `add-item/add-item.py`): a script that checks one aspect is `<aspect>check` (`refcheck`, `plancheck`); another is a noun for what it works on (`links`, `state`) or a verb and its object for what it does (`add-item`, `term-rename`). Outliers, named for the audit and not renamed: `clear` and `history`, bare words that do not say what the script does, and `praxis-flow-clear-state`, named after its skill.

## List of Scripts

A list of scripts can be found at [.praxis/factory/scripts.md](../scripts.md), with more information available at `.praxis/factory/scripts/${script}/README.md`.
