"核查同周期采样组的时间格点偏移"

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


TITLE = "核查同周期采样组的时间格点偏移"
SCHEMA = "对象，period 为正整数，groups 为 名称→整数时间列表；至少两个观测才比较"

def audit(d):
    p=integer(d["period"]); require(p>0,"采样周期必须为正")
    by_phase=defaultdict(list)
    excluded=[]
    for name,times in sorted(d["groups"].items()):
        for t in times: integer(t)
        ordered=sorted(set(times))
        if len(ordered)<2 or any(b-a!=p for a,b in zip(ordered,ordered[1:])):
            excluded.append(name)
        else:
            by_phase[ordered[0]%p].append(name)
    return {"不同相位":[[phase,names] for phase,names in sorted(by_phase.items())] if len(by_phase)>1 else [],"无法比较":excluded}

TESTS=[
({"period":10,"groups":{"a":[0,10],"b":[5,15],"c":[0,20]}},{"不同相位":[[0,["a"]],[5,["b"]]],"无法比较":["c"]}),
({"period":10,"groups":{"a":[-10,0],"b":[10,20]}},{"不同相位":[],"无法比较":[]})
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

