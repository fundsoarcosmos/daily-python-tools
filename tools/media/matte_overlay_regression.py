#!/usr/bin/env python3
"""遮幅修订压住原本可见的图形。比较同一图形包围盒在旧、新可见画面内的可见面积，报告丢失大于阈值的图形；不识别字幕或实际图像。"""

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


def rect(v):
    x,y,w,h=v
    return integer(x),integer(y),positive(w),positive(h)


def intersection_area(a,b):
    ax,ay,aw,ah=a
    bx,by,bw,bh=b
    return max(0,min(ax+aw,bx+bw)-max(ax,bx))*max(0,min(ay+ah,by+bh)-max(ay,by))


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def positive(v):
    if integer(v) <= 0:
        raise ValueError("应为正整数")
    return v


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    threshold = nonnegative(data["max_lost_pixels"])
    old = rect(data["old_window"])
    new = rect(data["new_window"])
    issues = []
    for o in data["overlays"]:
        box = rect(o["box"])
        lost = intersection_area(old, box)-intersection_area(new, box)
        if lost > threshold:
            issues.append({"图形": label(o["id"]), "新增遮挡像素": lost})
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
        example=json.loads(r'''{"max_lost_pixels":8,"old_window":[0,0,100,100],"new_window":[0,10,100,80],"overlays":[{"id":"logo","box":[0,0,50,15]}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"max_lost_pixels":5,"old_window":[0,0,100,100],"new_window":[0,1,100,99],"overlays":[{"id":"logo","box":[0,0,5,10]}]}''')):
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
