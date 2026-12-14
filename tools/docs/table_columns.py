"""查找数据行未移动但表头顺序错位的 Markdown 表格。"""
from _doc_core import table_columns, run

if __name__ == "__main__":
    raise SystemExit(run(table_columns, __doc__, tree=False))
