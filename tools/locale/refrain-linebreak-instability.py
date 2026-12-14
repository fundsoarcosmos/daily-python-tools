"""发现相同字幕复句在同一说话人和版式预算下反复换行不一致。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 数组，每项 id、speaker、budget、text；单个空白序列作分词。同文、同一版式预算、同一说话人，才对比词间断行。"

from collections import defaultdict
def check(data):
    groups=defaultdict(lambda:defaultdict(list))
    for r in data:
        lines=[line.split() for line in r['text'].splitlines() if line.strip()]
        words=tuple(w for line in lines for w in line)
        if words: groups[r['speaker'],r['budget'],words][tuple(map(len,lines))].append(r['id'])
    return [{'说话人':k[0],'同文': ' '.join(k[2]),'断行变体':[{'每行词数':list(layout),'编号':ids} for layout,ids in sorted(by.items())]} for k,by in sorted(groups.items()) if len(by)>1]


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
