"""Offline updater checks with disposable Git remotes."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from tools import update as u
from tools.check_docs import check_references


def commit(repo):
    u.git(repo, "add", ".")
    u.git(repo, "-c", "user.name=han", "-c", "user.email=han@example.invalid",
          "-c", "commit.gpgsign=false", "commit", "-m", "Update fictional fixture")


class UpdateTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.base = Path(work.name).resolve()
        self.root = self.base / "library"
        self.dest = self.base / "custom skills"
        self.root.mkdir()
        for path in ("skills/" + u.BUILTIN, "guides/project-takeover/templates"):
            shutil.copytree(u.ROOT / path, self.root / path)
        (self.root / "skills.sources.json").write_text("[]")
        self.local = self.root / "skills.local.json"
        self.source = {"repo": "example/project", "path": "skills/demo", "ref": "main"}
        self.installed = self.dest / u.BUILTIN / "SKILL.md"

    def sync(self, apply=True, skills_only=True, expect=None):
        log = io.StringIO()
        with contextlib.redirect_stdout(log):
            u.update(self.root, self.dest, apply, skills_only, expect)
        return log.getvalue()

    def test_preview_install_repeat_and_local_edit(self):
        self.sync(False)
        self.assertFalse(self.dest.exists())
        self.sync()
        for page in self.dest.rglob("*.md"):
            self.assertEqual(list(check_references(page, self.dest)), [])
        self.assertIn("Updated 0", self.sync())
        self.installed.write_text("personal edit")
        with self.assertRaisesRegex(ValueError, "local edits"):
            self.sync()
        self.assertEqual(self.installed.read_text(), "personal edit")

    def test_unmanaged_directory(self):
        self.installed.parent.mkdir(parents=True)
        self.installed.write_text("existing")
        with self.assertRaisesRegex(ValueError, "Unmanaged"):
            self.sync()
        self.assertEqual(self.installed.read_text(), "existing")

    def test_reviewed_snapshot_rejects_local_drift(self):
        preview = self.sync(False).split("Preview ID: ")[1].splitlines()[0]
        (self.root / "skills" / u.BUILTIN / "SKILL.md").write_text("edited")
        with self.assertRaisesRegex(ValueError, "Preview changed"):
            self.sync(expect=preview)
        self.assertFalse(self.dest.exists())
        current = self.sync(False).split("Preview ID: ")[1].splitlines()[0]
        self.sync(expect=current)
        self.assertEqual(self.installed.read_text(), "edited")

    def test_reject_invalid_or_duplicate_sources_before_download(self):
        for entries in ([self.source, self.source], [dict(self.source, path="../escape")],
                        [dict(self.source, repo="file:///tmp/example")]):
            self.local.write_text(json.dumps(entries))
            with self.assertRaises(ValueError):
                self.sync()
            self.assertFalse(self.dest.exists())

    def test_shared_manifest(self):
        items = list(u.sources((u.ROOT / "skills.sources.json").read_bytes()))
        names = [u.BUILTIN] + [name for name, _ in items]
        self.assertEqual(len(names), len(set(names)))

    def test_failed_replacement_restores_previous_installation(self):
        self.sync()
        before = self.installed.read_bytes()
        (self.root / "skills" / u.BUILTIN / "SKILL.md").write_text("replacement")
        rename = Path.rename

        def fail_once(path, target):
            if path.name == "ready":
                raise OSError("busy")
            return rename(path, target)

        with patch.object(Path, "rename", fail_once), self.assertRaisesRegex(OSError, "busy"):
            self.sync()
        self.assertEqual(self.installed.read_bytes(), before)
        self.sync()
        self.assertEqual(self.installed.read_text(), "replacement")

    def test_external_update_and_removal_from_list(self):
        external = self.base / "external"
        skill = external / "skills/demo"
        (skill / "references").mkdir(parents=True)
        u.git(external, "init", "-b", "main")
        self.local.write_text(json.dumps([self.source]))
        (skill / "SKILL.md").write_text("demo")
        original = u.git

        def local_clone(repo, *args):
            if args[0] == "clone":
                self.assertEqual(args[-2], "https://github.com/example/project.git")
                args = (*args[:-2], str(external), args[-1])
            return original(repo, *args)

        with patch.object(u, "git", local_clone):
            for value in ("first", "second"):
                (skill / "references/example.md").write_text(value)
                commit(external)
                if value == "second":
                    with self.assertRaisesRegex(ValueError, "Preview changed"):
                        self.sync(expect=previous)
                    self.assertEqual((self.dest / "demo/references/example.md").read_text(), "first")
                previous = self.sync(False).split("Preview ID: ")[1].splitlines()[0]
                self.sync(expect=previous)
                self.assertEqual((self.dest / "demo/references/example.md").read_text(), value)
            (skill / "SKILL.md").unlink()
            commit(external)
            with self.assertRaisesRegex(ValueError, "missing SKILL.md"):
                self.sync()
        self.local.write_text("[]")
        self.sync()
        self.assertTrue((self.dest / "demo/SKILL.md").exists())

    def test_full_update_uses_incoming_files_and_stops_on_dirty_checkout(self):
        origin = self.root
        u.git(origin, "init", "-b", "main")
        commit(origin)
        self.root = self.base / "consumer"
        u.git(self.base, "clone", str(origin), str(self.root))
        path = Path("skills") / u.BUILTIN / "SKILL.md"
        (origin / path).write_text("incoming")
        commit(origin)
        preview = self.sync(False, False).split("Preview ID: ")[1].splitlines()[0]
        (origin / "extra.md").write_text("next")
        commit(origin)
        with self.assertRaisesRegex(ValueError, "Preview changed"):
            self.sync(True, False, expect=preview)
        self.assertNotEqual((self.root / path).read_bytes(), b"incoming")
        self.assertFalse(self.dest.exists())
        self.sync(True, False)
        self.assertEqual((self.root / path).read_bytes(), b"incoming")
        self.assertEqual(self.installed.read_bytes(), b"incoming")
        (self.root / path).write_text("local edit")
        with self.assertRaisesRegex(ValueError, "Local changes"):
            self.sync(True, False)
        self.assertEqual((self.root / path).read_text(), "local edit")

    def test_preview_binds_installed_state_and_refreshes_revision(self):
        self.local.write_text(json.dumps([self.source]))

        def offline(item, checkout, stage):
            (stage / "SKILL.md").write_text("same")
            if rev == "B":
                (stage / "extra.md").write_text("added by B")
            return rev, set()

        with patch.object(u, "download", offline):
            rev = "A"
            self.sync()
            rev = "C"
            expected = self.sync(False).split("Preview ID: ")[1].splitlines()[0]
            rev = "B"
            self.sync()
            rev = "C"
            with self.assertRaisesRegex(ValueError, "Preview changed"):
                self.sync(expect=expected)
            self.assertTrue((self.dest / "demo/extra.md").is_file())
            self.sync()
            rev = "D"
            self.sync()
            self.assertEqual(json.loads((self.dest / "demo" / u.MARKER).read_bytes())["revision"], "D")


    def test_offline_lock_restore_and_corruption(self):
        self.local.write_text(json.dumps([self.source]))
        lock = self.base / "skills.lock.json"

        def offline(item, checkout, stage):
            (stage / "SKILL.md").write_text("original")
            return "first", {"SKILL.md"}

        with contextlib.redirect_stdout(io.StringIO()), patch.object(u, "download", offline):
            u.update(self.root, self.dest, skills_only=True, save_lock=lock)
            self.assertFalse(self.dest.exists())
            with self.assertRaises(FileExistsError):
                u.update(self.root, self.dest, skills_only=True, save_lock=lock)
        with contextlib.redirect_stdout(io.StringIO()), patch.object(u, "git", side_effect=AssertionError):
            self.local.write_text("[]")
            (self.root / "skills" / u.BUILTIN / "SKILL.md").write_text("new version")
            self.sync()
            self.assertEqual(self.installed.read_text(), "new version")
            self.assertFalse((self.dest / "demo").exists())
            u.update(self.root, self.dest, apply=True, restore_lock=lock)
            self.assertEqual((self.dest / "demo/SKILL.md").read_text(), "original")
            self.assertNotEqual(self.installed.read_text(encoding="utf-8"), "new version")
            data = json.loads(lock.read_bytes())
            self.assertTrue(data["skills"]["demo"]["files"]["SKILL.md"].endswith("+x"))
            data["skills"]["demo"]["content"]["SKILL.md"] = "YWJj"
            lock.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "checksum"):
                u.update(self.root, self.base / "other", apply=True, restore_lock=lock)
            self.assertFalse((self.base / "other").exists())
