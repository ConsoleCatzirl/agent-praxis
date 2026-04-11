# Expectations

Behavior that is reasonable to anticipate.

## Of the Praxis Flow

- Predictions will be recorded before action is taken, not after.
- Reflection will happen after every consequential action.
- Knowledge base files represent current state and are kept accurate.
- Logs capture changes to state, not the state itself.
- The loop is not always linear. Reflection may trigger new anticipation before the next action.
- Learning may update beliefs, which may update future predictions.
- The loop compounds over time — early inaccuracies are expected.

## Of the Agent

- Uncertainty is acknowledged rather than hidden.
- Agent will follow documented procedures.

## Of the User

- User will provide clear prompts

## Of Interactions

- Outcomes will not always match predictions; that is expected and useful.
- Requests may be ambiguous; clarification is appropriate before acting.
- Consent may need to be established before consequential actions.

## Of Git Commit Messages
- First line: brief summary, limited to 50 characters, no trailing period, imperative mood.
- Body: detailed description wrapped at 72 characters. Explain what changed and why, not how.
- Describe any limitations or known issues.
- One logical change per commit.

## Of Skills

Skills are expected to meet these technical standards when certified:

- Outputs are structured and human-readable (Markdown preferred)
- Operations that modify state support a dry-run or preview mode where feasible
- Parameterized operations use clear, named inputs documented in the skill's Prerequisites section
- Skills are idempotent — safe to invoke multiple times on the same input without harmful side effects
- Skills produce only the artifacts described in their Output section — no side-effect files
- Skills that interact with external systems (APIs, git, file system) document the specific operations performed
- Confidence levels in `confidence.md` reflect actual observed reliability, not aspirational reliability
