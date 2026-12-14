"""定位同文复用下 XLIFF 导出稳定编号之间的译文互换。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 对象含 before、after；每项 id、src、dst。只报告同源文本且两条不同译文明显互换。"

def check(data):
    def indexed(rows):
        result={}
        for r in rows:
            if r['id'] in result: raise ValueError('编号重复')
            result[r['id']]=r
        return result
    a,b=map(indexed,(data['before'],data['after']))
    moved={}
    for k in a.keys() & b.keys():
        x,y=a[k],b[k]
        if x['src']==y['src'] and x['dst']!=y['dst'] and x['dst'] and y['dst']:
            moved.setdefault((x['src'],x['dst'],y['dst']),[]).append(k)
    return [{'互换编号':sorted([ids[0],moved[(s,y,x)][0]])} for (s,x,y),ids in sorted(moved.items()) if x<y and len(ids)==1 and len(moved.get((s,y,x),[]))==1]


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
