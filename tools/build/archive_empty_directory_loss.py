"""列出 TAR 转 ZIP 时完全消失的显式空目录。仅处理本地 JSON 清单，不修改输入。"""
import argparse
import json


def analyze(d):
    a,b=map(set,(d['before_empty'],d['zip_members']))
    return sorted(x for x in a if not any(y.rstrip('/')==x.rstrip('/') or y.startswith(x.rstrip('/')+'/') for y in b))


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
