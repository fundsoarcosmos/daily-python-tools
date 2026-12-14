#!/usr/bin/env python3
"""变速镜头的过渡预留不足。在离散的源帧坐标上按进、出区间相邻两个关键帧的斜率线性外推过渡；支持反放，超出源边界即报告。"""

import argparse
import json
from fractions import Fraction
from pathlib import Path


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def nonnegative(v):
    if integer(v) < 0:
        raise ValueError("应为非负整数")
    return v


def label(v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("编号应为非空字符串")
    return v


def interval(v):
    a,b = map(nonnegative,v)
    if a>=b:
        raise ValueError("区间必须有正长度")
    return a,b


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    issues = []
    for c in data["clips"]:
        start, stop = interval(c["available"])
        pre, post = map(nonnegative, c["handle_frames"])
        points = [(nonnegative(t), integer(s)) for t,s in c["points"]]
        if len(points) < 2 or any(b[0]<=a[0] for a,b in zip(points,points[1:])):
            raise ValueError("变速点至少两个，且输出帧严格递增")
        a,b = points[:2]
        y,z = points[-2:]
        low_end = a[1]-pre*Fraction(b[1]-a[1], b[0]-a[0])
        high_end = z[1]+post*Fraction(z[1]-y[1], z[0]-y[0])
        values=[v for _,v in points]+[low_end,high_end]
        if min(values)<start or max(values)>=stop:
            issues.append({"片段":label(c["id"]), "需求源范围":[str(min(values)),str(max(values))]})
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
        example=json.loads(r'''{"clips":[{"id":"r","available":[0,50],"handle_frames":[4,0],"points":[[0,43],[5,33]]}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"clips":[{"id":"r","available":[0,52],"handle_frames":[4,0],"points":[[0,43],[5,33]]}]}''')):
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
