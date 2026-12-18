import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.check_docs import check_references, documentation_files


class ReferenceTests(unittest.TestCase):
    def errors(self, text):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve()
            (root / "docs").mkdir()
            page = root / "docs" / "guide.md"
            page.write_text(text, encoding="utf-8")
            (root / "README.md").write_text("# 使用说明\n## Try this\n", encoding="utf-8")
            return list(check_references(page, root))

    def test_links_and_project_examples(self):
        self.assertEqual(self.errors(
            "# Intro\n[here](#intro) [使用](../README.md#使用说明) [try](../README.md#try-this)\n"
            "`docs/guide.md` `scripts/verify.sh`\n```md\n[example](other.md)\n```\n"
        ), [])

    def test_bad_references(self):
        for ref in ("`docs/skill-evaluation.md`", "[bad](missing.md)",
                    "[bad](../README.md#gone)", "[bad](#missing)",
                    "```md\n# Example\n```\n[bad](#example)"):
            with self.subTest(ref=ref):
                self.assertEqual(len(self.errors(ref)), 1)


    def test_titles_references_and_fences(self):
        for link in ('[doc](missing.md "Title")', '[doc][Key]\n\n[key]: missing.md',
                     '[doc][]\n\n[doc]: <missing.md>', '[bad](file(1).md)'):
            with self.subTest(link=link):
                self.assertEqual(len(self.errors(link)), 1)
        self.assertEqual(self.errors('~~~md\n[demo](missing.md)\n~~~\n[ok](../README.md "Home")'), [])

    def test_defined_and_undefined_reference_labels(self):
        self.assertEqual(self.errors('[home][Key]\n\n[key]: ../README.md "Title"'), [])
        self.assertEqual(len(self.errors('[link][undefined]')), 1)

    def test_document_scope_respects_git_ignores(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / ".github").mkdir()
            pr = root / ".github/PULL_REQUEST_TEMPLATE.md"
            pr.touch()
            page = root / "new.md"
            page.touch()
            self.assertCountEqual(documentation_files(root), [pr, page])
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / ".gitignore").write_text("private.md\n")
            (root / "private.md").touch()
            self.assertCountEqual(documentation_files(root), [pr, page])
