"查找不改标签名却改变祖先路径的分类"

import argparse
import json
import math
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
from itertools import product
from fractions import Fraction


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(x):
    require(type(x) is int, "参数必须是整数")
    return x


def decimal(x):
    require(type(x) in (str, int, float), "分数必须是数值或十进制字符串")
    y = Decimal(str(x))
    require(y.is_finite(), "分数必须有限")
    return y


def stable(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))


def distinct(xs):
    require(len(xs) == len(set(xs)), "数据中有重复标识")
    return xs


TITLE = "查找不改标签名却改变祖先路径的分类"
SCHEMA = "对象，before/after 字典键为稳定标签码，值为 [标签名,上级码或 null]"

def audit(d):
    def paths(tree):
        out={}
        for node in tree:
            seen={node}
            chain=[]
            parent=tree[node][1]
            while parent is not None:
                require(parent in tree and parent not in seen,"分类存在缺失父节点或循环")
                seen.add(parent)
                chain.append(parent)
                parent=tree[parent][1]
            out[node]=chain[::-1]
        return out
    a,b=d["before"],d["after"]
    ax,bx=paths(a),paths(b)
    return [[k,ax[k],bx[k]] for k in sorted(set(a)&set(b)) if a[k][0]==b[k][0] and ax[k]!=bx[k]]

TESTS=[
({"before":{"p":["p",None],"q":["q",None],"x":["灰","p"]},"after":{"p":["p",None],"q":["q",None],"x":["灰","q"]}},[["x",["p"],["q"]]]),
({"before":{"p":["p",None],"x":["灰","p"]},"after":{"p":["p",None],"x":["黑","p"]}},[])
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=TITLE, epilog=SCHEMA)
    parser.add_argument("输入", nargs="?", default="-", help="UTF-8 JSON 文件；- 表示标准输入")
    parser.add_argument("--self-test", action="store_true", help="运行内置正向及边界用例")
    args = parser.parse_args()
    try:
        if args.self_test:
            for fixture, expected in TESTS:
                actual = audit(fixture)
                require(actual == expected, f"自测不符：预期 {expected!r}，实际 {actual!r}")
            print(f"通过 {len(TESTS)} 个自测用例")
        else:
            if args.输入 == "-":
                payload = json.load(sys.stdin)
            else:
                with open(args.输入, encoding="utf-8") as handle:
                    payload = json.load(handle)
            print(json.dumps(audit(payload), ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, ArithmeticError) as exc:
        parser.exit(2, f"输入错误：{exc}\n")

