"逐层核对计划对照组是否有观测"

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


TITLE = "逐层核对计划对照组是否有观测"
SCHEMA = "对象，treatment/control 为组名；strata 为预注册层名数组；rows 为 [层,组]"

def audit(d):
    target,ref=d["treatment"],d["control"]
    require(target!=ref,"处理组与对照组不可相同")
    observed=defaultdict(set)
    layers=distinct(d["strata"])
    for layer,group in d["rows"]: observed[layer].add(group)
    return [[layer,side] for layer in sorted(layers) for side in (target,ref) if side not in observed[layer]]

TESTS=[
({"treatment":"T","control":"C","strata":["南","北"],"rows":[["北","T"],["北","C"],["南","T"]]},[["南","C"]]),
({"treatment":"T","control":"C","strata":["x"],"rows":[["y","T"],["y","C"]]},[["x","T"],["x","C"]])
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

