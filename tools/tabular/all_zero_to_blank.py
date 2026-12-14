"""指出旧版曾有非零值但此次仅零值被批量转成空白的字段。"""
from _core import run

def audit(a,b,column):
    ks=a.keys() & b.keys()
    out=[k for k in ks if a[k][column]=="0" and b[k][column]==""]
    return sorted(out) if any(a[k][column] not in ("","0") and a[k][column]==b[k][column] for k in ks) else []

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"]])
