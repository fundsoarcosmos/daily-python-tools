#!/usr/bin/env python3
"""旁白录音在互斥场景被意外复用。找出同一录音编号被两个明确互斥的场景采用的情况；并非语音指纹去重，允许预先声明的特定配对复用。"""

import argparse
import json
from pathlib import Path


def label(v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("编号应为非空字符串")
    return v


def audit(data):
    """返回问题清单；只读输入，不改写媒体。"""
    by_scene={}
    for entry in data["placements"]:
        by_scene.setdefault(label(entry["scene"]),set()).add(label(entry["take"]))
    allowed={(tuple(sorted((label(a),label(b)))),label(t)) for a,b,t in data["allow"]}
    rejected=set()
    for a,b in data["mutually_exclusive"]:
        a,b=sorted((label(a),label(b)))
        if a==b:
            raise ValueError("互斥场景必须是两个不同场景")
        for take in by_scene.get(a,set()) & by_scene.get(b,set()):
            if ((a,b),take) not in allowed:
                rejected.add((a,b,take))
    return [{"场景":[a,b],"录音":t} for a,b,t in sorted(rejected)]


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
        example=json.loads(r'''{"placements":[{"scene":"a","take":"t9"},{"scene":"b","take":"t9"}],"allow":[],"mutually_exclusive":[["a","b"]]}''')
        if args.example:
            print(json.dumps(example,ensure_ascii=False,indent=2))
            return 0
        if len(audit(example))!=1 or audit(json.loads(r'''{"placements":[{"scene":"a","take":"t9"},{"scene":"b","take":"t9"}],"allow":[["a","b","t9"]],"mutually_exclusive":[["a","b"]]}''')):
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
