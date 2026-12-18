"""Review attribution and added lines in each selected Git commit."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

MAINTAINERS = {
    "han@localhost": {"han"},
    "46707262+amberhan@users.noreply.github.com": {"han", "AmberHan"},
}
ATTRIBUTION = re.compile(
    r"(?im)^\s*(co-authored-by|generated[- ](?:with|by)|signed-off-by:.*(?:claude|codex|chatgpt|copilot|gemini))\b"
    r"|🤖\s*generated"
)
SECRET_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("aws access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b")),
    ("openai-style key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{32,}\b")),
    ("slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google api key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    (
        "assigned secret",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret|token|password)\s*[:=]\s*['\"]([A-Za-z0-9_\-./+]{16,})['\"]"
        ),
    ),
]
PLACEHOLDER = re.compile(r"(?i)(?:example|placeholder|your|redacted|change[-_]?me|dummy|fake)(?:[-_].*)?|x+")


def secret_hits(line):
    for name, pattern in SECRET_PATTERNS:
        for match in pattern.finditer(line):
            if name == "assigned secret" and PLACEHOLDER.fullmatch(match[1]):
                continue
            yield name
            break


def git(*args):
    return subprocess.check_output(["git", "-c", "core.quotePath=false", *args],
                                   encoding="utf-8", errors="replace")


def revisions(before, branch_base):
    if before is None:
        return ["-1", "HEAD"]
    if re.fullmatch(r"0{40}|0{64}", before):
        if branch_base:
            base = git("merge-base", "HEAD", branch_base).strip()
            return [base + "..HEAD"]
        return ["HEAD"]
    if not re.fullmatch(r"[a-fA-F0-9]{4,64}", before):
        raise ValueError("Expected a base commit SHA")
    base = git("rev-parse", "--verify", before + "^{commit}").strip()
    return [base + "..HEAD"]


def added_lines(sha, parents):
    # Compare merges to their first parent to include conflict resolutions.
    command = (["diff", parents[0], sha] if parents else
               ["diff-tree", "--root", "--no-commit-id", "-p", sha])
    patch = git(*command, "--no-renames", "--no-color", "--no-ext-diff", "--no-textconv",
                "--unified=0", "--src-prefix=a/", "--dst-prefix=b/", "--")
    path, hunk = "?", False
    for line in patch.split("\n"):
        if line.startswith("diff --git "):
            path, hunk = "?", False
        elif line.startswith("@@ "):
            hunk = True
        elif not hunk and line.startswith("+++ "):
            path = line[4:].removeprefix("b/").rstrip("\t")
        elif hunk and line.startswith("+"):
            for name in secret_hits(line[1:]):
                yield f"{sha[:7]} {path}: possible {name} in added line"


def check_commits(before, branch_base=None, maintenance=False):
    errors = []
    fields = git("log", "-z", "--format=%H%x00%P%x00%an%x00%ae%x00%B",
                 *revisions(before, branch_base), "--").split("\0")
    for i in range(0, len(fields) - 1, 5):
        sha, parents, author, email, message = fields[i:i + 5]
        allowed = MAINTAINERS.get(email.casefold(), {"han"} if maintenance else None)
        if allowed is not None and author not in allowed:
            errors.append(f"{sha[:7]}: unexpected maintenance author")
        if ATTRIBUTION.search(message):
            errors.append(f"{sha[:7]}: commit message carries assistant attribution")
        errors.extend(added_lines(sha, parents.split()))
    return errors


def check_all_files():
    errors = []
    for name in git("ls-files", "-z").split("\0"):
        path = Path(name)
        if not name or path.is_symlink() or path.is_dir():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for hit in secret_hits(line):
                errors.append(f"{name}:{number}: possible {hit}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--since", help="base commit SHA, all zeros for a new branch")
    mode.add_argument("--all", action="store_true", help="scan tracked UTF-8 working files only")
    parser.add_argument("--branch-base", help="compare new branches with this ref")
    parser.add_argument("--maintenance", action="store_true", help="require maintenance authors throughout")
    args = parser.parse_args()
    try:
        errors = (check_all_files() if args.all else
                  check_commits(args.since, args.branch_base, args.maintenance))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"Scan failed: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("OK: tracked files" if args.all else "OK: commit attribution and secret scan")
    return 0


if __name__ == "__main__":
    sys.exit(main())
