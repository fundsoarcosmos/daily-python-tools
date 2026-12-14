#!/usr/bin/env python3
"""转场长度没变却交换了进出素材。找出两版同长度转场中，来路和去路素材正好对调的事件；仅报确切互换，不报单边替换。"""

import argparse
import json
from pathlib import Path


def positive(v):
    if integer(v) <= 0:
        raise ValueError("应为正整数")
    return v


def label(v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("编号应为非空字符串")
    return v


def unique(seen,v):
    k=label(v)
    if k in seen:
        raise ValueError(f"重复编号: {k}")
    if isinstance(seen,set):
        seen.add(k)
    return k


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    issues=[]
    seen=set()
    for row in data["transitions"]:
        name=unique(seen,row["id"])
        old_a, old_b=map(label,row["old_assets"])
        new_a, new_b=map(label,row["new_assets"])
        old_length,new_length=map(positive,row["lengths"])
        if old_length==new_length and old_a!=old_b and (old_a,old_b)==(new_b,new_a):
            issues.append({"转场":name,"方向改变":[old_a+" → "+old_b,new_a+" → "+new_b]})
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
        example=json.loads(r'''{"transitions":[{"id":"d","old_assets":["a","b"],"new_assets":["b","a"],"lengths":[8,8]}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"transitions":[{"id":"d","old_assets":["a","b"],"new_assets":["b","a"],"lengths":[8,9]}]}''')):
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
