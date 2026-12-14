"""报告新版中以分隔符拼成的复合键文本相同，但组成字段边界改变。"""
from _core import run

def audit(a,b,left,right,sep):
    ks=a.keys() & b.keys()
    if not sep: raise ValueError("分隔符不能为空")
    return sorted(k for k in ks if (a[k][left],a[k][right])!=(b[k][left],b[k][right])
                  and sep.join((a[k][left],a[k][right]))==sep.join((b[k][left],b[k][right])))

if __name__ == "__main__":
    run(__doc__, audit, [["left","要核对的列名"],["right","要核对的列名"],["sep","拼接分隔符"]])
