"审计同一盲评者是否见过重叠原文片段"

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


TITLE = "审计同一盲评者是否见过重叠原文片段"
SCHEMA = "对象，rows 为 [评审,原文标识,题目,起始偏移,结束偏移]；半开区间"

def audit(d):
    groups=defaultdict(list)
    for reviewer,source,item,a,b in d["rows"]:
        require(0<=integer(a)<integer(b),"偏移应为非负的正长半开区间")
        groups[reviewer,source].append((a,b,item))
    out=[]
    for (reviewer,source), spans in sorted(groups.items()):
        active=[]
        for a,b,item in sorted(spans):
            active=[entry for entry in active if entry[0]>a]
            for stop,other in active:
                if other!=item: out.append([reviewer,source,other,item,a,min(b,stop)])
            active.append((b,item))
    return out

TESTS=[
({"rows":[["r","s","a",0,5],["r","s","b",4,10],["q","s","c",0,8]]},[["r","s","a","b",4,5]]),
({"rows":[["r","s","a",0,5],["r","s","b",5,10]]},[])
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

