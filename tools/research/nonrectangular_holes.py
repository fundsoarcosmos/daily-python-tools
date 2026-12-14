"把参数网格缺跑项按相邻索引连片"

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


TITLE = "把参数网格缺跑项按相邻索引连片"
SCHEMA = "对象，axes 是各参数的有序字符串取值数组；done 是执行过的坐标数组"

def audit(d):
    axes=[distinct(a) for a in d["axes"]]
    require(axes and all(axes),"必须提供非空参数轴")
    require(math.prod(map(len,axes))<=100000,"网格最多允许 100000 个位置")
    idx=[{v:i for i,v in enumerate(axis)} for axis in axes]
    visited=set()
    for row in d["done"]:
        require(len(row)==len(axes),"坐标维度错误")
        visited.add(tuple(m[v] for m,v in zip(idx,row)))
    missing=set(product(*(range(len(a)) for a in axes)))-visited
    groups=[]
    while missing:
        seed=missing.pop(); component=[seed]
        for cur in component:
            for dimension in range(len(axes)):
                for delta in (-1,1):
                    candidate=cur[:dimension]+(cur[dimension]+delta,)+cur[dimension+1:]
                    if candidate in missing: missing.remove(candidate); component.append(candidate)
        groups.append(sorted(component))
    return [[[axes[i][v] for i,v in enumerate(row)] for row in component] for component in sorted(groups)]

TESTS=[
({"axes":[["a","b"],["1","2","3"]],"done":[["a","2"],["b","2"],["b","3"]]},[[["a","1"],["b","1"]],[["a","3"]]]),
({"axes":[["a"]],"done":[["a"]]},[])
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

