"""发现两条记录在新版中交换次级标识，却维持了原有标识集合。"""
from collections import Counter
from _core import run


def audit(before, after, column):
    old = Counter(r[column] for r in before.values())
    new = Counter(r[column] for r in after.values())
    keys = before.keys() & after.keys()
    owners = {before[k][column]: k for k in keys if old[before[k][column]] == 1}
    pairs = []
    for k in sorted(keys):
        a, b = before[k][column], after[k][column]
        peer = owners.get(b)
        if a != b and peer is not None and k < peer and after[peer][column] == a and new[a] == new[b] == 1:
            pairs.append([k, peer])
    return pairs


if __name__ == "__main__":
    run(__doc__, audit, [("column", "应当保持归属的次级标识列")])
