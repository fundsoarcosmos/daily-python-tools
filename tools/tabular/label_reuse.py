"""在标签仍唯一且文本不变时，找出其跨版本归属 ID 转移。"""
from collections import defaultdict
from _core import run


def audit(before, after, label):
    def reverse(table):
        choices = defaultdict(list)
        for key, row in table.items():
            if row[label]:
                choices[row[label]].append(key)
        return choices
    a, b = reverse(before), reverse(after)
    return [{"标签": label, "旧归属": a[label][0], "新归属": b[label][0]}
            for label in sorted(a.keys() & b.keys())
            if len(a[label]) == len(b[label]) == 1 and a[label] != b[label]]


if __name__ == "__main__":
    run(__doc__, audit, [("label", "下游用来定位记录的标签列")])
