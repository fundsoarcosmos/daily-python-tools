"""找出业务值不变假设下统一相差给定倍数的整组有效数值。"""
from _core import run

def audit(a,b,column,factor):
    ks=a.keys() & b.keys()
    from decimal import Decimal
    f=Decimal(factor)
    if not f.is_finite() or f<=0 or f==1: raise ValueError("倍数须为非 1 的有限正值")
    pairs=[]
    for k in ks:
        x,y=Decimal(a[k][column]),Decimal(b[k][column])
        if not x.is_finite() or not y.is_finite(): raise ValueError("须为有限数值")
        if x!=0: pairs.append((k,x,y))
    return sorted(k for k,x,y in pairs) if len(pairs)>=2 and all(x*f==y for _,x,y in pairs) else []

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"],["factor","预期倍率"]])
