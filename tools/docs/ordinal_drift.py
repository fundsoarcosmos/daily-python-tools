"""查找引用编号仍存在但指向不同内容的文档步骤。"""
from _doc_core import ordinal_drift, run

if __name__ == "__main__":
    raise SystemExit(run(ordinal_drift, __doc__, tree=False))
