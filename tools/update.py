"""Preview or apply a fast-forward and synchronize managed skill directories."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BUILTIN = "project-takeover-maintenance"
MARKER = ".vibe-source.json"


def git(repo, *args):
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, timeout=180,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    )
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip() or "Git command failed")
    return result.stdout


def revision(repo, ref):
    return git(repo, "rev-parse", ref).decode().strip()


def next_revision(root):
    if git(root, "branch", "--show-current").strip() != b"main":
        raise ValueError("Switch to main or use --skills-only.")
    if git(root, "status", "--porcelain"):
        raise ValueError("Local changes found. Save them first or use --skills-only.")
    old = revision(root, "HEAD")
    git(root, "fetch", "--no-tags", "origin", "main")
    new = revision(root, "FETCH_HEAD")
    if git(root, "merge-base", old, new).strip().decode() != old:
        raise ValueError("Local main is ahead or diverged. Review it manually.")
    print(f"Library {old[:12]} -> {new[:12]}")
    if old != new:
        print(git(root, "diff", "--stat", old, new).decode(errors="replace"))
    return old, new


def sources(text):
    entries = json.loads(text)
    if not isinstance(entries, list):
        raise ValueError("Expected a JSON array of skill sources.")
    for item in entries:
        if not isinstance(item, dict) or set(item) != {"repo", "ref", "path"}:
            raise ValueError("Each source needs repo, ref and path.")
        repo, ref, path = item["repo"], item["ref"], item["path"]
        if not all(isinstance(x, str) for x in (repo, ref, path)):
            raise ValueError("Source values must be strings.")
        if not re.fullmatch(r"[\w-]+/[\w-][\w.-]*", repo, re.ASCII):
            raise ValueError(f"Expected GitHub owner/repo: {repo}")
        if not re.fullmatch(r"[\w][\w./-]*", ref) or ".." in ref:
            raise ValueError(f"Invalid branch or tag: {ref}")
        if not all(re.fullmatch(r"[\w.-]+", part) and part not in (".", "..", ".git")
                   for part in path.split("/")):
            raise ValueError(f"Invalid skill path: {path}")
        name = path.split("/")[-1]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
            raise ValueError(f"Invalid skill directory name: {name}")
        yield name, item


def download(item, checkout, stage):
    url = f"https://github.com/{item['repo']}.git"
    git(checkout.parent, "clone", "--depth=1", "--no-checkout", "--branch", item["ref"],
        url, str(checkout))
    ref = revision(checkout, "HEAD")
    # Read ordinary blobs only. Do not check out or run upstream project code.
    tree = git(checkout, "ls-tree", "-rz", f"{ref}:{item['path']}")
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        info, filename = entry.decode().split("\t", 1)
        mode, kind, oid = info.split()
        parts = filename.split("/")
        if kind != "blob" or mode not in ("100644", "100755") or any(
            p.lower() in ("", ".", "..", ".git", MARKER) or "\\" in p or ":" in p
            or p.endswith((" ", ".")) or (hasattr(os.path, "isreserved") and os.path.isreserved(p))
            for p in parts
        ):
            raise ValueError(f"Unsupported skill entry: {filename}")
        file = stage.joinpath(*parts)
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open("xb") as stream:
            stream.write(git(checkout, "cat-file", "blob", oid))
        if mode == "100755":
            file.chmod(0o755)
    return ref


def bundled(stage, read):
    # Make the two report links work even outside the source checkout.
    body = read(f"skills/{BUILTIN}/SKILL.md").decode("utf-8").replace("\r\n", "\n")
    (stage / "references").mkdir()
    for report in ("takeover-report.md", "takeover-report.en.md"):
        path = "guides/project-takeover/templates/" + report
        text = read(path).decode("utf-8").replace("\r\n", "\n")
        text = re.sub(r"\(\.\./README(?:\.en)?\.md\)", "(../SKILL.md)", text)
        (stage / "references" / report).write_bytes(text.encode("utf-8"))
        body = body.replace("../../" + path, "references/" + report)
    (stage / "SKILL.md").write_bytes(body.encode("utf-8"))


def is_link(path):
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0)
                                     & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def fingerprint(folder):
    files = {}
    for file in sorted(folder.rglob("*")):
        if is_link(file):
            raise ValueError(f"Linked file or directory: {file}")
        if file.is_dir() or file == folder / MARKER:
            continue
        if not file.is_file():
            raise ValueError(f"Unsupported local file: {file}")
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        files[file.relative_to(folder).as_posix()] = digest + ("+x" if file.stat().st_mode & 0o111 else "")
    return files


def plan(stage, target, source, version, new):
    if not (stage / "SKILL.md").is_file():
        raise ValueError(f"{target.name}: missing SKILL.md")
    previous = target.with_name(".previous-" + target.name)
    if previous.exists() or previous.is_symlink():
        raise ValueError(f"Inspect previous installation before retrying: {previous}")
    before = {}
    if target.is_symlink() or target.exists():
        if is_link(target) or not target.is_dir():
            raise ValueError(f"Unsafe destination: {target}")
        before = fingerprint(target)
        marker = target / MARKER
        if marker.is_file():
            saved = json.loads(marker.read_bytes())
            if not isinstance(saved, dict) or saved.get("source") != source or saved.get("files") != before:
                raise ValueError(f"Source changed or local edits found: {target}")
        elif before != new:
            raise ValueError(f"Unmanaged directory, refusing to overwrite: {target}")
        if before == new and marker.is_file():
            print(f"Current {target.name}")
            return None
    record = {"source": source, "revision": version, "files": new}
    (stage / MARKER).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"Sync {target.name} ({source} @ {version})")
    for path in sorted(before.keys() | new.keys()):
        if before.get(path) != new.get(path):
            print(" ", "+" if path not in before else "-" if path not in new else "~", path)
    return before


def install(stage, target, before):
    # Keep both renames on the destination filesystem.
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        ready = Path(temp) / "ready"
        shutil.copytree(stage, ready)
        previous = target.parent / (".previous-" + target.name)
        if previous.exists() or previous.is_symlink():
            raise ValueError(f"Inspect previous installation before retrying: {previous}")
        if target.is_symlink() or (target.exists() and is_link(target)):
            raise ValueError(f"Destination changed during update: {target}")
        if target.exists():
            if not before or fingerprint(target) != before:
                raise ValueError(f"Destination changed during update: {target}")
            target.rename(previous)
        elif before:
            raise ValueError(f"Destination removed during update: {target}")
        try:
            ready.rename(target)
        except OSError:
            if before:
                previous.rename(target)
            raise
        if before:
            shutil.rmtree(previous)


def update(root, dest, apply=False, skills_only=False, expect=None):
    old, ref = (None, None) if skills_only else next_revision(root)

    def read(path):
        return git(root, "show", f"{ref}:{path}") if ref else (root / path).read_bytes()

    manifest = list(sources(read("skills.sources.json")))
    local = root / "skills.local.json"
    if local.is_file():
        manifest.extend(sources(local.read_bytes()))
    entries = {BUILTIN: None}
    for name, item in manifest:
        if name in entries:
            raise ValueError(f"Duplicate skill: {name}")
        entries[name] = item
    print("Destination", dest)
    with tempfile.TemporaryDirectory() as temp:
        changes = []
        snapshot = {}
        for name, item in entries.items():
            stage = Path(temp) / name
            stage.mkdir()
            if item:
                version = download(item, Path(temp) / (name + ".git"), stage)
                source = f"{item['repo']}/{item['path']}"
            else:
                bundled(stage, read)
                source, version = "bundled", ref or "local"
            target = dest / name
            if target.resolve() == (root / "skills" / name).resolve():
                raise ValueError("Choose a destination outside the source skills directory.")
            files = fingerprint(stage)
            snapshot[name] = [source, version, files]
            before = plan(stage, target, source, version, files)
            if before is not None:
                changes.append((stage, target, before))
        payload = json.dumps([old, ref, str(dest.resolve()), snapshot], sort_keys=True)
        preview = hashlib.sha256(payload.encode()).hexdigest()
        print("Preview ID:", preview)
        if expect is not None and preview != expect:
            raise ValueError("Preview changed. Review the new versions before applying.")
        if not apply:
            print(f"Preview only. Repeat with --apply --expect {preview}")
            return
        if ref:
            if (revision(root, "HEAD") != old or git(root, "status", "--porcelain")
                    or git(root, "branch", "--show-current").strip() != b"main"):
                raise ValueError("Checkout changed during preview. Retry after saving edits.")
            if ref != old:
                git(root, "merge", "--ff-only", ref)
        for stage, target, before in changes:
            install(stage, target, before)
        print(f"Updated {len(changes)} skill(s).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Apply changes after preflight")
    parser.add_argument("--expect", help="Stop before writing if the preview ID changed")
    parser.add_argument("--skills-only", action="store_true", help="Use the local library without fetching main")
    parser.add_argument("--dest", type=Path, default=ROOT / ".local/skills", help="Skill installation directory")
    args = parser.parse_args()
    try:
        update(ROOT, args.dest.expanduser().resolve(), args.apply, args.skills_only, args.expect)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Update stopped: {error}\n")
