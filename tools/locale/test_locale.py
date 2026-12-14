"""从命令行实际运行每个本地化助手，验证命中、不命中及非法输入。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class CLITests(unittest.TestCase):
    def test_all(self):
        cases = json.loads((HERE / 'fixtures.json').read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'input.json'
            for name, (positive, negative) in cases.items():
                with self.subTest(tool=name):
                    command = [sys.executable, str(HERE / (name + '.py')), str(src)]
                    for data, expected in ((positive, True), (negative, False)):
                        src.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
                        run = subprocess.run(command, capture_output=True, text=True, check=False)
                        self.assertEqual(run.returncode, 0, run.stderr)
                        self.assertIsInstance(json.loads(run.stdout), list)
                        self.assertEqual(bool(json.loads(run.stdout)), expected)
                    src.write_text('{', encoding='utf-8')
                    run = subprocess.run(command, capture_output=True, text=True, check=False)
                    self.assertEqual(run.returncode, 2, run.stderr)


if __name__ == '__main__':
    unittest.main()
