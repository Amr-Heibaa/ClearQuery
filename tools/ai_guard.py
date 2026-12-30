#!/usr/bin/env python3
"""Pre-tool guard: AI tools may inspect Git, only humans may change it.

Policy: docs/AI_EXECUTION_POLICY.md. Called by the hook files of Claude Code,
Cursor, Codex, Gemini CLI and GitHub Copilot with one JSON event on stdin.
Exit code 2 blocks the tool call in all five; the reason goes to stderr.

This is a guardrail, not a security boundary: it reads the command text, so a
script file, an alias or a disabled hook can get past it. The Git hooks in
.githooks/, the CI attribution check and branch protection are the next layers.

Usage: ai_guard.py [--reply-json]   (Cursor treats an empty reply as a failure)
"""
import json
import re
import sys

READ_ONLY_GIT = set(
    """status diff log show blame annotate shortlog grep ls-files ls-tree ls-remote rev-parse rev-list
    cat-file describe merge-base name-rev for-each-ref show-ref show-branch range-diff diff-tree diff-index
    diff-files count-objects check-ignore check-attr fsck whatchanged version help cherry""".split()
)
# Subcommands that both read and write: allowed only in these read-only forms.
BRANCH_FLAGS = re.compile(
    r"-(l|a|r|v|vv|i|q)+$|--(list|all|remotes|verbose|show-current|ignore-case|column|no-column|color|no-color|abbrev)$"
    r"|--(sort|format|contains|no-contains|merged|no-merged|points-at|abbrev|color|column)="
)
CONFIG_READ = {"get", "list", "--get", "--get-all", "--get-regexp", "--get-urlmatch", "--list", "-l"}
CONFIG_SCOPE = {"--global", "--local", "--system", "--worktree", "--show-origin", "--show-scope", "--name-only", "-z", "--null"}
SAFE_CONFIG_OVERRIDE = re.compile(r"(core\.quotepath|color\.[\w.]+|safe\.directory|log\.\w+|diff\.renames)=", re.I)
GH_READ = {
    "pr": {"view", "list", "diff", "checks", "status"},
    "issue": {"view", "list", "status"},
    "run": {"view", "list", "watch"},
    "workflow": {"view", "list"},
    "repo": {"view", "list"},
    "release": {"view", "list"},
    "auth": {"status"},
    "ruleset": {"view", "list", "check"},
}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "cmd", "powershell", "pwsh", "eval", "iex", "invoke-expression"}
INTERPRETERS = {"python", "python3", "py", "node", "ruby", "perl", "php", "deno", "bun"}
WRAPPERS = {"env", "command", "sudo", "time", "timeout", "nohup", "nice", "stdbuf", "exec", "builtin", "xargs", "winpty",
            "start", "start-process", "then", "do", "else", "if", "while", "until", "!", "call"}
WRITE_IN_CODE = re.compile(
    r"\bgit(\.exe)?\b[\s\"',\[\]]+(-\S+[\s\"',]+)*"
    r"(add|commit|push|switch|checkout|branch|merge|rebase|reset|stash|tag|cherry-pick|restore|rm|mv|am|apply|init|clone|config|remote)\b"
)
REMOTE_API = re.compile(r"(api|uploads)\.github\.com|\.atlassian\.net|api\.atlassian\.com", re.I)

# Files that define or enforce the policy. Humans edit them; an AI tool proposes the text.
PROTECTED = re.compile(
    r"(^|[/\\\s\"'=:>])(\.git|\.githooks|\.claude|\.cursor|\.codex|\.gemini|\.github)([/\\]|(?=[\s\"']|$))"
    r"|(^|[/\\\s\"'=:>])(AGENTS(\.override)?\.md|CLAUDE(\.local)?\.md|GEMINI\.md|CONTRIBUTING\.md|\.gitleaks\.toml|\.gitattributes"
    r"|AI_EXECUTION_POLICY\.md|(test_)?ai_guard\.py)(?=[\s\"');|&]|$)",
    re.I,
)
SHELL_WRITE = re.compile(
    r">|(?<![\w./\\-])(rm|mv|cp|tee|dd|ln|install|truncate|touch|mkdir|rmdir|chmod|patch|unzip|tar|rsync|del|erase|ren|move|copy|xcopy|robocopy"
    r"|set-content|add-content|out-file|clear-content|remove-item|move-item|copy-item|rename-item|new-item|ri|mi|ci|ni|sc)(?=\s)"
    r"|\b(sed|perl)\b[^|;&]*\s-\w*i|\b(python3?|py|node|ruby|perl)\b[^|;&]*\s-(c|e)\b",
    re.I,
)
FILE_TOOL = re.compile(r"write|edit|create|delete|replace|patch|notebook|str_replace", re.I)
FILE_KEYS = ("file_path", "path", "target_file", "notebook_path", "filePath", "filename")
MCP_TARGET = {"jira", "confluence", "github", "gitlab", "issue", "issues", "pull", "pr", "branch", "branches", "repo", "repository",
              "commit", "commits", "worklog", "review", "workflow"}
MCP_VERB = {"create", "edit", "update", "delete", "add", "merge", "push", "transition", "approve", "submit", "fork", "set", "assign",
            "close", "reopen", "dismiss", "enable", "propose", "write"}
MCP_ALWAYS = {"executewrite", "executedestructive", "pushfiles", "createorupdatefile", "deletefile"}

HELP = (
    "Blocked by the ClearQuery AI Execution-Only Policy (docs/AI_EXECUTION_POLICY.md): {reason}. "
    "Do not look for another way to run it. Put the exact command in the handover report for the human to run."
)


def words(command):
    """Split shell text into simple commands. Quotes are respected; $(...), (...) and backticks start a new command."""
    commands, current, word, started, quote, i = [], [], "", False, "", 0

    def end_word():
        nonlocal word, started
        if started:
            current.append(word)
        word, started = "", False

    def end_command():
        nonlocal current
        end_word()
        if current:
            commands.append(current)
        current = []

    while i < len(command):
        c = command[i]
        nxt = command[i + 1] if i + 1 < len(command) else ""
        if quote == "'":
            if c == "'":
                quote = ""
            else:
                word += c
        elif c == "\\" and nxt and nxt in "\"'\\ $`\n":
            if nxt != "\n":
                word, started = word + nxt, True
            i += 1
        elif c == "$" and nxt == "(" and quote:
            depth, j = 1, i + 2
            while j < len(command) and depth:
                depth += {"(": 1, ")": -1}.get(command[j], 0)
                j += 1
            commands.extend(words(command[i + 2 : j - 1]))
            word, started, i = word + "$()", True, j - 1
        elif quote == '"':
            if c == '"':
                quote = ""
            else:
                word += c
        elif c in "'\"":
            quote, started = c, True
        elif c in " \t\r":
            end_word()
        elif c in ";&|\n(){}`":
            end_command()
        elif c == "#" and not started:
            while i + 1 < len(command) and command[i + 1] != "\n":
                i += 1
        else:
            word, started = word + c, True
        i += 1
    end_command()
    return commands


def drop_document_text(command):
    """Remove here-document bodies that are only written out (cat, tee): they are text, not commands."""
    pattern = re.compile(r"^(?P<line>[^\n]*?)<<-?[ \t]*(?P<q>['\"]?)(?P<tag>\w+)(?P=q)(?P<rest>[^\n]*)\n(?P<body>.*?)^\s*(?P=tag)[ \t]*$", re.S | re.M)

    def replace(match):
        line = match["line"] + match["rest"]
        plain = match["q"] or not re.search(r"\$\(|`", match["body"])
        if plain and re.match(r"\s*(cat|tee)\b", line) and "|" not in line:
            return line
        return match["line"] + match["rest"] + "\n" + match["body"]

    return pattern.sub(replace, command)


def base(word):
    return re.sub(r"\.(exe|cmd|bat|ps1)$", "", re.split(r"[/\\]", word)[-1].lower())


def check_git(args):
    i = 0
    while i < len(args) and args[i].startswith("-"):
        flag = args[i]
        if flag in ("--version", "--help", "-h", "-v"):
            return None
        if flag == "-c" or flag.startswith("--config-env"):
            if not (i + 1 < len(args) and SAFE_CONFIG_OVERRIDE.match(args[i + 1])):
                return "Git with a configuration override"
        i += 2 if flag in ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--super-prefix") else 1
    if i >= len(args):
        return "a Git command whose subcommand cannot be read"
    sub, rest = args[i], args[i + 1 :]
    first = next((a for a in rest if a not in CONFIG_SCOPE), None)
    if any(a == "--output" or a.startswith("--output=") for a in rest):
        return "Git output written to a file"
    if sub in READ_ONLY_GIT:
        return None
    allowed = {
        "branch": all(BRANCH_FLAGS.match(a) for a in rest) or bool(set(rest) & {"--list", "-l", "--contains", "--merged", "--no-merged"})
        and not any(re.match(r"-[dDmMcCfu]|--(delete|move|copy|force|set-upstream|unset|edit|track|create)", a) for a in rest),
        "tag": not rest or rest[0] in ("-l", "--list", "-n", "--contains", "--merged", "--points-at", "--sort"),
        "remote": not rest or rest[0] in ("-v", "--verbose", "show", "get-url"),
        "config": first in CONFIG_READ,
        "stash": bool(rest) and rest[0] in ("list", "show"),
        "worktree": bool(rest) and rest[0] == "list",
        "reflog": not rest or rest[0] in ("show", "exists") or rest[0].startswith("-"),
        "submodule": bool(rest) and rest[0] in ("status", "summary"),
    }
    return None if allowed.get(sub) else f"`git {sub}` changes the repository"


def check_gh(args):
    if not args or args[0] in ("--version", "--help", "help", "version", "search", "status"):
        return None
    group = args[0]
    action = next((a for a in args[1:] if not a.startswith("-")), "")
    return None if action in GH_READ.get(group, ()) else f"`gh {group} {action}`".rstrip() + " is not a read-only GitHub command"


def check_command(command, depth=0):
    if depth > 5:
        return "a command nested too deeply to read"
    command = drop_document_text(command)
    for parts in words(command):
        while parts:
            name = base(parts[0])
            if re.match(r"[A-Za-z_]\w*=", parts[0]) or name in WRAPPERS or parts[0] in (".", "source"):
                wrapped = parts[0] and name in WRAPPERS
                parts = parts[1:]
                while wrapped and parts and (parts[0].startswith("-") or re.fullmatch(r"\d+[smhd]?", parts[0])):
                    parts = parts[1:]
                continue
            break
        if not parts:
            continue
        name, args, text = base(parts[0]), parts[1:], " ".join(parts)
        reason = None
        if name == "git":
            reason = check_git(args)
        elif name == "gh":
            reason = check_gh(args)
        elif name == "hub":
            reason = "`hub` acts on GitHub"
        elif name in SHELLS:
            start = 0 if name in ("eval", "iex", "invoke-expression") else next(
                (i + 1 for i, a in enumerate(args) if re.fullmatch(r"-\w*c|/c|/k|-command|-commandwithargs", a, re.I)), None)
            if any(re.fullmatch(r"-e(nc\w*)?", a, re.I) for a in args) and name in ("powershell", "pwsh"):
                reason = "an encoded PowerShell command"
            elif start is not None:
                reason = check_command(" ".join(args[start:]), depth + 1)
        elif name in INTERPRETERS and WRITE_IN_CODE.search(text):
            reason = "a script that runs a Git write command"
        elif name in ("curl", "wget", "iwr", "irm", "invoke-webrequest", "invoke-restmethod", "http", "https") and REMOTE_API.search(text):
            reason = "a direct call to the GitHub or Jira API"
        elif name in ("find", "fd", "parallel", "watch") and re.search(r"\bgit\b", text):
            reason = WRITE_IN_CODE.search(text) and "a Git write command run through another tool"
        if reason:
            return reason
    if PROTECTED.search(command) and SHELL_WRITE.search(re.sub(r"\d?>\s*(&\d|/dev/null|\$null)", "", command)):
        return "a command that may write to the policy or enforcement files"
    return None


def split_name(name):
    return re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name).replace("-", " ").replace("_", " ").lower().split()


def check_event(event):
    tool = str(event.get("tool_name") or event.get("toolName") or "")
    data = event.get("tool_input", event.get("toolArgs", event))
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except ValueError:
            data = {"command": data}
    if not isinstance(data, dict):
        data = {}

    if tool == "EnterWorktree" or data.get("isolation") in ("worktree", "remote"):
        return "creating a worktree also creates a branch"
    if re.match(r"mcp", tool, re.I):
        tail = re.split(r"__|:", tool)[-1]
        name = split_name(tail)
        if "".join(name) in MCP_ALWAYS or (set(name) & MCP_TARGET and (set(name) & MCP_VERB or name[0] in ("request", "link", "comment"))):
            return f"the connector tool `{tail}` writes to GitHub, Jira or Confluence"
    if tool == "apply_patch" or re.search(r"^\*\*\* Begin Patch", str(data.get("command", "")), re.M):
        paths = re.findall(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", str(data.get("command") or data.get("input") or ""), re.M)
    else:
        command = data.get("command") or data.get("cmd")
        if isinstance(command, list):
            command = " ".join(map(str, command))
        if isinstance(command, str) and command.strip():
            return check_command(command)
        paths = [str(data[k]) for k in FILE_KEYS if data.get(k)] if FILE_TOOL.search(tool) else []
    for path in paths:
        if PROTECTED.search(path.strip()):
            return f"`{path.strip()}` is a policy or enforcement file, which only a human edits"
    return None


def main():
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        event = json.loads(sys.stdin.read().lstrip("\ufeff"))
        reason = check_event(event)
    except Exception as error:  # An unreadable event is blocked, never waved through.
        reason = f"the guard could not read this tool call ({type(error).__name__})"
    if reason:
        message = HELP.format(reason=reason)
        if "--reply-json" in sys.argv:
            print(json.dumps({"permission": "deny", "user_message": message, "agent_message": message}))
        print(message, file=sys.stderr)
        sys.exit(2)
    if "--reply-json" in sys.argv:
        print(json.dumps({"permission": "allow"}))


if __name__ == "__main__":
    main()
