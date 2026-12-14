"""查找 AsciiDoc 固定 tag 引用所包含的片段变化。"""
from _doc_core import include_tags, run

if __name__ == "__main__":
    raise SystemExit(run(include_tags, __doc__, tree=True))
