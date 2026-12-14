"""查找仍在正文出现但释义改变的 Markdown 缩略语。"""
from _doc_core import abbreviation, run

if __name__ == "__main__":
    raise SystemExit(run(abbreviation, __doc__, tree=False))
