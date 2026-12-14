#!/usr/bin/env python3
"""跨目的地复用的交付别名错指剪辑。同一个交付别名同时出现于多个目的地时，按每个目的地单独声明的应交剪辑检查实际映射。相同剪辑的合法复用不报。"""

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
    routes={}
    issues=[]
    for r in data["routes"]:
        alias=label(r["alias"])
        dest=label(r["destination"])
        group=routes.setdefault(alias,{})
        unique(group, dest)
        group[dest]=(label(r["expected_cut"]),label(r["actual_cut"]))
    for alias, group in sorted(routes.items()):
        if len(group)>=2 and len({pair[0] for pair in group.values()})>=2:
            for dest,(wanted,actual) in sorted(group.items()):
                if actual!=wanted:
                    issues.append({"别名":alias,"交付端":dest,"应交":wanted,"实际":actual})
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
        example=json.loads(r'''{"routes":[{"alias":"final","destination":"jp","expected_cut":"jp-v2","actual_cut":"cn-v2"},{"alias":"final","destination":"cn","expected_cut":"cn-v2","actual_cut":"cn-v2"}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"routes":[{"alias":"final","destination":"jp","expected_cut":"same","actual_cut":"same"},{"alias":"final","destination":"cn","expected_cut":"same","actual_cut":"same"}]}''')):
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
