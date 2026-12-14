"""只找已成功矩阵格中下载列表确实缺失的产物。仅处理本地 JSON 清单，不修改输入。"""
import argparse
import json


def analyze(d):
    download=set(d['downloaded'])
    return sorted(job for job,state in d['jobs'].items() if state['status']=='success' and state['artifact'] not in download)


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
