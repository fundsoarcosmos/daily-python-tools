"""解压内容摘要相同但 gzip 首成员原文件名头部变动。仅处理本地 JSON 清单，不修改输入。"""
import argparse
import json


def analyze(d):
    a,b=d['before'],d['after']
    return sorted(k for k in a.keys()&b.keys() if a[k]['logical_hash']==b[k]['logical_hash'] and a[k]['fname']!=b[k]['fname'])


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
