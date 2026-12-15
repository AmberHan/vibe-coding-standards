import tempfile
import unittest
from pathlib import Path

from tools.check_docs import check_references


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
