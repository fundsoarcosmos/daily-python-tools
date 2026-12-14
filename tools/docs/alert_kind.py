"""查找正文相同但等级变化的 GitHub Markdown 提示块。"""
from _doc_core import alert_kind, run

if __name__ == "__main__":
    raise SystemExit(run(alert_kind, __doc__, tree=False))
