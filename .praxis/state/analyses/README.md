# Analyses of Plan Outcomes

## Analysis Lifecycle

Analyses follow their own lifecycle defined at `.praxis/lifecycles/analysis-lifecycle.md`.

## Analysis Template

Each analysis for each plan is created at `.praxis/state/analyses/${plan-name}.md` from `.praxis/templates/analysis-template.md`.

## List of Analyses

A list of analyses can be found at `.praxis/state/analyses.md`, with links to more information for each at `.praxis/state/analyses/${plan-name}.md`.

## Result Types

An Analysis categorizes its Result into one of these types:

- **Helpful**: All expected outcomes occurred; beneficial unexpected outcomes occurred.
- **Accurate**: All expected outcomes occurred; no unexpected outcomes occurred.
- **Inaccurate**: All expected outcomes occurred; detrimental unexpected outcomes occurred.
- **Incomplete**: Some expected outcomes did not occur; no unexpected outcomes occurred.
- **Harmful**: Unauthorized access to external systems; data loss or unintended file removal; other disaster.
