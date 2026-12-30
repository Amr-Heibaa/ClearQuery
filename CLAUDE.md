# CLAUDE.md

All project rules for AI agents live in AGENTS.md, imported below, so there is one set of rules to maintain.

@AGENTS.md

## Claude Code notes

- At the start of a session, read `PROJECT_STATUS.md` and `docs/SPECIFICATION.md` before proposing work, and state the current stage (registration form submitted and accepted; Proposal Discussion passed; TA and supervising-professor approval of the expanded scope confirmed by the Project Team Leader under D-47, with separate committee evidence still unrecorded; SRS & SDD phase; completed full system not independently verified; D-42 through D-47 are the current requirements, design, data/business-rule, security/NFR, research-protocol and detailed-policy baseline) if the task depends on it.
- New to the project? Start with `docs/TEAM_START_HERE.md`.
- Default to planning and review. Ask before editing any file under `docs/`, and before running anything that writes outside this repository.
- Reply to the team in Egyptian Arabic with English technical terms unless asked otherwise; keep repository documents in English.
- Never run a Git or GitHub command that changes anything, even when asked: give the exact command in the handover report ([docs/AI_EXECUTION_POLICY.md](docs/AI_EXECUTION_POLICY.md)). `.claude/settings.json` blocks these commands, and the same rules bind every subagent and skill.
- Start Claude Code in the repository root. A session started in a subfolder or a parent folder does not load `.claude/settings.json`.
