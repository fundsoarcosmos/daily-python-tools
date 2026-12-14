"""查找 Markdown 表中同键但不同内容的行发生互换。"""
from _doc_core import duplicate_row_swap, run

if __name__ == "__main__":
    raise SystemExit(run(duplicate_row_swap, __doc__, tree=False))
