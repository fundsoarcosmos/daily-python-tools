"""核对工具数量并运行各目录的测试。"""
from pathlib import Path
import subprocess
import sys


EXPECTED = {"docs": 18, "tabular": 18, "locale": 18, "build": 18,
            "research": 18, "media": 18, "refs": 1}


def main():
    root = Path(__file__).resolve().parent
    for group, expected in EXPECTED.items():
        folder = root / group
        files = [p for p in folder.glob("*.py")
                 if not p.name.startswith(("_", "test_"))]
        if len(files) != expected:
            raise SystemExit(f"{group}：预期 {expected} 个入口，找到 {len(files)} 个")
        for p in files:
            result = subprocess.run([sys.executable, str(p), "--help"], capture_output=True, timeout=10)
            if result.returncode or not result.stdout:
                raise SystemExit(f"无法运行帮助说明：{p.name} {result.stderr.decode(errors='replace')}")
        tests = sorted(folder.glob("test_*.py"))
        if not tests:
            raise SystemExit(f"{group}：找不到测试文件")
        for case in tests:
            subprocess.run([sys.executable, str(case)], cwd=folder, check=True, timeout=180)
        print(f"{group}：{len(files)} 个工具入口与测试通过", flush=True)
    print(f"合计：{sum(EXPECTED.values())} 个工具。")


if __name__ == "__main__":
    main()
