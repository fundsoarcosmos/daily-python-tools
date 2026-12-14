"""查找 alt 和路径都没变但文件字节已变化的相对图片链接。"""
from _doc_core import image_bytes, run

if __name__ == "__main__":
    raise SystemExit(run(image_bytes, __doc__, tree=True))
