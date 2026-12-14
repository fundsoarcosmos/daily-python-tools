"""找出双向文字译稿里方向隔离符吞入占位符之外的正文。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 数组，每项 id、text；检查直接包含单独一个 {name} 的 U+2066–U+2068…U+2069，报告同层还包入可见字符的情况。"

import re
def check(data):
    token=re.compile(r'\{[A-Za-z_]\w*\}')
    out=[]
    for row in data:
        stack=[]
        for i,c in enumerate(row['text']):
            if c in '\u2066\u2067\u2068':
                if stack: stack[-1][2]=True
                stack.append([i,[],False])
            elif c=='\u2069' and stack:
                start,chars,nested=stack.pop(); s=''.join(chars)
                if not nested and len(token.findall(s))==1 and token.sub('',s).strip(): out.append({'id':row['id'],'隔离符索引':start})
            elif stack: stack[-1][1].append(c)
        if stack: raise ValueError('方向隔离符未闭合')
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
