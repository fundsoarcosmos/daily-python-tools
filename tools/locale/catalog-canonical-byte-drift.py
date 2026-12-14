"""列出已审批的本地化键在源文不变时仅因 Unicode 规范化造成的译文散列变化。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 含 before、after（稳定键到 source、target、approved 条目，approved 为布尔值）。仅比较两个均已审批且 NFC 相等的不同译文。"

import hashlib
import unicodedata
def check(data):
    a,b=data['before'],data['after']; out=[]
    for k in sorted(a.keys() & b.keys()):
        x,y=a[k],b[k]; p,q=x['target'],y['target']
        if x['approved'] and y['approved'] and x['source']==y['source'] and p!=q and unicodedata.normalize('NFC',p)==unicodedata.normalize('NFC',q):
            out.append({'键':k,'原SHA256':hashlib.sha256(p.encode('utf-8')).hexdigest(),'新SHA256':hashlib.sha256(q.encode('utf-8')).hexdigest()})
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
