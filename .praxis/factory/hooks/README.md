# Hooks

## Hook Lifecycle

Hooks follow the factory lifecycle defined at [.praxis/lifecycles/factory-lifecycle.md](../../lifecycles/factory-lifecycle.md).

## Naming

A hook's name is a kebab-case phrase for the event it handles and what it does (`block-push-to-main`), the name of its directory and of its script, `.praxis/factory/hooks/${hook}/${hook}.sh` or `.py`. No hook exists yet, so this form is proposed and no product is an outlier.

## List of Hooks

A list of hooks can be found at [.praxis/factory/hooks.md](../hooks.md), with more information available at `.praxis/factory/hooks/${hook}/README.md`.
