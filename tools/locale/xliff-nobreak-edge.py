"""找出 XLIFF 占位符两侧不可断空格在译文中被替换的位置。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 手工导出：每行 id、src、dst；占位符用 {name}。仅判断每侧是否紧邻 U+00A0 或 U+202F。"

import re
def check(data):
    pat = re.compile(r'(?<!\{)\{([A-Za-z_][\w-]*)\}(?!\})')
    def sides(s):
        return {m[1]: (m.start()>0 and s[m.start()-1] in '\u00a0\u202f', m.end()<len(s) and s[m.end()] in '\u00a0\u202f') for m in pat.finditer(s) if len(re.findall(r'\{'+re.escape(m[1])+r'\}', s))==1}
    out=[]
    for x in data:
        a,b=sides(x['src']),sides(x['dst'])
        for k in sorted(a.keys() & b.keys()):
            for side,old,new in zip(('左','右'),a[k],b[k]):
                if old and not new: out.append({'id':x['id'],'占位符':k,'丢失侧':side})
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
