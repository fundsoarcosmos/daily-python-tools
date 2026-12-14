"识别新增可成对比较的评估样本"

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


TITLE = "识别新增可成对比较的评估样本"
SCHEMA = "对象，models 是两个模型名；before/after 每项是 [样本名,模型名]，报告导致新增配对的原缺方"

def audit(d):
    models = distinct(d["models"])
    require(len(models)==2,"必须指定两个模型")
    def collect(rows):
        results=defaultdict(set)
        for item,model in rows:
            if model in models: results[item].add(model)
        return results
    before, after=collect(d["before"]),collect(d["after"])
    return [[k, sorted(set(models)-before[k])] for k in sorted(after) if len(after[k])==2 and 0<len(before[k])<2]

TESTS=[
({"models":["甲","乙"],"before":[["x","甲"]],"after":[["x","甲"],["x","乙"]]},[["x",["乙"]]]),
({"models":["甲","乙"],"before":[],"after":[["x","甲"],["x","乙"]]},[])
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

