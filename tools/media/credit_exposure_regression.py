#!/usr/bin/env python3
"""片尾字幕修订后个人姓名累计曝光不足。按姓名稳定编号合并可见时间段，比较旧、新剪辑，找出本来达标、现在累计曝光不足的名字。"""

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


def interval(v):
    a,b = map(nonnegative,v)
    if a>=b:
        raise ValueError("区间必须有正长度")
    return a,b


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def nonnegative(v):
    if integer(v) < 0:
        raise ValueError("应为非负整数")
    return v


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    def times(blocks):
        by={}
        for b in blocks:
            by.setdefault(label(b["credit_id"]),[]).append(interval(b["visible_ms"]))
        result={}
        for name,spans in by.items():
            end=total=0
            for a,b in sorted(spans):
                total+=max(0,b-max(a,end))
                end=max(end,b)
            result[name]=total
        return result
    old,new=times(data["old"]),times(data["new"])
    floor=positive(data["min_visible_ms"])
    return [{"姓名编号":k,"旧曝光毫秒":old[k],"新曝光毫秒":new.get(k,0)}
            for k in sorted(old) if old[k]>=floor>new.get(k,0)]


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
        example=json.loads(r'''{"min_visible_ms":1000,"old":[{"credit_id":"a","visible_ms":[0,1100]}],"new":[{"credit_id":"a","visible_ms":[50,750]},{"credit_id":"a","visible_ms":[600,1000]}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"min_visible_ms":1000,"old":[{"credit_id":"a","visible_ms":[0,1100]}],"new":[{"credit_id":"a","visible_ms":[50,1050]}]}''')):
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
