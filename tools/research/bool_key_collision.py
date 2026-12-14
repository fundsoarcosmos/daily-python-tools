"定位 Python 实验分组键的布尔数值合并"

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


TITLE = "定位 Python 实验分组键的布尔数值合并"
SCHEMA = "对象，rows 为 [记录标识,原始 JSON 标量分组键]，只报告布尔和数值混分组"

def audit(d):
    groups=defaultdict(list)
    for record, key in d["rows"]:
        require(type(key) in (bool,int,float,str,type(None)),"分组键必须是标量")
        if type(key) is float: require(math.isfinite(key),"分组数值必须有限")
        if type(key) in (bool,int,float):
            groups[key].append((record,type(key).__name__,stable(key)))
    return [list(map(list,entries)) for _,entries in sorted(groups.items()) if any(row[1]=="bool" for row in entries) and any(row[1]!="bool" for row in entries)]

TESTS=[
({"rows":[["a",True],["b",1],["c",1.0],["d","1"]]},[[["a","bool","true"],["b","int","1"],["c","float","1.0"]]]),
({"rows":[["a",False],["b",2],["c",2.0]]},[])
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

