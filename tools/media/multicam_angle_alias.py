#!/usr/bin/env python3
"""多机位角位编号没变但素材错接。按事件编号匹配两份剪辑决策，仅指出角位编号不变但两次映射指向不同源素材的事件。"""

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
    old, new = data["old_angles"], data["new_angles"]
    issues = []
    seen = set()
    for ev in data["events"]:
        name = unique(seen, ev["id"])
        angle = label(ev["before"])
        if angle == label(ev["after"]):
            a, b = label(old[angle]), label(new[angle])
            if a != b:
                issues.append({"事件": name, "角位": angle, "旧素材": a, "新素材": b})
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
        example=json.loads(r'''{"old_angles":{"1":"R1"},"new_angles":{"1":"R2"},"events":[{"id":"ev","before":"1","after":"1"}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"old_angles":{"1":"R1"},"new_angles":{"2":"R2"},"events":[{"id":"ev","before":"1","after":"2"}]}''')):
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
