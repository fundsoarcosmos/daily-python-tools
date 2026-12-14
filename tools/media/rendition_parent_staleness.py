#!/usr/bin/env python3
"""派生交付物仍绑定已替换母版。按依赖链追溯每个派生件，列出不在本交付路线指定母版中的最终来源；同时识别缺失父版本和依赖循环，不能冒充真实性验证。"""

import argparse
import json
from pathlib import Path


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


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    nodes={}
    for n in data["nodes"]:
        k=unique(nodes,n["id"])
        nodes[k]=[label(x) for x in n["parents"]]
    issues=[]
    for d in data["deliverables"]:
        target=label(d["id"])
        allowed={label(x) for x in d["accepted_masters"]}
        roots,missing,cycles=set(),set(),set()
        stack=[(target,())]
        done=set()
        while stack:
            k,trail=stack.pop()
            if k in trail:
                cycles.add(k)
            elif k not in nodes:
                missing.add(k)
            elif not nodes[k]:
                roots.add(k)
            elif k not in done:
                done.add(k)
                stack.extend((p,trail+(k,)) for p in nodes[k])
        if roots-allowed or missing or cycles or not roots:
            issues.append({"交付件":target,"旧母版":sorted(roots-allowed),"缺失":sorted(missing),"环入口":sorted(cycles)})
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
        example=json.loads(r'''{"nodes":[{"id":"small","parents":["old"]},{"id":"old","parents":[]}],"deliverables":[{"id":"small","accepted_masters":["new"]}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"nodes":[{"id":"small","parents":["new"]},{"id":"new","parents":[]}],"deliverables":[{"id":"small","accepted_masters":["new"]}]}''')):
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
