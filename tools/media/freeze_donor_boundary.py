#!/usr/bin/env python3
"""冻结画面最后一帧悄然换成了相邻帧。比较事件同素材的冻结帧在两版素材所选区间中是否仍引用原边界帧；稳定事件编号由操作者提供。"""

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
    seen=set()
    issues=[]
    for shot in data["freezes"]:
        name=unique(seen,shot["id"])
        side=label(shot["pin"])
        if side not in {"first","last"}:
            raise ValueError("pin 只能是 first/last")
        old, new=interval(shot["old_range"]),interval(shot["new_range"])
        before=old[0] if side=="first" else old[1]-1
        after=new[0] if side=="first" else new[1]-1
        old_ref,new_ref= nonnegative(shot["old_donor"]),nonnegative(shot["new_donor"])
        if label(shot["old_asset"])==label(shot["new_asset"]) and old_ref==before and new_ref==after and new_ref!=old_ref:
            issues.append({"静帧事件":name,"旧定格源帧":old_ref,"新定格源帧":new_ref})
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
        example=json.loads(r'''{"freezes":[{"id":"a","pin":"last","old_range":[0,10],"new_range":[0,11],"old_donor":9,"new_donor":10,"old_asset":"r","new_asset":"r"}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"freezes":[{"id":"a","pin":"last","old_range":[0,10],"new_range":[0,11],"old_donor":9,"new_donor":9,"old_asset":"r","new_asset":"r"}]}''')):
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
