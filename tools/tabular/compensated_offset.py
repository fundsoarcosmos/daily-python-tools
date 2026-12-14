"""标出业务分区内恰好两条金额一增一减、恰巧抵消而总额不变的组。"""
from _core import run

def audit(a,b,group,amount):
    ks=a.keys() & b.keys()
    from decimal import Decimal
    from collections import defaultdict
    old_members, new_members = defaultdict(set), defaultdict(set)
    for k, row in a.items():
        old_members[row[group]].add(k)
    for k, row in b.items():
        new_members[row[group]].add(k)
    groups={}
    for k in ks:
        if a[k][group]!=b[k][group]: continue
        x,y=Decimal(a[k][amount]),Decimal(b[k][amount])
        if not x.is_finite() or not y.is_finite(): raise ValueError("金额必须为有限数值")
        if x!=y: groups.setdefault(a[k][group],[]).append(y-x)
    return sorted(g for g,v in groups.items() if len(v)==2 and sum(v)==0 and old_members[g] == new_members[g])

if __name__ == "__main__":
    run(__doc__, audit, [["group","要核对的列名"],["amount","要核对的列名"]])
