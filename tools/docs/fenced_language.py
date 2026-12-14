"""查找内容没变但语法高亮标记变化的代码围栏。"""
from _doc_core import fenced_language, run

if __name__ == "__main__":
    raise SystemExit(run(fenced_language, __doc__, tree=False))
