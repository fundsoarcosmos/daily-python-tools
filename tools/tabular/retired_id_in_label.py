"""找出旧版中刚消失的键，以新版新标签身份出现在记录上的情况。"""
from _core import run

def audit(a,b,label):
    ks=a.keys() & b.keys()
    retired=a.keys()-b.keys()
    return sorted(k for k in ks if b[k][label] in retired and a[k][label]!=b[k][label])

if __name__ == "__main__":
    run(__doc__, audit, [["label","要核对的列名"]])
