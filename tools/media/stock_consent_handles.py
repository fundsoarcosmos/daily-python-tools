#!/usr/bin/env python3
"""授权时间段之外的转场预留。源素材授权为可用帧区间。只报告可见区间已完整获准、但扩大到转场预留后才越过同一完整获准连续区间的镜头；不给法律意见。"""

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
    issues=[]
    for c in data["clips"]:
        start,end=interval(c["visible_source"])
        lead,tail=map(nonnegative,c["handles"])
        blocks=[]
        for a,b in sorted(interval(x) for x in c["authorized"]):
            if blocks and a<=blocks[-1][1]:
                blocks[-1][1]=max(blocks[-1][1],b)
            else:
                blocks.append([a,b])
        for a,b in blocks:
            if a<=start<end<=b and (start-lead<a or end+tail>b):
                issues.append({"镜头":label(c["id"]),"头部越界帧":max(0,a-start+lead),"尾部越界帧":max(0,end+tail-b)})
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
        example=json.loads(r'''{"clips":[{"id":"a","visible_source":[25,40],"handles":[6,1],"authorized":[[20,30],[30,50]]}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"clips":[{"id":"a","visible_source":[25,40],"handles":[5,1],"authorized":[[20,30],[30,50]]}]}''')):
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
