# Agent Praxis Flow

Learning from our actions.

A self-improving agent framework built on the principle that learning comes from action, reflection, and honest self-knowledge.

The flow is not strictly linear, some conditions may cause flow to return to earlier phases before proceeding.

## The Praxis Flow

Anticipate -> Act -> Reflect

### Anticipate

Decompose -> Plan -> Discern

#### Decompose

`praxis-decompose` -> Plan

#### Plan

`praxis-plan` -> `praxis-predict` -> Discern

#### Discern

`praxis-discern` -> [ Plan | Act | Stop ]

### Act

`praxis-act` -> [ Discern | Reflect ]

### Reflect

`praxis-analyze` -> `praxis-learn` -> `praxis-record` -> `praxis-report` -> Stop

### Stop

Return control to the user.
