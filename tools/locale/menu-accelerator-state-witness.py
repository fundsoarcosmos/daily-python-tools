"""发现菜单翻译助记键冲突并列出真实可同时出现的状态。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 含 items（id、menu、accelerator、states）。states 是已枚举可见状态，空列表为从不出现，按菜单匹配并忽略键大小写。"

from collections import defaultdict
from itertools import combinations
def check(data):
    groups=defaultdict(list)
    for i in data['items']:
        k=i['accelerator'].casefold()
        if k:
            for s in set(i['states']): groups[i['menu'],s,k].append(i['id'])
    pairs=defaultdict(list)
    for (m,s,k),ids in sorted(groups.items()):
        for a,b in combinations(sorted(set(ids)),2): pairs[m,k,a,b].append(s)
    return [{'菜单':m,'键':k,'动作':[a,b],'共存状态':ss} for (m,k,a,b),ss in sorted(pairs.items())]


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
