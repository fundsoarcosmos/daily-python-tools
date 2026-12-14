"""查找正文仍引用的 reStructuredText 命名链接改指。"""
from _doc_core import rst_target, run

if __name__ == "__main__":
    raise SystemExit(run(rst_target, __doc__, tree=False))
