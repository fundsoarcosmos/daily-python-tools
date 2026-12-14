"""同名发布文件位置未改，但两个目录间内容互换。仅处理本地 JSON 清单，不修改输入。"""
import argparse
import json


def analyze(d):
    from pathlib import PurePosixPath as P
    from itertools import combinations
    a,b=d['before'],d['after']
    return [[x,y] for x,y in combinations(sorted(a.keys()&b.keys()),2) if P(x).name==P(y).name and a[x]!=a[y] and (a[x],a[y])==(b[y],b[x])]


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
