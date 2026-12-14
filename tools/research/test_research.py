"""核对研究工具的自测入口和无效 JSON 退出码。"""
from pathlib import Path
import subprocess
import sys
import unittest


class ResearchCLITests(unittest.TestCase):
    def test_all_research_tools(self):
        root = Path(__file__).resolve().parent
        scripts = [p for p in sorted(root.glob("*.py")) if not p.name.startswith(("test_", "_"))]
        self.assertEqual(len(scripts), 18)
        for script in scripts:
            with self.subTest(tool=script.name):
                args = [sys.executable, str(script)]
                passed = subprocess.run([*args, "--self-test"], capture_output=True, text=True, timeout=5)
                self.assertEqual(passed.returncode, 0, passed.stderr)
                self.assertIn("通过 2 个", passed.stdout)
                malformed = subprocess.run(args, input="{", capture_output=True, text=True, timeout=5)
                self.assertEqual(malformed.returncode, 2, malformed.stderr)


if __name__ == "__main__":
    unittest.main()
