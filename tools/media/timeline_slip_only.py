#!/usr/bin/env python3
"""只找时间线上看不出的滑移剪辑。从两版剪辑列表中筛出轨道、时间线区间和源素材不变，但同长源区间前后等量滑动的事件。"""

import argparse
import json
from pathlib import Path


def label(v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("编号应为非空字符串")
    return v


def interval(v):
    a,b = map(nonnegative,v)
    if a>=b:
        raise ValueError("区间必须有正长度")
    return a,b


def unique(seen,v):
    k=label(v)
    if k in seen:
        raise ValueError(f"重复编号: {k}")
    if isinstance(seen,set):
        seen.add(k)
    return k


def nonnegative(v):
    if integer(v) < 0:
        raise ValueError("应为非负整数")
    return v


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    def keyed(items):
        result = {}
        for event in items:
            name=unique(result,event["id"])
            result[name]=(label(event["track"]), interval(event["timeline"]),
                          label(event["source"]), interval(event["source_span"]))
        return result
    old,new=keyed(data["old"]),keyed(data["new"])
    issues=[]
    for name in sorted(old.keys() & new.keys()):
        a,b=old[name],new[name]
        if a[:3]==b[:3]:
            i,o=a[3]
            ni,no=b[3]
            if ni-i==no-o and ni!=i:
                issues.append({"事件":name,"源帧滑移":ni-i})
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
        example=json.loads(r'''{"old":[{"id":"A","track":"V1","timeline":[5,15],"source":"r","source_span":[0,10]}],"new":[{"id":"A","track":"V1","timeline":[5,15],"source":"r","source_span":[2,12]}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"old":[{"id":"A","track":"V1","timeline":[5,15],"source":"r","source_span":[0,10]}],"new":[{"id":"A","track":"V2","timeline":[5,15],"source":"r","source_span":[2,12]}]}''')):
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
