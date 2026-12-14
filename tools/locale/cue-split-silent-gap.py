"""发现同文拆分字幕时新增的空屏间隙。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 有 before、after，均为数组；每项 start、end 是整数毫秒，text 是文字。只查边界完全保留且按空白归一后正文一致的拆分。"

def check(data):
    out=[]
    rows=sorted(data['after'], key=lambda r:r['start'])
    for cue in data['before']:
        a,b=cue['start'],cue['end']
        inner=[r for r in rows if a<=r['start']<r['end']<=b]
        if len(inner)<2 or inner[0]['start']!=a or inner[-1]['end']!=b: continue
        if any(x['end']>y['start'] for x,y in zip(inner,inner[1:])): continue
        if ' '.join(' '.join(r['text'] for r in inner).split())!=' '.join(cue['text'].split()): continue
        out += [{'起毫秒':x['end'],'止毫秒':y['start']} for x,y in zip(inner,inner[1:]) if x['end']<y['start']]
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
