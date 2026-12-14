#!/usr/bin/env python3
"""双系统拍板基线被更换。本工具比较同一场记板在两个交接版本中声画锚点偏差，并排除只发生在两轨同时平移的情况，不对媒体做自动同步。"""

import argparse
import json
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


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    issues=[]
    for s in data["slates"]:
        ca, au = map(integer, s["old_ms"])
        cb, bu = map(integer, s["new_ms"])
        old, new = au-ca, bu-cb
        if abs(new-old)>nonnegative(data["max_change_ms"]):
            issues.append({"板号":label(s["id"]),"旧声画偏移毫秒":old,"新声画偏移毫秒":new})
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
        example=json.loads(r'''{"max_change_ms":7,"slates":[{"id":"7B","old_ms":[100,130],"new_ms":[500,545]}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"max_change_ms":7,"slates":[{"id":"7B","old_ms":[100,130],"new_ms":[500,530]}]}''')):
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
