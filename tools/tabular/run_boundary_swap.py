"""找出新版中重复业务组的首条稳定键改变、组成员仍完全相同的情况。"""
from _core import run

def audit(a,b,group):
    ks=a.keys() & b.keys()
    def group_keys(table):
        result={}
        for k,row in table.items():
            result.setdefault(row[group],[]).append(k)
        return result
    x,y=group_keys(a),group_keys(b)
    return sorted(g for g in x.keys()&y.keys() if x[g][0]!=y[g][0] and set(x[g])==set(y[g]))

if __name__ == "__main__":
    run(__doc__, audit, [["group","要核对的列名"]])
