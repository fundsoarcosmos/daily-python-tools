"""比较字幕轨道版本，定位因区域重分配才发生的同屏字幕竞争。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 含 before、after，均是按稳定 cue id 映射的对象，每项 start、end 为毫秒，region 为布局区域；只判旧版区分开的时间重叠。"

from itertools import combinations
def check(data):
    old,new=data['before'],data['after']; out=[]
    for a,b in combinations(sorted(old.keys() & new.keys()),2):
        x,y=old[a],old[b]; u,v=new[a],new[b]
        if x['region']==y['region'] or not u['region'] or u['region']!=v['region']: continue
        start=max(u['start'],v['start']); end=min(u['end'],v['end'])
        if max(x['start'],y['start'])<min(x['end'],y['end']) and start<end: out.append({'字幕':[a,b],'区域':u['region'],'重叠毫秒':end-start})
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
