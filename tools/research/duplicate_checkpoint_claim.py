"找出同一检查点内容被标为不同训练轮次"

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


TITLE = "找出同一检查点内容被标为不同训练轮次"
SCHEMA = "对象，rows 为 [实验谱系,文件散列,轮次,标签]；输入散列为已计算的非空字符串"

def audit(d):
    groups=defaultdict(list)
    for lineage,digest,epoch,label in d["rows"]:
        require(isinstance(digest,str) and digest and integer(epoch)>=0,"散列须非空且轮次须非负")
        groups[lineage,digest].append((epoch,label))
    return [[lineage,digest,[list(x) for x in sorted(set(claims))]] for (lineage,digest),claims in sorted(groups.items()) if len({epoch for epoch,_ in claims})>1]

TESTS=[
({"rows":[["a","h",3,"保存"],["a","h",5,"导出"],["b","h",6,"别人"]]},[["a","h",[[3,"保存"],[5,"导出"]]]]),
({"rows":[["a","h",3,"保存"],["a","h",3,"副本"]]},[])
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

