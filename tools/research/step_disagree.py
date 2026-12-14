"检测恢复后的重叠步数值冲突"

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


TITLE = "检测恢复后的重叠步数值冲突"
SCHEMA = "对象，rows 为 [片段,全局步,指标名,十进制数值]，tolerance 可选且非负"

def audit(d):
    threshold=decimal(d.get("tolerance",0))
    require(threshold>=0,"容差必须非负")
    buckets=defaultdict(dict)
    for seg,step,metric,value in d["rows"]:
        require(integer(step)>=0,"全局步不可为负")
        vals=buckets[(step,metric)]
        require(seg not in vals,"同一片段有重复的步和指标组合")
        vals[seg]=decimal(value)
    out=[]
    for (step,metric),vals in sorted(buckets.items()):
        if len(vals)>1 and Fraction(max(vals.values()))-Fraction(min(vals.values()))>Fraction(threshold):
            out.append([step,metric,[[k,str(v)] for k,v in sorted(vals.items())]])
    return out

TESTS=[
({"rows":[["a",6,"loss","1.1"],["b",6,"loss","1.2"]],"tolerance":"0.01"},[[6,"loss",[["a","1.1"],["b","1.2"]]]]),
({"rows":[["a",6,"loss","1.1"],["b",6,"loss","1.2"]],"tolerance":"0.1"},[])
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

