"""发现翻译记忆回填记录的唯一来路已废弃。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 有 tm（locale、source、target、status）和 delivered（同前三字段，另有 id、origin）。只查 origin 为 memory，且精确匹配记录全部 obsolete 的项。"

from collections import defaultdict
def check(data):
    states=defaultdict(set)
    def key(x): return x['locale'],x['source'],x['target']
    for x in data['tm']: states[key(x)].add(x['status'])
    return [{'id':x['id'],'语种':x['locale']} for x in data['delivered'] if x['origin']=='memory' and states[key(x)]=={'obsolete'}]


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
