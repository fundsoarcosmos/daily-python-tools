"""查找仍被正文采用的 Markdown 引用定义地址变化。"""
from _doc_core import ref_target, run

if __name__ == "__main__":
    raise SystemExit(run(ref_target, __doc__, tree=False))
