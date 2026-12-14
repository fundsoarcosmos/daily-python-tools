"""查找正文不变但由已完成变为未完成的 Markdown 任务。"""
from _doc_core import task_reset, run

if __name__ == "__main__":
    raise SystemExit(run(task_reset, __doc__, tree=False))
