"""找出译稿回传后译文虽保留、待答审阅意见却丢失的条目。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 含 sent、returned（键到条目）；条目有 target、comments，意见含 id、state。只查发出时 open 且未回传 ID 的意见。"

def check(data):
    a,b=data['sent'],data['returned']; out=[]
    for k in sorted(a.keys() & b.keys()):
        if a[k]['target']!=b[k]['target']: continue
        ids={x['id'] for x in b[k]['comments']}
        for note in a[k]['comments']:
            if note['state']=='open' and note['id'] not in ids: out.append({'键':k,'遗失意见':note['id']})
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
