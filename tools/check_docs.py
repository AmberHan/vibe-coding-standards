"""Offline checks for the standards and templates."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    docs = [p for p in ROOT.rglob("*.md")
            if not any(part.startswith(".") for part in p.relative_to(ROOT).parts)]
    docs.extend((ROOT / ".github").glob("*.md"))
    errors = []
    for path in docs:
        text = path.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)\s]+)\)", text):
            if link.startswith(("https://", "#")):
                continue
            target = (path.parent / link.split("#")[0]).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append(f"{path.name}: missing {link}")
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
