"""报告 CI 重试中唯一同散列但跨分片改名的产物。仅处理本地 JSON 清单，不修改输入。"""
import argparse
import json


def analyze(d):
    a,b=d['before'],d['after']
    return [[x,y] for x in sorted(a) for y in sorted(b) if x not in b and y not in a and x.split('/')[0]!=y.split('/')[0] and a[x]==b[y] and list(a.values()).count(a[x])==list(b.values()).count(a[x])==1]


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
