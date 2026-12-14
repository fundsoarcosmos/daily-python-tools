"""检查区域目录回退到父语言时有没有继承错误的源文版本。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 有 chain（区域到根语言）、catalogs（语言到键到 source_rev、value）、expected（键到期望源文版本）。只判断第一条命中的非首选语言。"

def check(data):
    chain=data['chain']
    if not chain: raise ValueError('语言回退链为空')
    out=[]
    for k,wanted in sorted(data['expected'].items()):
        for i,lang in enumerate(chain):
            entry=data['catalogs'].get(lang,{}).get(k)
            if entry is None: continue
            if i and entry['source_rev']!=wanted: out.append({'键':k,'回退到':lang,'期望版本':wanted,'实际版本':entry['source_rev']})
            break
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=FORMAT)
    parser.add_argument('input', type=Path, help='本地 UTF-8 JSON 输入文件')
    args = parser.parse_args()
    try:
        def unique(pairs):
            result = {}
            for k, v in pairs:
                if k in result:
                    raise ValueError(f'重复字段：{k}')
                result[k] = v
            return result
        data = json.loads(args.input.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)
        result = check(data)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.exit(2, f'输入错误：{error}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
