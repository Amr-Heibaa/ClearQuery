# Contributing — ClearQuery: Ambiguity-Aware Voice-to-SQL in Egyptian Arabic

This is the team's official workflow (D-35, revised by D-51 on 30 Dec 2026). It applies to every human contributor and every AI coding agent. The project rules themselves live in [AGENTS.md](AGENTS.md); this file only describes **how** changes reach `main`.

> **Current stage:** SRS & SDD (Project Team Leader, 1 Dec 2026). The Proposal phase is completed (registration form accepted; Proposal Document, Presentation and 10% PoC submitted; Proposal Discussion passed). Full system implementation is **NOT STARTED** ([PROJECT_STATUS.md](PROJECT_STATUS.md)). Do not start coding, generating data or creating infrastructure unless that task has been explicitly authorized. Where PoC code lives (this public repository or a private one) is an open owner decision.

## 1. The workflow

```text
Task branch -> Implementation -> Human commit -> Human push -> Pull request to main
            -> Independent human review -> CI checks -> Merge to main
```

`main` is the only long-lived branch. There is no `develop` branch, release branch or other integration branch: every task branch starts from the latest `main`, and every pull request targets `main`.

1. **Read your Jira issue and check its prerequisites** (Blocks links, gates such as G-A).
2. **Start from the latest `main`:** `git switch main`, `git pull --ff-only`, then `git switch -c <type>/cqp-<n>-<short-description>`. If `git status` shows changes you did not make, stop and ask before switching.
3. **Work on your task branch only.** Keep each branch to one topic (your Jira task), and keep it short-lived. Run the relevant checks before pushing.
4. **Review, commit and push it yourself**, then **open a pull request** against `main`. AI tools never do this step ([docs/AI_EXECUTION_POLICY.md](docs/AI_EXECUTION_POLICY.md)). Open it as a **draft** while work is in progress, and fill in the [pull request template](.github/pull_request_template.md) completely.
5. **Mark it ready for review** and request a reviewer.
6. **Any team member other than the author reviews and approves** the latest version. Every conversation is resolved and every required check passes.
7. **Merge** with *Squash and merge*. GitHub then deletes the task branch. The author or the reviewer may merge; no separate authorization from the owner is needed (D-51 replaces that D-38 rule).

Technical decisions belong to the task owner. [docs/DECISION_POLICY.md](docs/DECISION_POLICY.md) lists the few that need others first.

## 2. Rules for `main`

| Rule | How it is enforced |
|---|---|
| No direct pushes to `main`; every change arrives through a pull request | GitHub branch protection (D-35) |
| At least **one approval** from a reviewer **other than the PR author** | GitHub branch protection (GitHub never counts an author's own approval) |
| Approvals are dismissed when new commits are pushed; the PR must be re-approved | GitHub branch protection |
| The latest push must be approved by someone other than the person who pushed it | GitHub branch protection (D-51) |
| All review conversations must be resolved before merging | GitHub branch protection |
| No force pushes, no deletion of `main` | GitHub branch protection |
| While the protection is configured, the rules apply to administrators too, with no bypass allowances | GitHub branch protection (`enforce_admins`) |
| No force pushes to shared feature branches either; never rewrite published history | Team rule ([AGENTS.md](AGENTS.md#7-git-and-github)) |
| Required CI checks: `Repository structure and governance`, `Documentation integrity and links`, `Secret scan`, `Workflow lint` | GitHub branch protection, switched on after the checks have run once (D-51). Renaming a job means updating the protection in the same change |
| Merge method: squash only; the task branch is deleted after the merge | Repository settings (D-51) |

The settings for this repository are listed in [docs/CHANGE_RECORD_D-51.md](docs/CHANGE_RECORD_D-51.md); those of the original repository are in [docs/CHANGE_RECORD_D-35.md](docs/CHANGE_RECORD_D-35.md). If `main` ever accepts a direct push, stop and tell the repository owner (`Amr-Heibaa`).

Branch protection is a repository setting. It binds administrators only while it is configured: an administrator (today, the owner) can still change or remove it in the repository settings. Any such change is a team decision recorded with a decision ID, never a way around a review.

If no reviewer is available, **wait**. There is no emergency bypass, and the owner's own pull requests need another collaborator's approval too.

## 3. Branch names

Use `<type>/<short-kebab-description>`, and add the decision ID when there is one:

| Type | Use for | Example |
|---|---|---|
| `docs` | Documentation, status and change records | `docs/d-35-team-workflow` |
| `feat` | New functionality (only once implementation is authorized) | `feat/sales-bir-schema` |
| `fix` | Corrections to existing content or code | `fix/broken-dataset-link` |
| `data` | Synthetic-data generators and dataset tooling (never real data) | `data/synthetic-hr-generator` |
| `eval` | Evaluation harness and analysis | `eval/p2-p4-runner` |
| `spike` | Time-boxed experiments that may be thrown away | `spike/asr-egyptian-arabic` |
| `chore` | Repository maintenance | `chore/update-gitignore` |

When the work belongs to a Jira issue, put its key right after the type, in lowercase: `docs/cqp-3-slr-protocol`, `feat/cqp-26-sql-guard`, `fix/cqp-25-rtl-layout`.

Keep names lowercase, use hyphens, and do not include personal data.

## 4. Commits

- Write the subject in the imperative mood, at most about 72 characters (for example `Record D-35: branch protection and team workflow`).
- In the body, say what changed and why, and name the decision (`D-xx`) when there is one.
- Check `git status` and `git diff --staged` before every commit. Never commit anything listed in [AGENTS.md §4](AGENTS.md#4-what-must-never-be-committed).
- To bring your branch up to date, merge `main` into it. Do not rebase a branch that is already pushed.
- **You** make the commit, with your own identity and GitHub no-reply address. AI tools do not stage, commit or push, and no commit carries an AI signature or co-author trailer ([docs/AI_EXECUTION_POLICY.md](docs/AI_EXECUTION_POLICY.md)). Real human co-authors are welcome in `Co-authored-by`.
- Turn on the local checks once in every clone: `git config core.hooksPath .githooks`.

**When a commit fails the check.** Not pushed yet: `git reset --soft HEAD~1`, review the change and commit it again yourself. Already pushed: do not force-push. Close the pull request and move the reviewed change to a new branch:

```bash
git switch main
git pull --ff-only
git switch -c <type>/cqp-<n>-<short-description>-2
git merge --squash <old-branch>
git diff --staged
git commit
```

Git fills the commit message with the old messages; delete the AI lines from it. Do this only for work you have reviewed and take responsibility for, and still disclose the AI help in the new pull request.

## 5. Pull requests

- Keep pull requests small and focused on one topic, and name the Jira issue (`CQP-xx`) in the description.
- Say what you checked and paste the real command output. Documentation pull requests: check that every link and file reference exists. Code pull requests (once code is authorized): run the component's tests and the safety tests. CI checks structure, links, marked blocks, secrets and commit attribution; it does not check whether the content is right.
- Fill in every section of the template, including the **AI assistance disclosure**.
- Changes to the canonical documents in `docs/` follow the change protocol in [AGENTS.md §5](AGENTS.md#5-change-protocol): proposal first, explicit approval, a change record and a decision ID.
- The PR description must not claim anything is implemented, collected, measured, submitted or approved unless that has been confirmed.

## 6. Code review

**Reviewer**

- Read the whole diff, not only the description. For documentation, check facts against [PROJECT_STATUS.md](PROJECT_STATUS.md) and [docs/SPECIFICATION.md](docs/SPECIFICATION.md).
- Check scope: the official title, the Abstract, the v6 diagram and the marked blocks in `docs/` are unchanged unless the PR is an approved amendment with a change record.
- Check security and data: no secrets, credentials, recordings, participant data, real personal data or third-party datasets.
- Use **Request changes** for anything that must be fixed, and **Comment** for suggestions.
- Aim to respond within 48 hours. If you cannot, say so on the PR so the author can ask someone else.

**Author**

- Reply to every comment, push fixes as new commits and resolve each conversation once it is settled.
- After new commits, ask for a fresh approval (stale approvals are dismissed automatically).
- Merge only after approval, with all conversations resolved and all required checks passing.

**Who may approve.** Any team member with write access may review and approve another member's pull request, including the owner's. No author approves their own, and a pull request does not wait for the owner in particular.

**When the Team Leader must agree.** Only for the project-level decisions in [docs/DECISION_POLICY.md §2](docs/DECISION_POLICY.md#2-involve-others-first): approved architecture, technology stack, scope, security policy, and high-risk or irreversible steps. That includes the marked blocks in `docs/`, `AGENTS.md`, `CLAUDE.md`, this file, `.github/` and the AI policy files. The Team Leader records the agreement in the pull request. This is a team rule; the repository has no CODEOWNERS file.

## 7. AI coding agents

The rules are in [docs/AI_EXECUTION_POLICY.md](docs/AI_EXECUTION_POLICY.md). In short: AI tools read, implement and test; **a human reviews, stages, commits, pushes, opens the pull request, reviews it and merges it.**

1. Agent output is a draft. You read and understand the whole diff before you commit it, and you can explain it. **The human who opens the pull request is responsible for every line in it.**
2. Every AI task that changes files ends with the handover report from the policy, with status **Ready for Human Review and Commit**.
3. AI review comments are advice. The required approval comes from a human other than the author.
4. Disclose AI assistance in the pull request template: which tool, and which parts it produced.
5. Never paste secrets, credentials, recordings, participant data, real personal data or restricted third-party datasets (for example AMBROSIA, Casablanca or AraSpider content) into an AI tool.
6. No AI coding app or bot gets access to this repository, and AI tools do not edit the policy and enforcement files.
7. Agents must not invent results, approvals, dataset counts or test evidence (AGENTS.md rule 10).

## 8. Questions

Ask in the pull request or the team channel. If two current documents disagree, stop and report the conflict instead of choosing silently ([AGENTS.md §1](AGENTS.md#1-read-first-in-this-order)).
