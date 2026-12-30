#!/usr/bin/env python3
"""Repository and documentation checks (standard library only).

Usage: python .github/scripts/check_repository.py {structure|integrity|links|attribution} [...]
       python .github/scripts/check_repository.py message <commit-message-file>

structure  required files exist, forbidden files are not tracked, the governance
           files state the approved merge policy (D-51)
integrity  frozen diagram, marked blocks and recorded SHA-256 lists are unchanged
links      relative links and anchors in Markdown files resolve
attribution  commits that are not on main yet carry no AI author, co-author or signature
             (needs origin/main and full history; on main, the latest commit is checked)
message    the same check for one commit message (used by .githooks/commit-msg)
"""
import hashlib
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
V6_DIAGRAM = "assets/System-Overview-3840x2160-v6.png"
V6_SHA256 = "62d3743e297e5eba7c0ea0e062643c7f756291777911942b73e1e2bddd280653"

REQUIRED = """
.claude/settings.json .cursor/hooks.json .codex/hooks.json .codex/rules/git.rules .gemini/settings.json
.github/hooks/ai-guard.json .githooks/pre-commit .githooks/commit-msg .githooks/pre-push tools/ai_guard.py
tools/test_ai_guard.py docs/AI_EXECUTION_POLICY.md docs/DECISION_POLICY.md docs/MIGRATION_MANIFEST.md
docs/TEAM_ONBOARDING.md .gitattributes .gitignore README.md AGENTS.md CLAUDE.md CONTRIBUTING.md PROJECT_STATUS.md
PROJECT_EVOLUTION.md .github/pull_request_template.md .github/workflows/ci.yml docs/README.md
docs/TEAM_START_HERE.md docs/SPECIFICATION.md docs/ARCHITECTURE.md docs/DATASET_STRATEGY.md
docs/EVALUATION_PLAN.md docs/RESEARCH_EVALUATION_PROTOCOL.md docs/SECURITY_AND_NFR_VERIFICATION.md
docs/REGISTRATION_FORM_FIELDS.md docs/architecture/README.md docs/architecture/SHA256SUMS.txt
docs/diagrams/README.md docs/CHANGE_RECORD_D-38.md docs/CHANGE_RECORD_D-51.md
""".split() + [V6_DIAGRAM]

# AGENTS.md section 4: never committed, even with `git add -f`.
FORBIDDEN = re.compile(
    r"(^|/)(\.env(\.(?!example$)[^/]*)?|id_(rsa|ed25519)[^/]*|\.netrc|\.pgpass|node_modules/.*|__pycache__/.*)$"
    r"|\.(pem|key|p12|pfx|jks|wav|mp3|m4a|flac|ogg|opus|webm|sqlite3?|dump|bak|zip|7z|rar|tar|gz|tgz)$",
    re.I,
)

# (file, text that must be present). Keeps the policy documents from drifting apart.
POLICY = [
    ("CLAUDE.md", "@AGENTS.md"),
    ("AGENTS.md", "docs/AI_EXECUTION_POLICY.md"),
    ("AGENTS.md", "docs/DECISION_POLICY.md"),
    ("AGENTS.md", "Never stage, commit, push"),
    (".claude/settings.json", "tools/ai_guard.py"),
    (".cursor/hooks.json", "tools/ai_guard.py"),
    (".codex/hooks.json", "tools/ai_guard.py"),
    (".gemini/settings.json", "tools/ai_guard.py"),
    (".github/hooks/ai-guard.json", "tools/ai_guard.py"),
    ("CONTRIBUTING.md", "docs/AI_EXECUTION_POLICY.md"),
    (".github/pull_request_template.md", "## AI assistance disclosure"),
    (".github/pull_request_template.md", "## Security and data"),
    (".github/pull_request_template.md", "## Reviewer checklist"),
    ("PROJECT_EVOLUTION.md", "| D-51 |"),
]

# Identities that AI tools write into commits. A real person with one of these
# names would need an exception here; no current team member does.
AI_NAME = re.compile(
    r"\b(claude|anthropic|codex|openai|chatgpt|copilot|cursor(\s*agent)?|gemini|devin|aider|opencode|windsurf|jules)\b", re.I
)
AI_ADDRESS = re.compile(
    r"@(\w+\.)*(anthropic|openai|cursor|aider|opencode|devin)\.\w+|cursoragent|copilot|gemini-code-assist|devin-ai|google-labs-jules"
    r"|[+<\s](claude|codex|cursor)(\[bot\])?@users\.noreply\.github\.com|(claude|codex|cursor)\[bot\]",
    re.I,
)
CREDIT_LINE = re.compile(r"^\s*(co-?authored|signed-off|assisted|generated|created|made|written|authored|reviewed)[- ](by|with)\b.*$", re.I | re.M)


def tracked():
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def structure():
    files = tracked()
    errors = [f"missing required file: {p}" for p in REQUIRED if p not in files]
    errors += [f"forbidden file is tracked: {p}" for p in files if FORBIDDEN.search(p)]
    for path, text in POLICY:
        target = ROOT / path
        if target.is_file() and text not in target.read_text(encoding="utf-8"):
            errors.append(f"{path}: required policy text not found: {text!r}")
    modes = subprocess.run(["git", "ls-files", "-s", ".githooks"], cwd=ROOT, capture_output=True, check=True, text=True).stdout
    for entry in modes.splitlines():
        if not entry.startswith("100755"):  # macOS and Linux ignore hooks that are not executable
            errors.append(f"{entry.split(chr(9))[1]}: not executable; run: git add --chmod=+x <file>")
    for path in (p for p in files if p.endswith(".md")):
        if "<FILL" + "-IN" in (ROOT / path).read_text(encoding="utf-8"):
            errors.append(f"{path}: a FILL-IN placeholder still needs its real value")
    return errors, f"{len(files)} tracked files, {len(REQUIRED)} required files, {len(POLICY)} policy statements"


def integrity():
    errors, blocks, sums = [], 0, 0
    if sha256((ROOT / V6_DIAGRAM).read_bytes()) != V6_SHA256:
        errors.append(f"{V6_DIAGRAM}: frozen v6 diagram has changed")

    begin = re.compile(r"^<!-- BEGIN (VERBATIM|AMENDED DERIVATIVE)\b(.*)-->$")
    # Change records only quote markers from other files, so they hold no blocks of their own.
    for path in (p for p in tracked() if p.endswith(".md") and "/CHANGE_RECORD_" not in p):
        lines = (ROOT / path).read_bytes().decode("utf-8").split("\n")
        for i, line in enumerate(lines):
            m = begin.match(line)
            if not m:
                continue
            blocks += 1
            key = "sha256" if m[1] == "VERBATIM" else "derivative_sha256"
            expected = re.search(rf'\b{key}="([0-9a-f]{{64}})"', m[2])
            end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith(f"<!-- END {m[1]}")), None)
            if not expected or end is None:
                errors.append(f"{path}:{i + 1}: marked block has no {key} or no END marker")
                continue
            body = "\n".join(lines[i + 1 : end])
            if "without its final newline" not in m[2]:
                body += "\n"
            if sha256(body.encode("utf-8")) != expected[1]:
                errors.append(f"{path}:{i + 1}: marked block does not match its recorded {key}")
    if blocks < 7:
        errors.append(f"expected at least 7 marked blocks, found {blocks}")

    listing = ROOT / "docs/architecture/SHA256SUMS.txt"
    for line in listing.read_text(encoding="utf-8").splitlines():
        if line.strip():
            sums += 1
            digest, name = line.split(maxsplit=1)
            target = listing.parent / name.lstrip("*")
            if not target.is_file() or sha256(target.read_bytes()) != digest:
                errors.append(f"docs/architecture/{name}: does not match SHA256SUMS.txt")
    return errors, f"v6 diagram, {blocks} marked blocks, {sums} recorded checksums"


def markdown_text(path):
    """File text without fenced code, inline code or HTML comments."""
    text = (ROOT / path).read_text(encoding="utf-8")
    text = re.sub(r"^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[`~]*\s*$", "", text, flags=re.M | re.S)
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def anchors(path):
    found, seen = set(), {}
    text = markdown_text(path)
    for heading in re.findall(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", text, flags=re.M):
        heading = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        slug = re.sub(r"[^\w\- ]", "", heading.strip().lower().replace("*", "").replace("`", "")).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        found.add(f"{slug}-{count}" if count else slug)
    found.update(re.findall(r"<a\s+(?:id|name)=\"([^\"]+)\"", text))
    return found


def links():
    files = set(tracked())
    folders = {str(parent) for f in files for parent in PurePosixPath(f).parents}
    errors, checked, cache = [], 0, {}
    # Change records quote earlier text, whose links are relative to other files.
    # They are history, so only records from D-51 on are checked.
    old_record = re.compile(r"^docs/CHANGE_RECORD_D-(3\d|4\d|50)\.md$")
    for path in sorted(f for f in files if f.endswith(".md") and not old_record.match(f)):
        text = re.sub(r"`[^`\n]*`", "", markdown_text(path))
        for raw in re.findall(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", text):
            if re.match(r"[a-z][a-z0-9+.-]*:", raw, re.I):
                continue
            checked += 1
            target, _, fragment = urllib.parse.unquote(raw).partition("#")
            parts = []
            for part in (PurePosixPath(path).parent / target).parts if target else PurePosixPath(path).parts:
                if part == "..":
                    parts = parts[:-1] if parts else ["<outside repository>"]
                elif part != ".":
                    parts.append(part)
            resolved = "/".join(parts) or "."
            if resolved not in files and resolved not in folders:
                errors.append(f"{path}: broken link: {raw}")
            elif fragment and resolved.endswith(".md"):
                if fragment not in cache.setdefault(resolved, anchors(resolved)):
                    errors.append(f"{path}: broken anchor: {raw}")
    return errors, f"{checked} relative links"


def ai_credits(people, message):
    """Lines that name an AI tool as author, committer, co-author or signer."""
    message = re.sub(r"\n[ \t]+(?=\S)", " ", message)  # A trailer may continue on an indented line.
    lines = people + [m.group(0) for m in CREDIT_LINE.finditer(message)]
    lines += re.findall(r"^.*\N{ROBOT FACE}.*$", message, flags=re.M)
    return [line.strip() for line in lines if AI_ADDRESS.search(line) or AI_NAME.search(line)]


ADVICE = (
    "The human who reviewed the change commits it, without an AI trailer. Disclose AI help in the pull request "
    "description instead. How to repair a pushed commit: CONTRIBUTING.md section 4."
)


def attribution():
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout.decode("utf-8", "replace")

    commits = git("rev-list", "origin/main..HEAD").split() or [git("rev-parse", "HEAD").strip()]
    errors = []
    for commit in commits:
        author, committer, message = git("show", "-s", "--format=%an <%ae>%n%cn <%ce>%n%B", commit).split("\n", 2)
        errors += [f"{commit[:7]}: AI credit found: {line}" for line in ai_credits([author, committer], message)]
    if errors:
        errors.append(ADVICE)
    return errors, f"{len(commits)} commits"


def message_file(path):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    text = "\n".join(line for line in text.split("\n") if not line.startswith("#"))
    found = ai_credits([], text)
    if found:
        sys.exit("Refused: the commit message credits an AI tool:\n  " + "\n  ".join(found) + "\n" + ADVICE)


def main():
    checks = {"structure": structure, "integrity": integrity, "links": links, "attribution": attribution}
    names = sys.argv[1:]
    if len(names) == 2 and names[0] == "message":
        return message_file(names[1])
    if not names or any(n not in checks for n in names):
        sys.exit(__doc__)
    failed = False
    for name in names:
        errors, summary = checks[name]()
        failed |= bool(errors)
        print(f"{'FAIL' if errors else 'PASS'} {name}: {summary}, {len(errors)} errors")
        for error in errors:
            print(f"::error::{error}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
