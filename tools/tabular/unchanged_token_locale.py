"""在两份导出原始金额字符串不变时，报告仅因地区小数规则变化造成的数值差异。"""
from _core import run

def audit(a,b,column):
    ks=a.keys() & b.keys()
    from decimal import Decimal
    import re
    out=[]
    for k in ks:
        x=a[k][column]
        if x==b[k][column] and re.fullmatch(r"[+-]?\d{1,3}[.,]\d{3}",x):
            a1=Decimal(x.replace(",","")); b1=Decimal(x.replace(".","").replace(",","."))
            if a1!=b1: out.append(k)
    return sorted(out)

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"]])
