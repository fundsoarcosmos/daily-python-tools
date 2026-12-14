#!/usr/bin/env python3
"""代理和原片的旋转解释不一致。以代理与原片明确声明的显示方向差异，求两者应用旋转与像素长宽比后的画面比例；排除允许的等效缩放，不读取媒体。"""

import argparse
import json
from fractions import Fraction
from pathlib import Path


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def label(v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("编号应为非空字符串")
    return v


def rate(v):
    n=coef(v)
    if n<=0:
        raise ValueError("比率必须大于零")
    return n


def size(v):
    a,b=map(positive,v)
    return a,b


def flag(v):
    if type(v) is not bool:
        raise ValueError("标志须为 true 或 false")
    return v


def positive(v):
    if integer(v) <= 0:
        raise ValueError("应为正整数")
    return v


def coef(v):
    if type(v) not in (int,str):
        raise ValueError("比率应为整数或有理数字符串")
    return Fraction(v)


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    issues=[]
    def aspect(item):
        w,h=size(item["raster"])
        sar=rate(item["sar"])
        direction=integer(item["rotation"]) % 360
        if direction not in (0,90,180,270):
            raise ValueError("旋转必须是 90 度的整数倍")
        display=Fraction(w,h)*sar
        return ((1/display if direction in (90,270) else display),direction)
    for p in data["pairs"]:
        source,ds=aspect(p["source"])
        proxy,dp=aspect(p["proxy"])
        baked=flag(p["rotation_baked"])
        expected=0 if baked else ds
        if source!=proxy or expected!=dp:
            issues.append({"素材":label(p["id"]),"期望比例与旋转":[str(source),expected],"代理比例与旋转":[str(proxy),dp]})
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
        example=json.loads(r'''{"pairs":[{"id":"r","source":{"raster":[1920,1080],"sar":"1","rotation":90},"proxy":{"raster":[960,540],"sar":"1","rotation":0},"rotation_baked":true}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"pairs":[{"id":"r","source":{"raster":[1920,1080],"sar":"1","rotation":90},"proxy":{"raster":[540,960],"sar":"1","rotation":0},"rotation_baked":true}]}''')):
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
