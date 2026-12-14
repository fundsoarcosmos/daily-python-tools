"""通过命令行检查引用改指以及不应报告的情形。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class DriftCLI(unittest.TestCase):
    def run_case(self, after, old_blocks=None, new_blocks=None):
        cite = {"t": "Para", "c": [{"t": "Cite", "c": [[{"citationId": "paper"}], []]}]}
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            args = []
            for idx, value in enumerate((
                {"blocks": old_blocks if old_blocks is not None else [cite]},
                {"blocks": new_blocks if new_blocks is not None else [cite]},
                [{"id": "paper", "DOI": "10.1234/old"}], after,
            )):
                path = root / f"{idx}.json"
                path.write_text(json.dumps(value), encoding="utf-8")
                args.append(str(path))
            return subprocess.run([sys.executable, str(Path(__file__).with_name("citation_doi_drift.py")), *args],
                                  capture_output=True, text=True, timeout=5)

    def test_changed(self):
        result = self.run_case([{"id": "paper", "DOI": "10.1234/new"}])
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)[0]["新DOI"], "10.1234/new")

    def test_normalized(self):
        result = self.run_case([{"id": "paper", "DOI": "https://doi.org/10.1234/OLD"}])
        self.assertEqual((result.returncode, json.loads(result.stdout)), (0, []))

    def test_unaligned(self):
        result = self.run_case([{"id": "paper", "DOI": "10.1234/new"}], new_blocks=[])
        self.assertEqual((result.returncode, json.loads(result.stdout)), (0, []))

    def test_duplicate_ids(self):
        result = self.run_case([{"id": "paper"}, {"id": "paper"}])
        self.assertEqual(result.returncode, 2)
        self.assertIn("重复", result.stderr)


if __name__ == "__main__":
    unittest.main()
