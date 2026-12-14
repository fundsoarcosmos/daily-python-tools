"""发现旧版中相同的值在新版中分化为多个原样值，但 Unicode 规范化后仍相同。"""
from _core import run

def audit(a,b,column):
    ks=a.keys() & b.keys()
    import unicodedata
    groups={}
    for k in ks:
        old,new=a[k][column],b[k][column]
        if unicodedata.normalize("NFC",old)==unicodedata.normalize("NFC",new):
            groups.setdefault(old,set()).add(new)
    return sorted(x for x, variants in groups.items() if len(variants)>1)

if __name__ == "__main__":
    run(__doc__, audit, [["column","要核对的列名"]])
