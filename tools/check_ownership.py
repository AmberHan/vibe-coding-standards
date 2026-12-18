"""Check one parallel batch of tasks against an explicit file list."""
import argparse
import json
from pathlib import Path, PurePosixPath


def conflicts(tasks):
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("Expected a non-empty list of tasks")
    seen = set()
    access = {}
    for task in tasks:
        if not isinstance(task, dict) or set(task) != {"id", "read", "write"}:
            raise ValueError("Each task needs id, read and write")
        name = task["id"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Invalid or duplicate task ID")
        seen.add(name)
        for mode in ("read", "write"):
            if not isinstance(task[mode], list):
                raise ValueError(f"{name}: expected a list for {mode}")
            for path in task[mode]:
                if not isinstance(path, str) or any(c in path for c in ":*?[]"):
                    raise ValueError(f"{name}: expected literal file paths")
                file = PurePosixPath(path.replace("\\", "/"))
                if not file.parts or file.is_absolute() or ".." in file.parts:
                    raise ValueError(f"{name}: expected project-relative files")
                access.setdefault(str(file).casefold(), {})[name] = mode
    return [f"{path}: " + ", ".join(f"{task} ({mode})" for task, mode in owners.items())
            for path, owners in access.items() if len(owners) > 1 and "write" in owners.values()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        errors = conflicts(json.loads(args.plan.read_bytes()))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Invalid plan: {exc}\n")
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    print("OK: no conflicting file access")
