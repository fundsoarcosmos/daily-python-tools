"""查找带源码哈希标记的示例由同步变为过时。"""
from _doc_core import sample_marker, run

if __name__ == "__main__":
    raise SystemExit(run(sample_marker, __doc__, tree=True))
