"""发现同一译文在例外场景合法、在普通场景偷带禁词。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 含 rules（term、allowed_contexts）和 rows（id、context、target）。仅提示存在已放行的完全相同译文且当前语境不在白名单的项。术语按区分大小写的子串查找。"

def check(data):
    rows=data['rows']; out=[]
    for rule in data['rules']:
        term=rule['term']; allowed=set(rule['allowed_contexts'])
        if not term: raise ValueError('禁词不能为空')
        exempt={r['target'] for r in rows if r['context'] in allowed and term in r['target']}
        out.extend({'id':r['id'],'词':term} for r in rows if r['context'] not in allowed and r['target'] in exempt)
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
