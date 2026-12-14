#!/usr/bin/env python3
"""素材解释帧率变化造成长度漂移。保持同一段源帧数，按原、新解释帧率计算输出帧上的精确长度漂移；并非检测文件的真实帧率。"""

import argparse
import json
from fractions import Fraction
from pathlib import Path


def nonnegative(v):
    if integer(v) < 0:
        raise ValueError("应为非负整数")
    return v


def positive(v):
    if integer(v) <= 0:
        raise ValueError("应为正整数")
    return v


def label(v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("编号应为非空字符串")
    return v


def rate(v):
    n=coef(v)
    if n<=0:
        raise ValueError("比率必须大于零")
    return n


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def coef(v):
    if type(v) not in (int,str):
        raise ValueError("比率应为整数或有理数字符串")
    return Fraction(v)


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    output = rate(data["output_rate"])
    tolerance = nonnegative(data["tolerance_frames"])
    issues = []
    for k in data["clips"]:
        n = positive(k["source_frames"])
        drift = n * output * (1/rate(k["new_rate"]) - 1/rate(k["old_rate"]))
        if abs(drift) > tolerance:
            issues.append({"片段": label(k["id"]), "输出帧变化": str(drift)})
    return issues


def pairs(items):
    result={}
    for k,v in items:
        if k in result:
            raise ValueError("JSON 对象含重复键")
        result[k]=v
    return result


def no_nonfinite(value):
    raise ValueError("JSON 不允许非有限数字")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    options=parser.add_mutually_exclusive_group()
    options.add_argument("--example",action="store_true",help="输出一个可运行的示例清单")
    options.add_argument("--self-test",action="store_true",help="运行阳性及边界回归测试")
    parser.add_argument("manifest",nargs="?",help="UTF-8 JSON 清单路径")
    args=parser.parse_args()
    if args.example or args.self_test:
        if args.manifest is not None:
            parser.error("示例和自测不接收清单路径")
        example=json.loads(r'''{"output_rate":"30","tolerance_frames":1,"clips":[{"id":"a","source_frames":120,"old_rate":"24","new_rate":"30"}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"output_rate":"24","tolerance_frames":1,"clips":[{"id":"a","source_frames":1,"old_rate":"24","new_rate":"48"}]}''')):
            parser.exit(2,"自测未通过\n")
        print("阳性及边界用例通过")
        return 0
    if args.manifest is None:
        parser.error("请提供清单路径，或使用 --example")
    try:
        data=json.loads(Path(args.manifest).read_text(encoding="utf-8-sig"),
                        object_pairs_hook=pairs,parse_constant=no_nonfinite)
        result=audit(data)
    except (KeyError,ValueError,IndexError,TypeError,OSError,ZeroDivisionError) as exc:
        parser.exit(2,f"无法处理清单: {exc}\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if result else 0


if __name__=="__main__":
    raise SystemExit(main())
