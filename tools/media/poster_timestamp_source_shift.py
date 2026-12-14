#!/usr/bin/env python3
"""封面时间戳仍有效却已指向另一镜头。按时间线取海报帧并计算实际源帧，只检测旧、新都唯一匹配的海报点；线性正速、倒速或静帧，忽略多轨冲突。"""

import argparse
import json
from fractions import Fraction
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


def coef(v):
    if type(v) not in (int,str):
        raise ValueError("比率应为整数或有理数字符串")
    return Fraction(v)


def rate(v):
    n=coef(v)
    if n<=0:
        raise ValueError("比率必须大于零")
    return n


def integer(v):
    if type(v) is not int:
        raise ValueError("应为整数")
    return v


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    def prepare(ds):
        return [(interval(r["span"]),label(r["asset"]),nonnegative(r["source_start"]),coef(r["rate"])) for r in ds]
    def locate(t, rows):
        hits=[(asset,num+(t-a)*playrate) for (a,b),asset,num,playrate in rows if a<=t<b]
        return hits[0] if len(hits)==1 and hits[0][1]>=0 else None
    old,new=prepare(data["old"]),prepare(data["new"])
    issues=[]
    for p in data["posters"]:
        time=nonnegative(p["frame"])
        a,b=locate(time,old),locate(time,new)
        if a is not None and b is not None and a!=b:
            issues.append({"海报":label(p["id"]),"旧素材与源帧":[a[0],str(a[1])],"新素材与源帧":[b[0],str(b[1])]})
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
        example=json.loads(r'''{"old":[{"span":[0,10],"asset":"a","source_start":0,"rate":1}],"new":[{"span":[0,10],"asset":"b","source_start":3,"rate":1}],"posters":[{"id":"p","frame":4}]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"old":[{"span":[0,10],"asset":"a","source_start":0,"rate":1}],"new":[{"span":[4,10],"asset":"a","source_start":4,"rate":1}],"posters":[{"id":"p","frame":4}]}''')):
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
