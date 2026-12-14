"""找出不同分片对同一产物字节区间的重叠声明。仅处理本地 JSON 清单，不修改输入。"""
import argparse
import json


def analyze(d):
    from itertools import combinations
    a=sorted(d['chunks'])
    return [[x[0],y[0],max(x[1],y[1]),min(x[2],y[2])] for x,y in combinations(a,2) if x[0]!=y[0] and max(x[1],y[1])<min(x[2],y[2])]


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
