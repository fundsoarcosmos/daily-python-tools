"""报告旧版一个完整分组恰好映射单一类别、新版仅一条记录改变类别的键。"""
from _core import run

def audit(a,b,group,category):
    ks=a.keys() & b.keys()
    groups={}
    for k in ks:
        if a[k][group]==b[k][group]:
            groups.setdefault(a[k][group],[]).append(k)
    out=[]
    for members in groups.values():
        old={a[k][category] for k in members}
        changed=[k for k in members if a[k][category]!=b[k][category]]
        if len(old)==len(changed)==1 and len(members)>=2: out+=changed
    return sorted(out)

if __name__ == "__main__":
    run(__doc__, audit, [["group","要核对的列名"],["category","要核对的列名"]])
