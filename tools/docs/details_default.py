"""查找摘要不变但默认展开行为变了的 details 块。"""
from _doc_core import details_default, run

if __name__ == "__main__":
    raise SystemExit(run(details_default, __doc__, tree=False))
