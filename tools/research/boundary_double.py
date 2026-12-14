"定位相邻闭区间造成的事件重复归窗"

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


TITLE = "定位相邻闭区间造成的事件重复归窗"
SCHEMA = "对象，windows 为 [窗口名,开端,结尾]，events 为 [事件名,整数时间]"

def audit(d):
    starts,ends=defaultdict(set),defaultdict(set)
    distinct([r[0] for r in d["windows"]])
    for label,a,b in d["windows"]:
        require(integer(a)<integer(b),"窗口必须具有正长度")
        starts[a].add(label); ends[b].add(label)
    findings=[]
    for label,t in d["events"]:
        integer(t)
        if starts[t] and ends[t]:
            findings.append([label,t,sorted(ends[t]),sorted(starts[t])])
    return findings

TESTS=[
({"windows":[["甲",0,10],["乙",10,20]],"events":[["x",10],["y",9]]},[["x",10,["甲"],["乙"]]]),
({"windows":[["甲",0,10],["乙",5,15]],"events":[["x",5]]},[])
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

