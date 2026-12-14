"""找出新版日期解析把旧版日期的日月对换但年份不变的记录。"""
from _core import run

def audit(a,b,column):
    ks=a.keys() & b.keys()
    from datetime import date
    out=[]
    for k in ks:
        x,y=date.fromisoformat(a[k][column]),date.fromisoformat(b[k][column])
        if x!=y and (x.year,x.month,x.day)==(y.year,y.day,y.month): out.append(k)
    return sorted(out)

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"]])
