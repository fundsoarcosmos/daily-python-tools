"""查找 Markdown 引文未变但署名变了的记录。"""
from _doc_core import quote_attribution, run

if __name__ == "__main__":
    raise SystemExit(run(quote_attribution, __doc__, tree=False))
