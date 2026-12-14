"""定位原先的语言回退被新加入的空白译文截断的键。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 含 before、after，均按语言到键值映射，另有首次优先的 chain 和 keys。回退以键是否存在为准，空串也会阻断；不模拟其他策略。"

def check(data):
    out=[]
    def resolve(book,key):
        for lang in data['chain']:
            if key in book.get(lang,{}): return lang,book[lang][key]
        return None,''
    for k in dict.fromkeys(data['keys']):
        a,x=resolve(data['before'],k); b,y=resolve(data['after'],k)
        if a and b and a!=b and x.strip() and not y.strip() and data['chain'].index(b)<data['chain'].index(a): out.append({'键':k,'原回退语言':a,'阻断语言':b})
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
