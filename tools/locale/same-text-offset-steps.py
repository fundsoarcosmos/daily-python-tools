"""在两版字幕中找出文字没变但整体延迟突然跳变的分界。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 含 before、after 两个数组，条目 id、start、end、text，时间为整数毫秒。仅把严格同文且起止同移作为证据；需要各侧至少两个连续同偏移的 cue。"

from itertools import groupby
def check(data):
    old={x['id']:x for x in data['before']}; segments=[]; out=[]
    def offset(r):
        a=old.get(r['id'])
        if a and a['text']==r['text']:
            d=r['start']-a['start']
            if d==r['end']-a['end']: return d
    for d,group in groupby(sorted(data['after'],key=lambda x:x['start']),key=offset): segments.append((d,list(group)))
    limit=data.get('min_delta',100)
    if limit<1: raise ValueError('min_delta 须为正数')
    for (a,left),(b,right) in zip(segments,segments[1:]):
        if a is not None and b is not None and min(len(left),len(right))>=2 and abs(a-b)>=limit: out.append({'分界':right[0]['id'],'旧偏移':a,'新偏移':b})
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
