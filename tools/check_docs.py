"""Offline checks for the standards and templates."""
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^)\s]+)\)")
# Only treat paths under the library's own directories as repository references.
INLINE = re.compile(r"`((?:docs|templates|guides|skills|prompts|tools|examples)/[\w./-]+\.(?:md|sh|py))`")


def prose(text):
    """Ignore fenced examples, including paths that belong to other projects."""
    return re.sub(r"^```[^\n]*\n.*?^```[ \t]*$", "", text, flags=re.M | re.S)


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
    links = [(path.parent, link) for link in LINK.findall(text)]
    links.extend((root, link) for link in INLINE.findall(text))
    for base, link in links:
        if link.startswith(("https://", "http://", "mailto:")):
            continue
        name, _, anchor = unquote(link).partition("#")
        target = (base / name).resolve() if name else path
        if not target.is_relative_to(root) or not target.is_file():
            yield f"{path.relative_to(root)}: missing {link}"
        elif anchor and target.suffix == ".md":
            content = prose(target.read_text(encoding="utf-8"))
            if anchor not in heading_ids(content):
                yield f"{path.relative_to(root)}: missing heading {link}"


def main():
    docs = [p for p in ROOT.rglob("*.md")
            if not any(part.startswith(".") for part in p.relative_to(ROOT).parts)]
    docs.extend((ROOT / ".github").glob("*.md"))
    errors = []
    for path in docs:
        errors.extend(check_references(path, ROOT))
    for name in ("README.md", "README.zh-CN.md", "docs/README.md", "CHANGELOG.md",
                 ".github/PULL_REQUEST_TEMPLATE.md", "LICENSE", "templates/verify.sh",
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
