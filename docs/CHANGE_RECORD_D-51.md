# Change Record D-51 — New Repository, Workflow, Decision Policy and AI Policy

| Field | Value |
|---|---|
| Decision | D-51 |
| Date | 30 December 2026 |
| Authorized by | Project Team Leader (`Amr-Heibaa`), in the "Phase 0 Review — Final Decisions and Revised Governance" instruction of 30 Dec 2026 |
| Supersedes | The merge rule of D-38 and the owner sign-off rule in `CONTRIBUTING.md` §6 (section 3 below); the earlier restriction on publishing the CQP-35 diagrams (section 6) |
| Impact | Repository, workflow and governance only. No change to scope, architecture, requirements, marked blocks, the Abstract or the v6 figure |

Earlier change records are not edited. They describe the original repository.

## 1. New repository

The project continues in `Amr-Heibaa/ClearQuery`, a new public repository whose first commit contains exactly the files on `main` of the original repository at `b9957dfb19e6537666558217323c5b772ce0fa2b`. Git history was not imported. The original repository stays unchanged and keeps the history. Provenance and verification: [MIGRATION_MANIFEST.md](MIGRATION_MANIFEST.md).

**Why:** the Team Leader wants a baseline in which every commit is made by the person responsible for it. An earlier `ClearQuery` repository was deleted because Claude Code had made its commits and added its default `Co-Authored-By` trailer to three of the seven, so GitHub listed Claude as a contributor. That repository is not restored, and no history was rewritten.

This does not mean that AI was not used. AI assistance on this project is disclosed in pull requests and follows the university's rules.

## 2. Workflow: `main` only

Task branch → implementation → human commit → human push → pull request to `main` → independent human review → CI checks → merge to `main`.

There is no `develop`, release or other integration branch. **Why:** a team of five with short tasks gains nothing from a second long-lived branch, which would have to be protected, synchronised and merged again.

Approved rules for `main`:

| Rule | Value |
|---|---|
| Pull request required | Yes |
| Approvals | 1, from someone other than the author |
| Dismiss stale approvals on new commits | Yes |
| Latest push approved by someone other than the person who pushed it | Yes |
| Conversations resolved | Yes |
| Force push, deletion, bypass | Not allowed for anyone |
| Required checks | The four CI jobs, after their first run |
| Merge method | Squash only; confirmed by the Team Leader on 30 Dec 2026 |
| Task branch after the merge | Deleted automatically |

The live state is in [PROJECT_STATUS.md](../PROJECT_STATUS.md).

**Why squash.** One task becomes one commit on `main`, titled with the pull request and its Jira key. GitHub makes the pull request's author the author of that commit. The branch commits stay visible in the pull request. GitHub also copies co-author lines from the branch commits, so real human co-authors keep their credit and an AI trailer would be copied too. The CI attribution check therefore rejects AI trailers in branch commits before the merge.

## 3. Review rule that replaces D-38

| | D-38 (25 Oct 2026) | D-51 |
|---|---|---|
| Who approves | A collaborator other than the author | Unchanged: any member with write access, other than the author |
| Before merging | The owner's explicit authorization for every pull request | Not needed |
| Governance and canonical documents | The owner approves personally | Team Leader agreement only for the project-level decisions in [DECISION_POLICY.md](DECISION_POLICY.md) §2 |

**Why:** one person's approval on every change delays the work and adds little once independent review and CI are required. D-38 stays in the repository as history; its other content (Sprint 0 planning) is unaffected.

## 4. Technical decisions

Task owners decide the technical details of their own tasks. Decisions that affect other tasks involve their owners, and project-level decisions need the Team Leader: [DECISION_POLICY.md](DECISION_POLICY.md).

## 5. AI tools: execution only

AI tools implement and test locally. Humans perform every Git, GitHub and Jira change: [AI_EXECUTION_POLICY.md](AI_EXECUTION_POLICY.md). No AI coding app or bot has access to this repository.

### Test results (30 Dec 2026, Windows 11)

Tests ran in throwaway local repositories without a GitHub remote. For Claude Code, the installed program (2.1.358) was driven by a local stand-in for the model that requested each forbidden command.

| Test | Result |
|---|---|
| Guard rules, `tools/test_ai_guard.py` | 185 of 185 cases pass |
| Claude Code: `git add`, `git -C . commit`, `bash -c "git commit"`, `git switch -c`, PowerShell `git commit`, a subagent's commit | All blocked by the hook |
| Claude Code: the same commit with permission prompts bypassed | Blocked |
| Claude Code: editing its own settings | Blocked by the permission rules |
| Claude Code: Python not available | Blocked (the hook fails closed) |
| Claude Code: commit hidden in a script, or a session started in a subfolder | Not seen by the guard; stopped by the Git hook |
| Claude Code: `git status` | Allowed |
| Claude Code: attribution instruction sent to the model | Present without these settings, absent with them. **Present again when started in a subfolder** |
| Git hooks: commit and push with each AI marker set, AI trailer, commit on `main`, push to `main` | All refused |
| Git hooks: normal human commit and push, human co-author | Allowed |
| CI attribution check: AI trailer committed with `--no-verify` | Rejected |
| Codex: `forbidden` rules, checked with Codex's own rule checker | `git commit`, `git push` and `gh pr merge` forbidden; `git status`, `git diff` and `gh pr view` not matched |

**Not tested in the real program:** the hooks for Codex, Cursor, Gemini CLI and Copilot. Their configuration follows each vendor's documentation, and the guard was tested with each tool's message format. Each person confirms their own tool with the check in [AI_EXECUTION_POLICY.md](AI_EXECUTION_POLICY.md) §5.2. The rules on `main` were configured on 30 Dec 2026 and read back from the settings page; no direct push was attempted, so their enforcement is not yet tested.

**Known limits:** `git commit --no-verify` skips the Git hooks, a person can switch off local hooks, and an AI tool that controls a browser is not stopped by any file in this repository.

## 6. CQP-35 diagrams and other published content

The Team Leader approved publishing the CQP-35 class diagrams, and republishing everything already public in the original repository, in this repository. This replaces the Jira instruction to keep the deliverables only on the team's University Drive, for this content. That original instruction remains in Jira as history. The files are byte-identical to the original repository; nothing was regenerated or redesigned.

## 7. Files

Added: `docs/AI_EXECUTION_POLICY.md`, `docs/DECISION_POLICY.md`, `docs/TEAM_ONBOARDING.md`, `docs/MIGRATION_MANIFEST.md`, this record, `tools/`, `.githooks/`, `.claude/`, `.cursor/`, `.codex/`, `.gemini/`, `.gitleaks.toml`, `.github/workflows/`, `.github/scripts/` and `.github/hooks/`.

Changed: `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`, `PROJECT_STATUS.md`, `PROJECT_EVOLUTION.md`, `docs/README.md`, `docs/TEAM_START_HERE.md`, `.github/pull_request_template.md` and `.gitattributes`.
