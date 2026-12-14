"""查找文档移动后改指另一现存文件的相对链接。"""
from _doc_core import relocated_links, run

if __name__ == "__main__":
    raise SystemExit(run(relocated_links, __doc__, tree=True))
