"""按显式互斥角色对报告实际却相同的构建产物。仅处理本地 JSON 清单，不修改输入。"""
import argparse
import json


def analyze(d):
    a=d['role_digests']
    return sorted(sorted([x,y]) for x,y in d['exclusive'] if x!=y and x in a and y in a and a[x]==a[y])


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
