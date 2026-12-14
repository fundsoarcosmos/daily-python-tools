"核对固定种子抽样名单重排"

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


TITLE = "核对固定种子抽样名单重排"
SCHEMA = "对象，before/after 是同一批唯一字符串标识的两个排列；seed 与 size 为整数"

def audit(d):
    a,b=distinct(d["before"]),distinct(d["after"])
    require(set(a)==set(b),"名单含新增或删除，不能归因于重排")
    seed,size=integer(d["seed"]),integer(d["size"])
    require(0<=size<=len(a),"抽样量超出范围")
    idx=random.Random(seed).sample(range(len(a)),size)
    old,new={a[i] for i in idx},{b[i] for i in idx}
    return {"移出":sorted(old-new),"移入":sorted(new-old)}

TESTS=[
({"before":["a","b"],"after":["b","a"],"seed":3,"size":1},{"移出":["a"],"移入":["b"]}),
({"before":["a","b"],"after":["b","a"],"seed":3,"size":0},{"移出":[],"移入":[]})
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

