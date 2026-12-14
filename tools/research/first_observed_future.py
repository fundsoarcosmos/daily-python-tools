"核对离线复跑同可见延迟下的可用性翻转"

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


TITLE = "核对离线复跑同可见延迟下的可用性翻转"
SCHEMA = "对象，lag 为允许迟到量；before/after 字典值是 [发生时刻,首次可读时刻] 整数，事件身份及发生时刻必须相同"

def audit(d):
    a,b=d["before"],d["after"]
    lag=integer(d["lag"])
    require(lag>=0 and set(a)==set(b),"迟到量不可为负且事件集合必须相同")
    findings=[]
    for event in sorted(a):
        happened,old=map(integer,a[event]); h2,new=map(integer,b[event])
        require(happened==h2 and old>=happened and new>=h2,"发生时刻改变或可读时刻早于发生时刻")
        x,y=old-happened<=lag,new-happened<=lag
        if x!=y: findings.append([event,"新纳入" if y else "新排除",old-happened,new-happened])
    return findings

TESTS=[
({"lag":2,"before":{"a":[10,11],"b":[10,13]},"after":{"a":[10,14],"b":[10,12]}},[["a","新排除",1,4],["b","新纳入",3,2]]),
({"lag":2,"before":{"a":[10,11]},"after":{"a":[10,12]}},[])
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

