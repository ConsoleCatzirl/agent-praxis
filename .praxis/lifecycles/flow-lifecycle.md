# Praxis Flow Lifecycle

The top-level lifecycle for a flow iteration, from initial prompt through to completion.

## Phases 

The list of Praxis Phases:

- `Plan`
- `Act`
- `Reflect`
- `End`

## Phase Promotion

The skills listed in each Phase's Lifecycle progress the Praxis State through the iteration.

## Phase 1: Plan

Determine the Tasks, Plans to address them, and Predictions of Plan Outcomes.

### Phase State

State modified in the Phase.

**Created**:
- `Tasks`
- `Plans`
- `Predictions`

### Phase Lifecycle

Grammar defining the skills that modify Praxis State for the Flow, and the skills and/or Phases they are followed by:

```
`praxis-flow-decompose` -> [ `praxis-flow-plan` | Act | Reflect ]
`praxis-flow-plan` -> `praxis-flow-predict`
`praxis-flow-predict` -> [ `praxis-flow-plan` | `praxis-flow-discern` ]
`praxis-flow-discern` -> [ `praxis-flow-plan` | Act | Reflect ]
```

## Phase 2: Act

Perform the procedures of Approved Plans.

### Phase State

State modified in the Phase.

**Created**:
- `Outcomes`

### Phase Lifecycle

Grammar defining the skills that modify Praxis State for the Flow, and the skills and/or Phases they are followed by:

```
`praxis-flow-act` -> Reflect
```

## Phase 3: Reflect

Analyze the Predictions and Outcomes for each Plan, suggest changes to Domain Items and Factory Products, and record what was learned.

### Phase State

State modified in the Phase.

**Created**:
- `Analyses`
- `Learnings`

### Phase Lifecycle

Grammar defining the skills that modify Praxis State for the Flow, and the skills and/or Phases they are followed by:

```
`praxis-flow-analyze` -> `praxis-flow-learn`
`praxis-flow-learn` -> `praxis-flow-record`
`praxis-flow-record` -> End
```

## Phase 4: End

Report what happened to the user, then remove state related to Plans and Tasks that have been completed, analyzed, and recorded. `Done` ends the grammar and is not a Phase: the iteration is over and control is with the user. `praxis-flow-clear-state` is the last tool call of `praxis-flow-report`, after `praxis-flow-verify-state` confirms the iteration is complete.

### Phase State

State modified in the Phase.

**Deleted**:
- `Tasks`
- `Plans`
- `Predictions`
- `Outcomes`
- `Analyses`
- `Learnings`

### Phase Lifecycle

Grammar defining the skills that modify Praxis State for the Flow, and the skills and/or Phases they are followed by:

```
`praxis-flow-report` -> `praxis-flow-clear-state`
`praxis-flow-clear-state` -> Done
```
