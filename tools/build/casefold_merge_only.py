"""报告单独清单无冲突、合并时新增的大小写折叠冲突。仅处理本地 JSON 清单，不修改输入。"""
import argparse
import json


def analyze(d):
    from collections import defaultdict
    a,b=map(set,(d['left'],d['right']))
    g=defaultdict(set)
    [g[x.casefold()].add(x) for x in a|b]
    return sorted(sorted(s) for s in g.values() if len(s)>1 and max(len(s&a),len(s&b))==1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("清单", help="UTF-8 编码的 JSON 文件；示例见目录说明")
    args = parser.parse_args()
    try:
        with open(args.清单, encoding="utf-8") as source:
            value = analyze(json.load(source))
    except (OSError, KeyError, TypeError, ValueError, IndexError, AttributeError) as exc:
        parser.exit(2, f"无法读取或处理清单：{exc}\n")
    print(json.dumps(value, ensure_ascii=False))


if __name__ == "__main__":
    main()
