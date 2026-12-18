"""Offline checks for the standards and templates."""
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = r'(<[^>\n]+>|(?:[^\s()]|\([^()\n]*\))+)'
LINK = re.compile(r'\]\([ \t]*' + DESTINATION + r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*\)""")
DEFINITION = re.compile(r"^ {0,3}\[([^\]\n]+)\]:[ \t]*" + DESTINATION, re.M)
REFERENCE = re.compile(r"\[([^\]\n]*)\]\[([^\]\n]*)\]")
# Only treat paths under the library's own directories as repository references.
INLINE = re.compile(r"`((?:docs|templates|guides|skills|prompts|tools|examples)/[\w./-]+\.(?:md|sh|py|json))`")


def prose(text):
    """Ignore fenced examples, including paths that belong to other projects."""
    lines = []
    fence = None
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence + r"[ \t]*", line):
                fence = None
            continue
        opening = re.match(r"^ {0,3}(```+|~~~+)", line)
        if opening:
            mark = opening[1]
            fence = mark[0] + "{%d,}" % len(mark)
        else:
            lines.append(line)
    return "\n".join(lines)


def heading_ids(text):
    """Handle the simple ATX headings used by this repository."""
    ids = set()
    for title in re.findall(r"^#{1,6}[ \t]+(.+)$", text, re.M):
        slug = re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")
        candidate = slug
        n = 0
        while candidate in ids:
            n += 1
            candidate = f"{slug}-{n}"
        ids.add(candidate)
    return ids


def check_references(path, root):
    text = prose(path.read_text(encoding="utf-8"))
    definitions = {key.casefold(): link for key, link in DEFINITION.findall(text)}
    for label, key in REFERENCE.findall(text):
        if (key or label).casefold() not in definitions:
            yield f"{path.relative_to(root)}: undefined reference {key or label}"
    links = [(path.parent, link.strip("<>")) for link in [*LINK.findall(text), *definitions.values()]]
    links.extend((root, link) for link in INLINE.findall(text))
    for base, link in links:
        if link.startswith(("https://", "http://", "mailto:")):
            continue
        name, _, anchor = link.partition("#")
        name, anchor = unquote(name.split("?", 1)[0]), unquote(anchor)
        target = (base / name).resolve() if name else path
        if not target.is_relative_to(root) or not target.is_file():
            yield f"{path.relative_to(root)}: missing {link}"
        elif anchor and target.suffix == ".md":
            content = prose(target.read_text(encoding="utf-8"))
            if anchor not in heading_ids(content):
                yield f"{path.relative_to(root)}: missing heading {link}"


def documentation_files(root):
    if (root / ".git").exists():
        names = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "*.md"],
            cwd=root, encoding="utf-8",
        )
        paths = (root / name for name in names.split("\0") if name)
    else:
        paths = root.rglob("*.md")
    return [p for p in paths if p.is_file() and not p.is_symlink()
            and (p.parent == root / ".github"
                 or not any(part.startswith(".") for part in p.relative_to(root).parts))]


def main():
    docs = documentation_files(ROOT)
    errors = []
    for path in docs:
        errors.extend(check_references(path, ROOT))
    for name in ("README.md", "README.zh-CN.md", "docs/README.md", "CHANGELOG.md",
                 ".github/PULL_REQUEST_TEMPLATE.md", "LICENSE", "templates/verify.sh",
                 "docs/engineering.en.md", "docs/maintenance-standards.md",
                 "examples/maintenance.md", "templates/evaluation.md", "examples/ownership.json",
                 "skills/project-takeover-maintenance/SKILL.md", "examples/first-change.md"):
        if not (ROOT / name).is_file():
            errors.append(f"Missing {name}")
    for name in ("task-spec", "architecture-map", "global-agent-rules", "merge-gate"):
        for directory in ("templates", "templates/en"):
            if not (ROOT / directory / f"{name}.md").is_file():
                errors.append(f"Missing {directory}/{name}.md")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"OK: {len(docs)} Markdown files, bilingual templates and maintenance skill")


if __name__ == "__main__":
    main()
