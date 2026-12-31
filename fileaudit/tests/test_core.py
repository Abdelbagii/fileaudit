import tempfile
import unittest
from pathlib import Path

from fileaudit.core import audit
from fileaudit.__main__ import main


class AuditTests(unittest.TestCase):
    def test_duplicates_and_summary(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a.txt").write_bytes(b"same")
            (root / "b.txt").write_bytes(b"same")
            (root / "c.txt").write_bytes(b"else")
            (root / ".git").mkdir()
            (root / ".git" / "ignored.txt").write_bytes(b"same")
            report = audit(root, top=2, min_size=4)
            self.assertEqual(report["file_count"], 3)
            self.assertEqual(report["total_bytes"], 12)
            self.assertEqual(report["duplicates"][0]["paths"], ["a.txt", "b.txt"])
            self.assertEqual(report["duplicates"][0]["wasted_bytes"], 4)
            self.assertEqual(report["extensions"][".txt"], {"count": 3, "bytes": 12})
            self.assertEqual(len(report["largest_files"]), 2)

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output = root.parent / (root.name + ".json")
            try:
                self.assertEqual(main([str(root), "--format", "json", "--output", str(output)]), 0)
                self.assertIn('"file_count": 0', output.read_text(encoding="utf-8"))
            finally:
                output.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()

