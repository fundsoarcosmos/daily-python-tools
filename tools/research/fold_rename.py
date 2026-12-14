"验证交叉验证折号是否只是改名"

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


TITLE = "验证交叉验证折号是否只是改名"
SCHEMA = "对象，before/after 是 样本→折号 的映射；折号为字符串"

def audit(d):
    a,b=d["before"],d["after"]
    if set(a)!=set(b):
        return {"仅改名":False,"缺少":sorted(set(a)-set(b)),"新增":sorted(set(b)-set(a))}
    x,y=defaultdict(set),defaultdict(set)
    for item in a:
        x[a[item]].add(b[item]); y[b[item]].add(a[item])
    conflicts=[["旧",k,sorted(v)] for k,v in sorted(x.items()) if len(v)>1]
    conflicts += [["新",k,sorted(v)] for k,v in sorted(y.items()) if len(v)>1]
    return {"仅改名":not conflicts,"冲突":conflicts,"映射":{} if conflicts else {k:next(iter(v)) for k,v in sorted(x.items())}}

TESTS=[
({"before":{"a":"1","b":"2","c":"2"},"after":{"a":"2","b":"1","c":"1"}},{"仅改名":True,"冲突":[],"映射":{"1":"2","2":"1"}}),
({"before":{"a":"1"},"after":{"b":"1"}},{"仅改名":False,"缺少":["a"],"新增":["b"]})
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

