"""检查仍有效的 Markdown 同名标题锚点被悄悄改指。"""
from _doc_core import link_retarget, run

if __name__ == "__main__":
    raise SystemExit(run(link_retarget, __doc__, tree=True))
