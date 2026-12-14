"""找出新版新增键复用刚消失的历史键的指定业务签名。"""
from _core import run

def audit(a,b,column):
    ks=a.keys() & b.keys()
    from collections import Counter
    old=Counter(a[k][column] for k in a.keys()-b.keys() if a[k][column])
    return sorted(k for k in b.keys()-a.keys() if old[b[k][column]]==1)

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"]])
