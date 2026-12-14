"""找出旧版空白分组标签在新版中被前一行的明确标签填充。"""
from _core import run

def audit(a,b,column):
    ks=a.keys() & b.keys()
    previous=""
    out=[]
    for k,row in a.items():
        value=row[column]
        if value: previous=value
        elif previous and k in b and b[k][column]==previous: out.append(k)
    return out

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"]])
