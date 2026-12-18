import unittest

from tools.check_ownership import conflicts


class OwnershipTests(unittest.TestCase):
    def test_shared_reads_and_overlapping_writes(self):
        tasks = [{"id": "A", "read": ["rules.md"], "write": ["src/a.py"]},
                 {"id": "B", "read": ["rules.md"], "write": []}]
        self.assertEqual(conflicts(tasks), [])
        tasks[1]["write"].append(r".\SRC\a.py")
        self.assertIn("src/a.py", conflicts(tasks)[0])
        tasks[1]["write"] = ["rules.md"]
        self.assertIn("rules.md", conflicts(tasks)[0])

    def test_invalid_batch(self):
        task = {"id": "A", "read": [], "write": []}
        for batch in ([], [task, task], [dict(task, write=["../other"])],
                      [dict(task, write="file")], [dict(task, write=["src/*"])]):
            with self.assertRaises(ValueError):
                conflicts(batch)
