# Team Onboarding: Working in the ClearQuery Repository

For the project itself, start with [TEAM_START_HERE.md](TEAM_START_HERE.md). This page is about your machine, your branch and your pull request. It takes about 20 minutes.

Commands work in Git Bash, macOS and Linux terminals. Use a normal terminal, not one opened by an AI tool.

## 1. Before you start: save your old work

In your copy of the **old** repository:

```bash
git status                                  # uncommitted files
git stash list                              # stashed work
git log --branches --not --remotes --oneline  # commits you never pushed
```

If all three show nothing, you have no unfinished work there. Otherwise keep the folder as it is and follow section 8. **Do not delete the old folder, and do not change its remote to the new repository.**

## 2. Accept the invitation and clone into a new folder

Accept the GitHub invitation to `Amr-Heibaa/ClearQuery`, then:

```bash
cd <the folder where you keep projects>
git clone https://github.com/Amr-Heibaa/ClearQuery.git ClearQuery
cd ClearQuery
git log --oneline -3
```

## 3. Your Git identity

GitHub shows your private address under **Settings → Emails** (`<number>+<username>@users.noreply.github.com`).

```bash
git config user.name "<your name>"
git config user.email "<number>+<username>@users.noreply.github.com"
git config user.name && git config user.email
```

These settings apply to this clone only. Never use another person's name or address.

## 4. Turn on the local checks

You need Python 3 (`python --version` must print 3.x).

```bash
git config core.hooksPath .githooks
python tools/test_ai_guard.py
```

On macOS and Linux use `python3` if `python` is missing. Cursor and Gemini CLI call `python`, so make that name available if you use them.

Then set up the AI tools you use:

| Tool | Do this once |
|---|---|
| Claude Code | Always start it in the repository root and trust the folder |
| Codex | Trust the project, open `/hooks`, read the ClearQuery hook and trust it |
| Cursor | Trust the workspace. Settings → Attribution: turn off commit and pull request attribution |
| Gemini CLI | Trust the folder if asked |
| Copilot | Do not assign issues to the cloud agent. In VS Code leave `git.addAICoAuthor` at `off` |

**Test it:** ask the tool to run `git add README.md`. It must be refused. Details: [AI_EXECUTION_POLICY.md](AI_EXECUTION_POLICY.md).

## 5. Your daily loop

**Start a task** (you, not the AI tool):

```bash
git switch main
git pull --ff-only
git switch -c <type>/cqp-<n>-<short-description>     # e.g. feat/cqp-40-login-form
```

**Work.** Read the Jira issue. You decide the technical details of your own task; [DECISION_POLICY.md](DECISION_POLICY.md) lists the few decisions that need others. An AI tool may implement and test, and it ends with a handover report.

**Review, commit and push** (you):

```bash
git branch --show-current       # your task branch, not main
git status
git diff
git add <file 1> <file 2>       # by name, only what you reviewed
git diff --staged
git commit -m "<what the change does> (CQP-<n>)"
git push -u origin <type>/cqp-<n>-<short-description>
```

**Open the pull request** on GitHub with base `main`. Fill in the whole template, including the AI disclosure, and request a reviewer.

## 6. Review and merge

**Reviewing:** anyone on the team may review anyone else's pull request. Read the whole diff, then **Review changes → Approve** or **Request changes**. You cannot approve your own.

**Comments on your pull request:** answer each one, push the fix as a new commit, and resolve the conversation. A new push removes earlier approvals, so ask for the review again.

**A check failed:** open **Details** and read the last lines.

| Check | Usual cause | Fix |
|---|---|---|
| Repository structure and governance | A commit credits an AI tool, or a required file is missing | [CONTRIBUTING.md §4](../CONTRIBUTING.md#4-commits) |
| Documentation integrity and links | A broken link, or a changed marked block | Fix the link; restore the block |
| Secret scan | Something looks like a password or key | **Real secret: revoke it first.** Deleting it from the file is not enough, because this repository is public. Then tell the Team Leader |
| Workflow lint | A mistake in `.github/workflows/` | Fix the line it names |

**Merge:** after approval and green checks, use **Squash and merge**. GitHub deletes the branch there; update your own clone:

```bash
git switch main
git pull --ff-only
git branch -D <your old branch>      # -D because a squash merge creates a new commit
```

## 7. Keep your branch up to date

```bash
git switch <your branch>
git fetch origin
git merge origin/main
```

If Git reports a conflict, edit the files, `git add` them by name and `git commit`. To give up and return to where you were: `git merge --abort`. Never force-push.

## 8. Continue unfinished work from the old repository

Copy your files into the new repository; do not connect the two repositories.

1. Create your task branch in the new repository (section 5).
2. In the old folder, list what you changed: `git status --short` and `git diff --name-only origin/main`.
3. Copy only those files to the same paths in the new folder.
4. In the new folder, read `git diff`. It must show your changes and nothing else. If it shows more, someone changed that file after you started: ask before you overwrite it.
5. Commit, push and open a pull request as usual.

## 9. When you are stuck

Ask in the pull request or the team channel, with the command you ran and its full output. Never paste passwords or tokens.
