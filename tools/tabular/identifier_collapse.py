"""报告新版科学计数法字符串吞并了旧版不同的数字标识。"""
from _core import run

def audit(a,b,column):
    ks=a.keys() & b.keys()
    import re
    groups={}
    for k in ks:
        x,y=a[k][column],b[k][column]
        if re.fullmatch(r"\d+",x) and re.fullmatch(r"\d+(?:\.\d+)?[eE][+-]?\d+",y):
            groups.setdefault(y,set()).add(x)
    return sorted(y for y, olds in groups.items() if len(olds)>1)

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"]])
