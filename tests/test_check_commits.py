import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import check_commits


class SecretScanTests(unittest.TestCase):
    def test_flags_token_shapes(self):
        self.assertTrue(list(check_commits.secret_hits("key = 'ghp_" + "a" * 36 + "'")))
        self.assertTrue(list(check_commits.secret_hits("-----BEGIN " + "PRIVATE KEY-----")))
        self.assertTrue(list(check_commits.secret_hits("api_" + 'key = "abcd1234efgh5678"')))

    def test_ignores_prose_and_placeholders(self):
        self.assertFalse(list(check_commits.secret_hits("token 预算与密钥扫描说明")))
        self.assertFalse(list(check_commits.secret_hits("api_" + 'key = "your-example-key-here"')))

    def test_placeholder_does_not_hide_second_assignment(self):
        line = 'token = "your-example-key-here" ' + "api_" + 'key = "abcd1234efgh5678"'
        self.assertEqual(list(check_commits.secret_hits(line)), ["assigned secret"])

    def test_attribution_trailers(self):
        self.assertTrue(check_commits.ATTRIBUTION.search("fix: x\n\nCo-authored-by: Bot <b@x>"))
        self.assertFalse(check_commits.ATTRIBUTION.search("docs: 记录 Codex 评估结论"))


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.repo = Path(work.name)
        self.git("init", "-b", "main")
        self.base = self.commit("baseline")
        self.value = "ghp_" + "a" * 36

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=han", "-c", "user.email=han@localhost",
             "-c", "commit.gpgsign=false", *args], cwd=self.repo, encoding="utf-8"
        ).strip()

    def commit(self, body, author="han <han@localhost>"):
        (self.repo / "示例.md").write_text(body + "\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "--author", author, "-m", "fixture")
        return self.git("rev-parse", "HEAD")

    def scan(self, status, *args):
        result = subprocess.run([sys.executable, str(Path(check_commits.__file__).resolve()), *args],
                                cwd=self.repo, encoding="utf-8", capture_output=True,
                                env={**os.environ, "PYTHONUTF8": "1"})
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertNotIn(self.value, result.stderr)
        return result.stderr

    def test_intermediate_and_zero_base(self):
        self.commit(self.value)
        self.commit("removed")
        for base in [self.base, "0" * 40]:
            self.assertIn("示例.md", self.scan(1, "--since", base))
        self.scan(0, "--all")

    def test_unicode_and_placeholder_scope(self):
        self.commit("++ " + self.value + " # example")
        self.assertIn("示例.md", self.scan(1, "--all"))
        self.assertIn("示例.md", self.scan(1, "--since", self.base))

    def test_external_and_maintenance_authors(self):
        external = self.commit("contribution", "Guest <guest@example.invalid>")
        self.scan(0, "--since", self.base)
        self.scan(1, "--since", self.base, "--maintenance")
        self.commit("maintenance", "Other <han@localhost>")
        self.assertIn("author", self.scan(1, "--since", external))

    def test_branch_uses_common_ancestor(self):
        self.commit(self.value)
        self.commit("clean")
        self.git("switch", "-c", "feature")
        self.commit("new")
        args = ("--since", "0" * 40, "--branch-base", "main")
        self.scan(0, *args)
        self.commit(self.value)
        self.commit("removed")
        self.scan(1, *args)

    def test_merge_resolution_is_scanned(self):
        self.git("switch", "-c", "feature")
        self.commit("feature")
        self.git("switch", "main")
        self.git("merge", "--no-ff", "--no-commit", "feature")
        self.commit(self.value)
        self.assertIn("示例.md", self.scan(1, "--since", self.base))

    def test_bad_explicit_base(self):
        self.scan(1, "--since", "f" * 40)


if __name__ == "__main__":
    unittest.main()
