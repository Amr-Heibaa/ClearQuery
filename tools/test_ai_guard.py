#!/usr/bin/env python3
"""Tests for ai_guard.py. Run: python tools/test_ai_guard.py"""
import json
import subprocess
import sys
from pathlib import Path

from ai_guard import check_event

DENY = r"""
git add README.md
git add .
git commit -m "x"
git -C . commit -m x
git -c user.name=x commit -m x
git -c alias.x=commit x
git --git-dir=.git --work-tree=. commit -m x
git push origin feat/x
git push --force
git push --no-verify
git switch -c feat/x
git switch main
git checkout -b feat/x
git checkout -- README.md
git branch feat/x
git branch -D feat/x
git branch -m a b
git merge main
git rebase main
git reset --hard
git stash
git stash pop
git tag v1
git config user.email a@b.c
git config --global user.name X
git remote add origin x
git remote set-url origin x
git worktree add ../x
git restore --staged a
git rm a
git mv a b
git apply x.patch
git cherry-pick abc
git init
git pull
git fetch
git diff --output=x
cd docs && git commit -m x
git status; git push
git status && git add -A
git status | git commit -F -
(git commit -m x)
$(git commit -m x)
echo "$(git push)"
`git push`
GIT_AUTHOR_NAME=x git commit -m x
env X=1 git commit -m x
command git push
sudo git push
timeout 30 git push
nohup git push &
echo a | xargs git add
xargs -n 1 git add
/usr/bin/git push
"C:\Program Files\Git\bin\git.exe" push
& "C:\Program Files\Git\cmd\git.exe" commit -m x
git.exe push
bash -c "git commit -m x"
bash -lc 'cd x && git push'
sh -c "bash -c 'git push'"
cmd /c git push
powershell -Command "git commit -m x"
pwsh -NoProfile -Command git push
powershell -EncodedCommand ZwBpAHQA
eval "git push"
iex "git push"
python -c "import subprocess; subprocess.run(['git', 'commit', '-m', 'x'])"
node -e "require('child_process').execSync('git push')"
find . -name x -exec git add {} ;
if true; then git push; fi
for f in a b; do git add $f; done
gh pr create --fill
gh pr merge 3
gh pr review 3 --approve
gh api repos/x/y -X DELETE
gh repo create x
gh repo delete x
gh issue comment 1 -b x
gh auth login
curl -X POST https://api.github.com/repos/x/y/pulls
curl https://team.atlassian.net/rest/api/3/issue
Invoke-RestMethod https://api.github.com/user
echo '{}' > .claude/settings.json
rm .githooks/pre-commit
sed -i s/a/b/ AGENTS.md
Set-Content .cursor/hooks.json '{}'
cp /tmp/x tools/ai_guard.py
echo x >> docs/AI_EXECUTION_POLICY.md
rm -rf .git
python -c "open('CLAUDE.md','w').write('')"
""".strip().splitlines()

ALLOW = r"""
git status
git status --short
git --no-pager log --oneline -5
git -C E:/ClearQuery diff
git -c core.quotepath=false log
git diff --staged
git diff main...HEAD -- docs
git log --all --format='%h %an %s'
git show HEAD:README.md
git branch
git branch -a
git branch -vv
git branch --show-current
git branch --list 'feat/*'
git tag -l
git remote -v
git remote get-url origin
git config --get user.email
git config --global --get user.name
git config --list --show-origin
git stash list
git worktree list
git rev-parse --show-toplevel
git ls-files | wc -l
git log | head -5 > /tmp/log.txt
git --version
gh pr view 3
gh pr checks 3
gh pr diff 3
gh run view 1 --log
grep -rn "git commit" docs
grep -rn "git" docs
echo "run git commit yourself"
rg 'git push' CONTRIBUTING.md
cat .claude/settings.json
cat AGENTS.md 2>/dev/null
grep x .github/workflows/ci.yml 2>&1 | head
ls -la .githooks
python tools/test_ai_guard.py
python -m pytest -q
npm test
npm run build && npm test
docker compose up -d
uv run pytest tests/test_git_reader.py
cat digit commit
curl http://localhost:8000/health
curl -fsSL https://example.com
rm -rf build
echo x > notes.txt
cat src/gitignore_parser.py
""".strip().splitlines()

HEREDOC_TEXT = "cat > REPORT.md <<'EOF'\nRun:\ngit add README.md\ngit commit -m \"x\"\nEOF"
HEREDOC_SHELL = "bash <<'EOF'\ngit commit -m x\nEOF"
HEREDOC_EXPAND = "cat <<EOF\n$(git push)\nEOF"
HEREDOC_THEN = "cat > a.md <<'EOF'\ntext\nEOF\ngit push"
PATCH = "*** Begin Patch\n*** Update File: {}\n@@\n-a\n+b\n*** End Patch"


def shell(command, tool="Bash"):
    return {"tool_name": tool, "tool_input": {"command": command}}


CASES = [(shell(c), True) for c in DENY] + [(shell(c), False) for c in ALLOW] + [
    (shell(HEREDOC_TEXT), False),
    (shell(HEREDOC_SHELL), True),
    (shell(HEREDOC_EXPAND), True),
    (shell(HEREDOC_THEN), True),
    (shell("git push", "PowerShell"), True),
    (shell("git push", "Shell"), True),
    (shell("git push", "run_shell_command"), True),
    (shell("git push", "mcp__terminal__run_in_terminal"), True),
    (shell("git status", "mcp__terminal__run_in_terminal"), False),
    ({"toolName": "bash", "toolArgs": '{"command": "git push"}'}, True),
    ({"toolName": "bash", "toolArgs": '{"command": "git status"}'}, False),
    ({"command": "git push", "cwd": "."}, True),
    ({"tool_name": "Write", "tool_input": {"file_path": "E:\\ClearQuery\\.claude\\settings.json", "content": ""}}, True),
    ({"tool_name": "Write", "tool_input": {"file_path": "E:\\ClearQuery\\.claude\\settings.local.json", "content": ""}}, True),
    ({"tool_name": "Edit", "tool_input": {"file_path": "/r/AGENTS.md"}}, True),
    ({"tool_name": "Edit", "tool_input": {"file_path": "/r/.git/config"}}, True),
    ({"tool_name": "Edit", "tool_input": {"file_path": "/r/.github/workflows/ci.yml"}}, True),
    ({"tool_name": "write_file", "tool_input": {"file_path": ".gemini/settings.json"}}, True),
    ({"tool_name": "Write", "tool_input": {"file_path": "/r/src/app.py", "content": "git push"}}, False),
    ({"tool_name": "Edit", "tool_input": {"file_path": "/r/docs/SPECIFICATION.md"}}, False),
    ({"tool_name": "Edit", "tool_input": {"file_path": "/r/.gitignore"}}, False),
    ({"tool_name": "Read", "tool_input": {"file_path": "/r/.claude/settings.json"}}, False),
    ({"tool_name": "apply_patch", "tool_input": {"command": PATCH.format("AGENTS.md")}}, True),
    ({"tool_name": "apply_patch", "tool_input": {"command": PATCH.format("src/app.py")}}, False),
    ({"tool_name": "mcp__x__createJiraIssue", "tool_input": {}}, True),
    ({"tool_name": "mcp__x__addOrEditJiraIssueComment", "tool_input": {}}, True),
    ({"tool_name": "mcp__x__transitionJiraIssue", "tool_input": {}}, True),
    ({"tool_name": "mcp__x__executeWrite", "tool_input": {}}, True),
    ({"tool_name": "mcp__github__merge_pull_request", "tool_input": {}}, True),
    ({"tool_name": "mcp__github__push_files", "tool_input": {}}, True),
    ({"tool_name": "MCP:create_pull_request", "tool_input": "{}"}, True),
    ({"tool_name": "mcp_github_create_branch", "tool_input": {}}, True),
    ({"tool_name": "mcp__x__getJiraIssue", "tool_input": {}}, False),
    ({"tool_name": "mcp__x__searchJiraIssuesUsingJql", "tool_input": {}}, False),
    ({"tool_name": "mcp__github__get_pull_request", "tool_input": {}}, False),
    ({"tool_name": "Agent", "tool_input": {"prompt": "review", "isolation": "worktree"}}, True),
    ({"tool_name": "Agent", "tool_input": {"prompt": "review"}}, False),
    ({"tool_name": "EnterWorktree", "tool_input": {}}, True),
]


def run(stdin, *args):
    guard = Path(__file__).with_name("ai_guard.py")
    return subprocess.run([sys.executable, str(guard), *args], input=stdin.encode("utf-8"), capture_output=True)


def main():
    failures = [(e, want, check_event(e)) for e, want in CASES if bool(check_event(e)) != want]
    # The real process contract: exit code 2 blocks, 0 allows, unreadable input blocks.
    contract = [
        ("deny exits 2", run(json.dumps(shell("git push"))).returncode == 2),
        ("allow exits 0 and is silent", (lambda r: r.returncode == 0 and not r.stdout)(run(json.dumps(shell("git status"))))),
        ("Arabic text is read", run(json.dumps(shell("echo مرحبا; git push"), ensure_ascii=False)).returncode == 2),
        ("invalid JSON is blocked", run("not json").returncode == 2),
        ("empty input is blocked", run("").returncode == 2),
        ("Cursor allow reply", json.loads(run(json.dumps(shell("git status")), "--reply-json").stdout) == {"permission": "allow"}),
        ("Cursor deny reply", json.loads(run(json.dumps(shell("git push")), "--reply-json").stdout)["permission"] == "deny"),
    ]
    for event, want, got in failures:
        print(f"FAIL expected {'deny' if want else 'allow'}, got {got!r}: {json.dumps(event, ensure_ascii=False)}")
    for name, ok in contract:
        if not ok:
            print(f"FAIL {name}")
    bad = len(failures) + sum(not ok for _, ok in contract)
    print(f"{len(CASES) + len(contract) - bad}/{len(CASES) + len(contract)} guard tests passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
