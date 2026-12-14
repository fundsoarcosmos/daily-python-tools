"""查找仍被引用但正文改变的单行 Markdown 脚注。"""
from _doc_core import footnote, run

if __name__ == "__main__":
    raise SystemExit(run(footnote, __doc__, tree=False))
