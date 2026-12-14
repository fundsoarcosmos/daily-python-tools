"""通过实际 CLI 验证每项发现和无变化的退出码。"""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).parent


def basic(old, new):
    return {"doc.md": old}, {"doc.md": new}, "doc.md", "doc.md"


def case(old, new):
    return basic(old, new), basic(old, old)


def png(x, y):
    return b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", x, y)


def trees(tool):
    if tool == "link_retarget":
        doc = "[安装](guide.md#安装)\n"
        old = {"doc.md": doc, "guide.md": "## 安装\n\n原步骤\n"}
        new = dict(old, **{"guide.md": "## 安装\n\n新步骤\n\n## 安装\n\n原步骤\n"})
        neutral = dict(old, **{"guide.md": "## 其他\n\n新步骤\n\n## 安装\n\n原步骤\n"})
    elif tool in ("image_bytes", "png_shape"):
        doc = "![图片](a.png)\n"
        old = {"doc.md": doc, "a.png": png(10, 20)}
        new = dict(old, **{"a.png": png(20, 20)})
        neutral = old
    elif tool == "include_tags":
        old = {"doc.md": "include::src.txt[tag=片段]\n",
               "src.txt": "// tag::片段[]\n旧内容\n// end::片段[]\n"}
        new = dict(old, **{"src.txt": old["src.txt"].replace("旧内容", "新内容")})
        neutral = dict(old, **{"src.txt": "不包含此行\n" + old["src.txt"]})
    elif tool == "sample_marker":
        marker = "<!-- sample-from: src.txt; sha256: " + hashlib.sha256(b"before").hexdigest() + " -->"
        old, new = {"doc.md": marker, "src.txt": b"before"}, {"doc.md": marker, "src.txt": b"after"}
        neutral = old
    elif tool == "relocated_links":
        doc = "[说明](a.md)"
        old, new = {"doc.md": doc, "a.md": "旧"}, {"sub/doc.md": doc, "sub/a.md": "新"}
        return (old, new, "doc.md", "sub/doc.md"), (old, old, "doc.md", "doc.md")
    else:
        raise ValueError(tool)
    return (old, new, "doc.md", "doc.md"), (old, neutral, "doc.md", "doc.md")


PAIRS = {
    "ref_target": case("[链接][例]\n[例]: old.md\n", "[链接][例]\n[例]: new.md\n"),
    "fenced_language": case("~~~text\nx = 1\n~~~\n", "~~~python\nx = 1\n~~~\n"),
    "task_reset": case("- [x] 完成\n- [ ] 其余\n", "- [ ] 完成\n- [x] 其余\n"),
    "table_columns": case("| A | B |\n|---|---|\n| 1 | 2 |\n", "| B | A |\n|---|---|\n| 1 | 2 |\n"),
    "abbreviation": case("CPU 用法\n*[CPU]: 释义甲\n", "CPU 用法\n*[CPU]: 释义乙\n"),
    "rst_target": case("参见 ref_\n\n.. _ref: https://example.org/old\n",
                       "参见 ref_\n\n.. _ref: https://example.org/new\n"),
    "footnote": case("结论[^a]\n[^a]: 之前\n", "结论[^a]\n[^a]: 之后\n"),
    "duplicate_row_swap": case("| K | V |\n|---|---|\n| a | 1 |\n| a | 2 |\n",
                               "| K | V |\n|---|---|\n| a | 2 |\n| a | 1 |\n"),
    "ordinal_drift": case("参见步骤 deploy#2\n\n<!-- 步骤: deploy -->\n1. 甲\n2. 乙\n",
                          "参见步骤 deploy#2\n\n<!-- 步骤: deploy -->\n1. 甲\n2. 丙\n3. 乙\n"),
    "quote_attribution": case("> 相同的引用\n> — 甲\n", "> 相同的引用\n> — 乙\n"),
    "alert_kind": case("> [!NOTE]\n> 提示正文\n", "> [!WARNING]\n> 提示正文\n"),
    "details_default": case("<details>\n<summary>摘要</summary>\n</details>\n",
                            "<details open>\n<summary>摘要</summary>\n</details>\n"),
}
TREE = {"link_retarget", "relocated_links", "image_bytes", "include_tags", "png_shape", "sample_marker"}


class DocumentCommands(unittest.TestCase):
    def test_commands(self):
        for tool, cases in dict(PAIRS, **{key: trees(key) for key in TREE}).items():
            for expected, (left, right, n1, n2) in zip((1, 0), cases):
                with self.subTest(tool=tool, exit=expected), tempfile.TemporaryDirectory() as tmp:
                    roots = [Path(tmp) / "old", Path(tmp) / "new"]
                    for root, files in zip(roots, (left, right)):
                        for name, blob in files.items():
                            path = root / name
                            path.parent.mkdir(parents=True, exist_ok=True)
                            path.write_bytes(blob if isinstance(blob, bytes) else blob.encode())
                    args = [*roots, n1, n2] if tool in TREE else [roots[0] / n1, roots[1] / n2]
                    p = subprocess.run([sys.executable, str(ROOT / (tool + ".py")), *map(str, args)],
                                       check=False, capture_output=True, text=True)
                    self.assertEqual(p.returncode, expected, p.stderr)
                    rows = json.loads(p.stdout)
                    self.assertEqual(bool(rows), bool(expected), p.stdout)

    def test_input_read_error(self):
        p = subprocess.run([sys.executable, str(ROOT / "footnote.py"), "/missing", "/missing"],
                           check=False, capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()

