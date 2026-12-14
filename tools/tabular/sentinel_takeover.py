"""找出原来有实际内容、现在被指定哨兵值覆盖的记录。"""
from _core import run

def audit(a,b,column,sentinel):
    ks=a.keys() & b.keys()
    return sorted(k for k in ks if a[k][column] not in ("",sentinel) and b[k][column]==sentinel)

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"],["sentinel","哨兵文本"]])
