"找出配对覆盖限制引起的名次反转"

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


TITLE = "找出配对覆盖限制引起的名次反转"
SCHEMA = "对象，a/b 各为 样本标识→十进制分数 对象；仅报告严格名次反转"

def audit(d):
    a={k:Fraction(decimal(v)) for k,v in d["a"].items()}; b={k:Fraction(decimal(v)) for k,v in d["b"].items()}
    common=set(a)&set(b)
    if not common or (set(a)==set(b)): return []
    def arg(a,b):
        return (a>b)-(a<b)
    unmatched=arg(sum(a.values())*len(b),sum(b.values())*len(a))
    paired=arg(sum(a[k] for k in common),sum(b[k] for k in common))
    if unmatched*paired!=-1: return []
    return [{"全部领先":"a" if unmatched>0 else "b","配对领先":"a" if paired>0 else "b","配对样本":sorted(common),"仅在甲":sorted(set(a)-common),"仅在乙":sorted(set(b)-common)}]

TESTS=[
({"a":{"x":2,"a":-4},"b":{"x":1}},[{"全部领先":"b","配对领先":"a","配对样本":["x"],"仅在甲":["a"],"仅在乙":[]}]),
({"a":{"a":2},"b":{"x":1}},[])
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

