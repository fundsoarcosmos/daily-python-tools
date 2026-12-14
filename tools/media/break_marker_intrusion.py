#!/usr/bin/env python3
"""广告断点从安全间隙移动进保护段。检查同名同保护段的新旧时码，报告只有新版断点进入保护段的情况；半开区间，开始帧属于保护段，结束帧不属于。"""

import argparse
import json
from pathlib import Path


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


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    before,after=data["protected_old"],data["protected_new"]
    old_spans={label(k):interval(v) for k,v in before.items()}
    new_spans={label(k):interval(v) for k,v in after.items()}
    issues=[]
    for mark in data["breaks"]:
        old,new=nonnegative(mark["old_frame"]),nonnegative(mark["new_frame"])
        for name,(a,b) in sorted(new_spans.items()):
            c,d=old_spans.get(name,(-1,-1))
            if a<=new<b and not c<=old<d:
                issues.append({"断点":label(mark["id"]),"保护段":name,"帧":new})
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
        example=json.loads(r'''{"protected_old":{"scene":[10,20]},"protected_new":{"scene":[7,17]},"breaks":[{"id":"b","old_frame":9,"new_frame":9}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"protected_old":{"scene":[10,20]},"protected_new":{"scene":[7,17]},"breaks":[{"id":"b","old_frame":9,"new_frame":17}]}''')):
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
