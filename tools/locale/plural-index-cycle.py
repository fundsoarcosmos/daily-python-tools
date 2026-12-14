"""找出复数译稿各索引文字发生整组循环位移的项目。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 数组，每项 id、before、after。before/after 是从索引 0 开始的字符串数组。空译文或重复译文不报告。"

def check(data):
    out=[]
    for r in data:
        a,b=r['before'],r['after']; n=len(a)
        if n!=len(b) or n<2 or len(set(a))!=n or not all(a) or a==b or set(a)!=set(b): continue
        shift=a.index(b[0]); guess=a[shift:]+a[:shift]
        if guess==b: out.append({'id':r['id'],'索引左移':shift})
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
