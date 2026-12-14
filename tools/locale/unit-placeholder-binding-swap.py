"""发现翻译改序之后单位仍齐全、却绑定到另一个数值占位符。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 有 rows（id、src、dst）以及 units（精确单位符号数组）。只检查 {变量} 后紧接单位；多次出现同变量的条目不猜绑定。"

import re
from collections import Counter
def check(data):
    units=data['units']
    if not units or not all(units): raise ValueError('单位列表不能为空')
    p=re.compile(r'\{([A-Za-z_]\w*)\}[ \u00a0\u202f]*('+'|'.join(re.escape(u) for u in sorted(set(units),key=lambda s:(-len(s),s)))+r')(?!\w)')
    out=[]
    for r in data['rows']:
        ap,bp=p.findall(r['src']),p.findall(r['dst']); a,b=dict(ap),dict(bp)
        if len(ap)!=len(a) or len(bp)!=len(b) or a.keys()!=b.keys() or Counter(a.values())!=Counter(b.values()): continue
        out += [{'id':r['id'],'变量':k,'原单位':a[k],'译单位':b[k]} for k in sorted(a) if a[k]!=b[k]]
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
