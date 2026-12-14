"找出报告四舍六入五成双产生的假并列"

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


TITLE = "找出报告四舍六入五成双产生的假并列"
SCHEMA = "对象，digits 为小数位数，scores 为 名称→原始十进制数值 对象"

def audit(d):
    digits=integer(d["digits"])
    require(0<=digits<=12,"小数位数须在 0 到 12")
    quantum=Decimal(1).scaleb(-digits)
    groups=defaultdict(list)
    for name,raw in sorted(d["scores"].items()):
        value=decimal(raw)
        groups[value.quantize(quantum,rounding=ROUND_HALF_EVEN)].append((name,value))
    return [[format(label,"f"),[[name,str(v)] for name,v in group]] for label,group in sorted(groups.items()) if len({v for _,v in group})>1]

TESTS=[
({"digits":1,"scores":{"a":"1.21","b":"1.24","c":"1.25"}},[["1.2",[["a","1.21"],["b","1.24"],["c","1.25"]]]]),
({"digits":1,"scores":{"a":"1.20","b":"1.2"}},[])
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

