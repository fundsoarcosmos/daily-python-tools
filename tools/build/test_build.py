"""运行每个工具的正常、边界及不可解析的输入。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))


class TestBuildTools(unittest.TestCase):
    def test_cli(self):
        self.assertEqual(len(CASES), 18)
        for spec in CASES:
            name = spec["name"]
            for key, expected in [("normal", spec["expected"]), ("edge", []), ("bad", None)]:
                with self.subTest(tool=name, fixture=key), tempfile.TemporaryDirectory() as tmp:
                    source = Path(tmp) / "清单.json"
                    source.write_text("{" if key == "bad" else json.dumps(spec[key]), encoding="utf-8")
                    result = subprocess.run([sys.executable, str(ROOT / f"{name}.py"), str(source)],
                                            text=True, encoding="utf-8", capture_output=True, timeout=5)
                    if key == "bad":
                        self.assertEqual(result.returncode, 2)
                        self.assertIn("无法读取", result.stderr)
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)


if __name__ == "__main__":
    unittest.main()
