#!/usr/bin/env python3
"""两级下混让指定录音在监听中抵消。把指定声源经声道导向表与监听折叠表做两次线性映射，仅在正负路径确实互抵后报警；不分析媒体波形。"""

import argparse
import json
from fractions import Fraction
from pathlib import Path


def label(v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("编号应为非空字符串")
    return v


def coef(v):
    if type(v) not in (int,str):
        raise ValueError("比率应为整数或有理数字符串")
    return Fraction(v)


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    matrix=data["source_to_bus"]
    folded=data["bus_to_monitor"]
    threshold=coef(data["loss_floor"])
    if threshold<0:
        raise ValueError("阈值不得为负")
    issues=[]
    for source in data["dialogue_sources"]:
        source=label(source)
        for output,buses in sorted(folded.items()):
            terms=[coef(weight)*coef(matrix.get(bus,{}).get(source,0)) for bus,weight in buses.items()]
            total=sum(terms)
            if min(terms,default=0)<0<max(terms,default=0) and abs(total)<=threshold:
                issues.append({"对白声源":source,"监听":output,"合成系数":str(total)})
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
        example=json.loads(r'''{"loss_floor":"1/100","source_to_bus":{"L":{"dialogue":1},"R":{"dialogue":-1}},"bus_to_monitor":{"M":{"L":"1/2","R":"1/2"}},"dialogue_sources":["dialogue"]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"loss_floor":"1/100","source_to_bus":{"L":{"dialogue":1},"R":{"dialogue":1}},"bus_to_monitor":{"M":{"L":"1/2","R":"1/2"}},"dialogue_sources":["dialogue"]}''')):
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
