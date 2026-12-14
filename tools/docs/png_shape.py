"""查找不变的 Markdown 图片引用背后的 PNG 画布尺寸变化。"""
from _doc_core import png_shape, run

if __name__ == "__main__":
    raise SystemExit(run(png_shape, __doc__, tree=True))
