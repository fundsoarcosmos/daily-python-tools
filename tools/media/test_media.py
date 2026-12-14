"""用实际命令行入口核对每个媒体工具。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class MediaCLITests(unittest.TestCase):
    def test_all_media_tools(self):
        root = Path(__file__).resolve().parent
        scripts = [p for p in sorted(root.glob("*.py")) if not p.name.startswith(("test_", "_"))]
        self.assertEqual(len(scripts), 18)
        with tempfile.TemporaryDirectory() as folder:
            fixture = Path(folder) / "sample.json"
            for script in scripts:
                def run(arg):
                    return subprocess.run([sys.executable, str(script), str(arg)],
                                          capture_output=True, text=True, timeout=5)
                with self.subTest(tool=script.name):
                    self.assertEqual(run("--self-test").returncode, 0)
                    example = run("--example")
                    self.assertEqual(example.returncode, 0)
                    fixture.write_text(example.stdout, encoding="utf-8")
                    result = run(fixture)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertTrue(json.loads(result.stdout))
                    fixture.write_text('{"x":1,"x":2}', encoding="utf-8")
                    self.assertEqual(run(fixture).returncode, 2)


if __name__ == "__main__":
    unittest.main()
