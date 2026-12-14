"""检查字幕说话人别名在同一段落内是否只改了一半。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 有 aliases（旧名到新名）和 cues（section、speaker）；只报告同一 section 中新旧名并存的组。"

from collections import defaultdict
def check(data):
    groups=defaultdict(set)
    for c in data['cues']: groups[c['section']].add(c['speaker'])
    return [{'段落':s,'旧名':a,'新名':b} for s,names in sorted(groups.items()) for a,b in sorted(data['aliases'].items()) if a!=b and {a,b}<=names]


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
