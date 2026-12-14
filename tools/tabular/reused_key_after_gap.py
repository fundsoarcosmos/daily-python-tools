"""比对三版导出，识别曾消失后复用却关联到不同持久标识的键。"""
from _core import load, run


def audit(a, b, identity, middle, middle_key):
    gaps = (a.keys() & b.keys()) - load(middle, middle_key).keys()
    return sorted(k for k in gaps if a[k][identity] and b[k][identity] and a[k][identity]!=b[k][identity])


if __name__ == "__main__":
    run(__doc__, audit, [("identity", "持久标识列名"),
                         ("middle", "中间版文件路径"), ("middle_key", "中间版唯一键列名")])
